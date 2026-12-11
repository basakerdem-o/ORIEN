"""
ORIEN AI Manager Module (Enterprise v2.0 — Hybrid & Governance Enabled)

This module selects and coordinates the configured AI provider used by the
ORIEN decision intelligence pipeline, enforcing KVKK/GDPR PII governance
and bounded hybrid execution with automated local Ollama fallback.

Supported providers:
- Groq (Cloud)
- Microsoft Foundry / Azure (Cloud)
- Ollama (Zero-Egress Local)
- Hybrid (Cloud primary with automated Local Ollama fallback)

Author: Başak Erdem
Project: ORIEN
"""

import os
from typing import Any, Dict, Optional, Protocol, runtime_checkable

from dotenv import load_dotenv

from config import (
    ENABLE_PII_MASKING_DEFAULT,
    ENABLE_PROMPT_INJECTION_GUARD_DEFAULT,
)
from integrations.groq.groq_client import GroqClient
from integrations.local.ollama_client import OllamaClient
from security.pii_guard import PIIGuard


load_dotenv()


MICROSOFT_PROVIDERS = {
    "foundry",
    "azure",
    "microsoft",
}

LOCAL_PROVIDERS = {
    "ollama",
    "local",
}

SUPPORTED_PROVIDERS = {
    "groq",
    "hybrid",
    *MICROSOFT_PROVIDERS,
    *LOCAL_PROVIDERS,
}


@runtime_checkable
class AIClient(Protocol):
    """Define the common interface required from AI providers."""

    def generate(self, prompt: str) -> str:
        """Generate an AI response from the supplied prompt."""
        ...


class AIManager:
    """
    Select and coordinate the configured ORIEN AI provider with
    KVKK/GDPR security governance and bounded hybrid fallback.
    """

    def __init__(
        self,
        provider_override: Optional[str] = None,
        enable_pii_masking: bool = ENABLE_PII_MASKING_DEFAULT,
        enable_injection_guard: bool = ENABLE_PROMPT_INJECTION_GUARD_DEFAULT,
        enable_local_fallback: bool = True,
    ) -> None:
        configured_provider = provider_override or os.getenv("AI_PROVIDER", "groq")

        self.provider = (
            configured_provider.strip().lower()
            if configured_provider
            else "groq"
        )
        self.enable_pii_masking = enable_pii_masking
        self.enable_injection_guard = enable_injection_guard
        self.enable_local_fallback = enable_local_fallback

        self.local_client = OllamaClient()
        self.last_execution_meta: Dict[str, Any] = {
            "requested_provider": self.provider,
            "active_provider": self.provider,
            "fallback_triggered": False,
            "fallback_reason": None,
            "pii_masked_counts": {},
        }

        self.client: AIClient = self._create_client()

    def _create_client(self) -> AIClient:
        """Create the primary client associated with the selected provider."""
        if self.provider in {"groq", "hybrid"}:
            try:
                return GroqClient()
            except Exception as exc:
                if self.enable_local_fallback and self.local_client.is_available():
                    self.last_execution_meta["active_provider"] = "ollama (fallback)"
                    self.last_execution_meta["fallback_triggered"] = True
                    self.last_execution_meta["fallback_reason"] = str(exc)
                    return self.local_client
                raise

        if self.provider in MICROSOFT_PROVIDERS:
            from integrations.microsoft.foundry_client import FoundryClient

            return FoundryClient()

        if self.provider in LOCAL_PROVIDERS:
            self.last_execution_meta["active_provider"] = "ollama (local)"
            return self.local_client

        supported_providers = ", ".join(sorted(SUPPORTED_PROVIDERS))
        raise ValueError(
            f"Unsupported AI provider: {self.provider}. "
            f"Supported providers: {supported_providers}."
        )

    def _govern_prompt(self, prompt: str, prompt_name: str = "AI") -> str:
        """Apply prompt injection inspection and KVKK/GDPR PII masking."""
        self._validate_prompt(prompt=prompt, prompt_name=prompt_name)

        if self.enable_injection_guard:
            is_safe, reason = PIIGuard.check_prompt_injection(prompt)
            if not is_safe:
                raise PermissionError(f"ORIEN Security Guard blocked request: {reason}")

        governed_prompt = prompt
        if self.enable_pii_masking:
            governed_prompt, stats = PIIGuard.mask_pii(prompt)
            for key, count in stats.items():
                prev = self.last_execution_meta["pii_masked_counts"].get(key, 0)
                self.last_execution_meta["pii_masked_counts"][key] = prev + count

        return governed_prompt

    @staticmethod
    def _validate_prompt(prompt: str, prompt_name: str = "AI") -> None:
        if not isinstance(prompt, str):
            raise TypeError(f"{prompt_name} prompt must be a string.")
        if not prompt.strip():
            raise ValueError(f"{prompt_name} prompt cannot be empty.")

    @staticmethod
    def _validate_response(response: str, response_name: str = "AI provider") -> str:
        if not isinstance(response, str):
            raise TypeError(f"{response_name} response must be a string.")
        if not response.strip():
            raise ValueError(f"{response_name} returned an empty response.")
        return response.strip()

    @staticmethod
    def _combine_report_parts(analysis_report: str, decision_report: str) -> str:
        return analysis_report.strip() + "\n\n" + decision_report.strip()

    def _execute_with_fallback(self, prompt: str) -> str:
        """Execute prompt on primary client with automatic local Ollama fallback."""
        try:
            return self.client.generate(prompt)
        except Exception as cloud_error:
            if (
                self.enable_local_fallback
                and self.provider not in LOCAL_PROVIDERS
                and self.local_client.is_available()
            ):
                self.last_execution_meta["active_provider"] = "ollama (fallback)"
                self.last_execution_meta["fallback_triggered"] = True
                self.last_execution_meta["fallback_reason"] = str(cloud_error)
                return self.local_client.generate(prompt)
            raise

    def generate_response(self, prompt: str) -> str:
        """Generate a governed single response with hybrid fallback support."""
        governed_prompt = self._govern_prompt(prompt=prompt, prompt_name="AI")
        response = self._execute_with_fallback(governed_prompt)
        return self._validate_response(response=response, response_name="AI provider")

    def generate_report(
        self,
        analysis_prompt: str,
        decision_prompt: str,
    ) -> str:
        """Generate the final two-part ORIEN executive report with governance and fallback."""
        governed_analysis = self._govern_prompt(
            prompt=analysis_prompt,
            prompt_name="Analysis",
        )
        governed_decision = self._govern_prompt(
            prompt=decision_prompt,
            prompt_name="Decision",
        )

        provider_generate_report = getattr(self.client, "generate_report", None)

        if callable(provider_generate_report):
            try:
                combined_report = provider_generate_report(
                    analysis_prompt=governed_analysis,
                    decision_prompt=governed_decision,
                )
                return self._validate_response(
                    response=combined_report,
                    response_name="AI provider",
                )
            except Exception as cloud_error:
                if (
                    self.enable_local_fallback
                    and self.provider not in LOCAL_PROVIDERS
                    and self.local_client.is_available()
                ):
                    self.last_execution_meta["active_provider"] = "ollama (fallback)"
                    self.last_execution_meta["fallback_triggered"] = True
                    self.last_execution_meta["fallback_reason"] = str(cloud_error)
                    analysis_report = self.local_client.generate(governed_analysis)
                    decision_report = self.local_client.generate(governed_decision)
                    return self._combine_report_parts(
                        analysis_report=self._validate_response(analysis_report),
                        decision_report=self._validate_response(decision_report),
                    )
                raise

        analysis_report = self._execute_with_fallback(governed_analysis)
        analysis_report = self._validate_response(
            response=analysis_report,
            response_name="Analysis report provider",
        )

        decision_report = self._execute_with_fallback(governed_decision)
        decision_report = self._validate_response(
            response=decision_report,
            response_name="Decision report provider",
        )

        return self._combine_report_parts(
            analysis_report=analysis_report,
            decision_report=decision_report,
        )