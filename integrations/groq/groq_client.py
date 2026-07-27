"""
ORIEN Groq Client Module

Provides a client for communicating with the Groq API.

The final ORIEN report is generated in two independent parts:

1. Evidence and Portfolio Analysis
2. Management Action and Executive Decision

The two completed parts are combined into one report.

Author: Başak Erdem
Project: ORIEN
"""

import os
import time
from typing import Any

from dotenv import load_dotenv
from groq import APIStatusError, Groq, RateLimitError

load_dotenv()


class GroqClient:
    """
    Client for interacting with the Groq API.
    """

    DEFAULT_MODEL = "llama-3.3-70b-versatile"

    # Each half receives its own output allowance.
    # Two 3000-token completions provide up to 6000 output tokens
    # for the final combined report while keeping each request
    # below the current on-demand TPM limit.
    DEFAULT_ANALYSIS_MAX_TOKENS = 3000
    DEFAULT_DECISION_MAX_TOKENS = 3000

    # The on-demand token limit is measured per minute.
    # Waiting between the two large requests prevents the second
    # request from consuming the same one-minute token window.
    DEFAULT_CALL_DELAY_SECONDS = 65

    DEFAULT_MAX_RETRIES = 2

    SYSTEM_MESSAGE = (
        "You are ORIEN, an enterprise decision support system. "
        "Follow all supplied deterministic Python decisions exactly. "
        "Explain only supplied evidence, avoid unsupported facts, "
        "causes, outcomes, or metrics, and complete every requested "
        "report section. Do not generate new enterprise decisions."
    )

    def __init__(self) -> None:
        """
        Initialize the Groq client using environment variables.
        """

        api_key = os.getenv("GROQ_API_KEY")

        self.model = os.getenv(
            "GROQ_MODEL",
            self.DEFAULT_MODEL,
        )

        self.analysis_max_tokens = self._read_positive_int(
            variable_name="GROQ_ANALYSIS_MAX_TOKENS",
            default_value=self.DEFAULT_ANALYSIS_MAX_TOKENS,
        )

        self.decision_max_tokens = self._read_positive_int(
            variable_name="GROQ_DECISION_MAX_TOKENS",
            default_value=self.DEFAULT_DECISION_MAX_TOKENS,
        )

        self.call_delay_seconds = self._read_non_negative_float(
            variable_name="GROQ_CALL_DELAY_SECONDS",
            default_value=self.DEFAULT_CALL_DELAY_SECONDS,
        )

        self.max_retries = self._read_non_negative_int(
            variable_name="GROQ_MAX_RETRIES",
            default_value=self.DEFAULT_MAX_RETRIES,
        )

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is not configured. "
                "Please check your .env file."
            )

        self.client = Groq(api_key=api_key)

    @staticmethod
    def _read_positive_int(
        variable_name: str,
        default_value: int,
    ) -> int:
        """
        Read a positive integer from the environment.
        """

        raw_value = os.getenv(
            variable_name,
            str(default_value),
        )

        try:
            value = int(raw_value)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"{variable_name} must be a valid integer."
            ) from error

        if value <= 0:
            raise ValueError(
                f"{variable_name} must be greater than zero."
            )

        return value

    @staticmethod
    def _read_non_negative_int(
        variable_name: str,
        default_value: int,
    ) -> int:
        """
        Read a non-negative integer from the environment.
        """

        raw_value = os.getenv(
            variable_name,
            str(default_value),
        )

        try:
            value = int(raw_value)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"{variable_name} must be a valid integer."
            ) from error

        if value < 0:
            raise ValueError(
                f"{variable_name} cannot be negative."
            )

        return value

    @staticmethod
    def _read_non_negative_float(
        variable_name: str,
        default_value: float,
    ) -> float:
        """
        Read a non-negative float from the environment.
        """

        raw_value = os.getenv(
            variable_name,
            str(default_value),
        )

        try:
            value = float(raw_value)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"{variable_name} must be numeric."
            ) from error

        if value < 0:
            raise ValueError(
                f"{variable_name} cannot be negative."
            )

        return value

    @staticmethod
    def _validate_prompt(
        prompt: str,
        prompt_name: str,
    ) -> None:
        """
        Validate one report prompt.
        """

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(
                f"{prompt_name} prompt cannot be empty."
            )

    @staticmethod
    def _extract_retry_after(
        error: Exception,
        fallback_seconds: float,
    ) -> float:
        """
        Read the Groq retry-after header when available.
        """

        response = getattr(error, "response", None)
        headers: Any = getattr(response, "headers", None)

        if headers is not None:
            retry_after = headers.get("retry-after")

            if retry_after is not None:
                try:
                    return max(
                        float(retry_after),
                        1.0,
                    )
                except (TypeError, ValueError):
                    pass

        return max(
            fallback_seconds,
            1.0,
        )

    @staticmethod
    def _combine_reports(
        analysis_report: str,
        decision_report: str,
    ) -> str:
        """
        Combine both completed report parts.
        """

        return (
            analysis_report.strip()
            + "\n\n"
            + decision_report.strip()
        )

    def _print_response_analysis(
        self,
        report_part: str,
        response: Any,
        max_completion_tokens: int,
    ) -> None:
        """
        Print diagnostics for one Groq response.
        """

        choice = response.choices[0]
        usage = getattr(response, "usage", None)

        print("\n" + "=" * 60)
        print(
            f"ORIEN GROQ RESPONSE ANALYSIS — {report_part}"
        )
        print("=" * 60)
        print(f"Model: {self.model}")
        print(
            "Maximum completion tokens: "
            f"{max_completion_tokens}"
        )
        print(
            f"Finish reason: {choice.finish_reason}"
        )

        if usage is not None:
            print(
                "Prompt tokens: "
                f"{getattr(usage, 'prompt_tokens', 'Unknown')}"
            )
            print(
                "Completion tokens: "
                f"{getattr(usage, 'completion_tokens', 'Unknown')}"
            )
            print(
                "Total tokens: "
                f"{getattr(usage, 'total_tokens', 'Unknown')}"
            )

        print("=" * 60 + "\n")

    def _generate_part(
        self,
        prompt: str,
        report_part: str,
        max_completion_tokens: int,
    ) -> str:
        """
        Generate one complete ORIEN report part.
        """

        self._validate_prompt(
            prompt=prompt,
            prompt_name=report_part,
        )

        attempt = 0

        while True:
            try:
                response = (
                    self.client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {
                                "role": "system",
                                "content": self.SYSTEM_MESSAGE,
                            },
                            {
                                "role": "user",
                                "content": prompt,
                            },
                        ],
                        temperature=0.2,
                        max_completion_tokens=(
                            max_completion_tokens
                        ),
                    )
                )

                break

            except RateLimitError as error:
                if attempt >= self.max_retries:
                    raise RuntimeError(
                        "Groq rate limit remained active after "
                        f"{self.max_retries} retries while generating "
                        f"{report_part}."
                    ) from error

                wait_seconds = self._extract_retry_after(
                    error=error,
                    fallback_seconds=self.call_delay_seconds,
                )

                attempt += 1

                print(
                    f"Groq rate limit reached during {report_part}. "
                    f"Waiting {wait_seconds:.0f} seconds before "
                    f"retry {attempt}/{self.max_retries}."
                )

                time.sleep(wait_seconds)

            except APIStatusError as error:
                status_code = getattr(
                    error,
                    "status_code",
                    None,
                )

                if status_code == 413:
                    raise RuntimeError(
                        f"The {report_part} request is still too "
                        "large for the current Groq organization "
                        "token limit. Reduce that prompt's context "
                        "or completion-token allowance."
                    ) from error

                raise RuntimeError(
                    f"Groq API error while generating "
                    f"{report_part}: {error}"
                ) from error

        if not response.choices:
            raise RuntimeError(
                f"Groq returned no choices for {report_part}."
            )

        self._print_response_analysis(
            report_part=report_part,
            response=response,
            max_completion_tokens=max_completion_tokens,
        )

        choice = response.choices[0]
        content = choice.message.content
        finish_reason = choice.finish_reason

        if not content or not content.strip():
            raise RuntimeError(
                f"Groq returned an empty {report_part} response."
            )

        if finish_reason == "length":
            raise RuntimeError(
                f"Groq reached the completion-token limit while "
                f"generating {report_part}. The incomplete report "
                "part was not accepted."
            )

        if finish_reason not in (
            None,
            "stop",
        ):
            raise RuntimeError(
                f"Groq did not complete {report_part} normally. "
                f"Finish reason: {finish_reason}"
            )

        return content.strip()

    def generate_analysis_report(
        self,
        analysis_prompt: str,
    ) -> str:
        """
        Generate Part 1: evidence and portfolio analysis.
        """

        return self._generate_part(
            prompt=analysis_prompt,
            report_part="Analysis Report",
            max_completion_tokens=(
                self.analysis_max_tokens
            ),
        )

    def generate_decision_report(
        self,
        decision_prompt: str,
    ) -> str:
        """
        Generate Part 2: management action and decision.
        """

        return self._generate_part(
            prompt=decision_prompt,
            report_part="Decision Report",
            max_completion_tokens=(
                self.decision_max_tokens
            ),
        )

    def generate_report(
        self,
        analysis_prompt: str,
        decision_prompt: str,
    ) -> str:
        """
        Generate and combine both ORIEN report parts.

        The delay between calls keeps both large requests from
        consuming the same one-minute Groq TPM window.
        """

        self._validate_prompt(
            prompt=analysis_prompt,
            prompt_name="Analysis",
        )

        self._validate_prompt(
            prompt=decision_prompt,
            prompt_name="Decision",
        )

        print("\n" + "=" * 60)
        print("ORIEN SPLIT AI REPORT GENERATION")
        print("=" * 60)
        print("Generating Part 1 of 2: Analysis Report")

        analysis_report = (
            self.generate_analysis_report(
                analysis_prompt=analysis_prompt
            )
        )

        if self.call_delay_seconds > 0:
            print(
                "Part 1 completed. Waiting "
                f"{self.call_delay_seconds:.0f} seconds before "
                "Part 2 to respect the Groq token window."
            )

            time.sleep(
                self.call_delay_seconds
            )

        print(
            "Generating Part 2 of 2: Decision Report"
        )

        decision_report = (
            self.generate_decision_report(
                decision_prompt=decision_prompt
            )
        )

        final_report = self._combine_reports(
            analysis_report=analysis_report,
            decision_report=decision_report,
        )

        print(
            "Both ORIEN report parts completed and combined "
            "successfully."
        )
        print(
            f"Final report: {len(final_report)} characters"
        )
        print("=" * 60 + "\n")

        return final_report

    def generate(
        self,
        prompt: str,
    ) -> str:
        """
        Backward-compatible single-prompt generation method.

        Use generate_report() for the final split-report workflow.
        """

        return self._generate_part(
            prompt=prompt,
            report_part="Legacy Single Report",
            max_completion_tokens=(
                self.analysis_max_tokens
            ),
        )