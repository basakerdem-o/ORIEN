"""
ORIEN AI Manager Module

This module selects and coordinates the configured
AI provider used by the ORIEN decision intelligence
pipeline.

Supported providers:
- Groq
- Microsoft Foundry
- Azure-compatible Microsoft integration

The manager supports both:

- Single-prompt response generation
- Two-part ORIEN report generation

Author: Başak Erdem
Project: ORIEN
"""

import os
from typing import Protocol, runtime_checkable

from dotenv import load_dotenv

from integrations.groq.groq_client import GroqClient


load_dotenv()


MICROSOFT_PROVIDERS = {
    "foundry",
    "azure",
    "microsoft",
}

SUPPORTED_PROVIDERS = {
    "groq",
    *MICROSOFT_PROVIDERS,
}


@runtime_checkable
class AIClient(Protocol):
    """
    Define the common interface required from AI providers.
    """

    def generate(
        self,
        prompt: str,
    ) -> str:
        """
        Generate an AI response from the supplied prompt.
        """
        ...


class AIManager:
    """
    Select and coordinate the configured ORIEN AI provider.
    """

    def __init__(self) -> None:
        """
        Initialize the AI manager using environment variables.
        """

        configured_provider = os.getenv(
            "AI_PROVIDER",
            "groq",
        )

        self.provider = (
            configured_provider.strip().lower()
            if configured_provider
            else "groq"
        )

        self.client: AIClient = (
            self._create_client()
        )

    def _create_client(
        self,
    ) -> AIClient:
        """
        Create the client associated with the selected provider.

        Returns:
            Configured AI provider client.

        Raises:
            ValueError:
                If the configured provider is unsupported.
        """

        if self.provider == "groq":
            return GroqClient()

        if self.provider in MICROSOFT_PROVIDERS:
            from integrations.microsoft.foundry_client import (
                FoundryClient,
            )

            return FoundryClient()

        supported_providers = ", ".join(
            sorted(
                SUPPORTED_PROVIDERS
            )
        )

        raise ValueError(
            f"Unsupported AI provider: "
            f"{self.provider}. "
            f"Supported providers: "
            f"{supported_providers}."
        )

    @staticmethod
    def _validate_prompt(
        prompt: str,
        prompt_name: str = "AI",
    ) -> None:
        """
        Validate a prompt before provider submission.
        """

        if not isinstance(
            prompt,
            str,
        ):
            raise TypeError(
                f"{prompt_name} prompt must be a string."
            )

        if not prompt.strip():
            raise ValueError(
                f"{prompt_name} prompt cannot be empty."
            )

    @staticmethod
    def _validate_response(
        response: str,
        response_name: str = "AI provider",
    ) -> str:
        """
        Validate and normalize a provider response.
        """

        if not isinstance(
            response,
            str,
        ):
            raise TypeError(
                f"{response_name} response must be a string."
            )

        if not response.strip():
            raise ValueError(
                f"{response_name} returned an empty response."
            )

        return response.strip()

    @staticmethod
    def _combine_report_parts(
        analysis_report: str,
        decision_report: str,
    ) -> str:
        """
        Combine the two completed ORIEN report parts.
        """

        return (
            analysis_report.strip()
            + "\n\n"
            + decision_report.strip()
        )

    def generate_response(
        self,
        prompt: str,
    ) -> str:
        """
        Generate a single response through the selected AI provider.

        This method remains available for backward compatibility
        and for workflows that still use one prompt.

        Args:
            prompt:
                Prompt sent to the configured AI provider.

        Returns:
            Generated response text.
        """

        self._validate_prompt(
            prompt=prompt,
            prompt_name="AI",
        )

        response = self.client.generate(
            prompt
        )

        return self._validate_response(
            response=response,
            response_name="AI provider",
        )

    def generate_report(
        self,
        analysis_prompt: str,
        decision_prompt: str,
    ) -> str:
        """
        Generate the final two-part ORIEN executive report.

        Groq uses its provider-specific generate_report method,
        including TPM-aware waiting and retry handling.

        Other providers generate both report parts independently
        through their standard generate method and the manager
        combines the completed responses.

        Args:
            analysis_prompt:
                Part 1 prompt covering evidence, portfolio,
                company, department, and alignment analysis.

            decision_prompt:
                Part 2 prompt covering recommendations,
                resource allocation, future conditions,
                and executive decision.

        Returns:
            Combined final ORIEN report.
        """

        self._validate_prompt(
            prompt=analysis_prompt,
            prompt_name="Analysis",
        )

        self._validate_prompt(
            prompt=decision_prompt,
            prompt_name="Decision",
        )

        provider_generate_report = getattr(
            self.client,
            "generate_report",
            None,
        )

        if callable(
            provider_generate_report
        ):
            combined_report = (
                provider_generate_report(
                    analysis_prompt=analysis_prompt,
                    decision_prompt=decision_prompt,
                )
            )

            return self._validate_response(
                response=combined_report,
                response_name="AI provider",
            )

        print("\n" + "=" * 60)
        print("ORIEN SPLIT REPORT — PROVIDER FALLBACK")
        print("=" * 60)
        print(
            f"Provider: {self.provider}"
        )
        print(
            "Generating Part 1 of 2 through "
            "the standard provider interface."
        )

        analysis_report = self.client.generate(
            analysis_prompt
        )

        analysis_report = self._validate_response(
            response=analysis_report,
            response_name="Analysis report provider",
        )

        print(
            "Generating Part 2 of 2 through "
            "the standard provider interface."
        )

        decision_report = self.client.generate(
            decision_prompt
        )

        decision_report = self._validate_response(
            response=decision_report,
            response_name="Decision report provider",
        )

        final_report = self._combine_report_parts(
            analysis_report=analysis_report,
            decision_report=decision_report,
        )

        print(
            "Both ORIEN report parts completed and combined."
        )
        print(
            f"Final report: {len(final_report)} characters"
        )
        print("=" * 60 + "\n")

        return final_report