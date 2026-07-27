"""
ORIEN AI Runner Module

This module coordinates the complete ORIEN AI analysis flow.

It supports both English and Turkish AI report generation.

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any

from ai.context_builder import (
    build_split_executive_contexts,
)
from ai.prompt_builder import (
    normalize_language,
    build_prompts,
)
from ai.response_parser import parse_response
from integrations.microsoft.ai_manager import (
    AIManager,
)


MAX_PROMPT_CHARACTERS = 40000


def estimate_prompt_tokens(
    prompt: str,
) -> int:
    """
    Estimate prompt token count.
    """

    return max(
        1,
        len(prompt) // 4,
    )


def _validate_input_context(
    engine_results: dict[str, Any],
    business_results: dict[str, Any],
    holding_results: dict[str, Any] | None,
) -> None:
    """
    Validate the input contexts used by the AI runner.
    """

    if not isinstance(engine_results, dict):
        raise TypeError(
            "engine_results must be a dictionary."
        )

    if not isinstance(business_results, dict):
        raise TypeError(
            "business_results must be a dictionary."
        )

    if (
        holding_results is not None
        and not isinstance(holding_results, dict)
    ):
        raise TypeError(
            "holding_results must be a dictionary "
            "or None."
        )


def _validate_prompt(
    prompt: str,
    prompt_name: str,
) -> tuple[int, int]:
    """
    Validate one prompt and return its size information.
    """

    if (
        not isinstance(prompt, str)
        or not prompt.strip()
    ):
        raise ValueError(
            f"{prompt_name} prompt could not be generated."
        )

    prompt_character_count = len(prompt)

    estimated_prompt_tokens = (
        estimate_prompt_tokens(prompt)
    )

    print(
        f"{prompt_name} prompt prepared: "
        f"{prompt_character_count} characters, "
        f"approximately "
        f"{estimated_prompt_tokens} tokens."
    )

    if prompt_character_count > MAX_PROMPT_CHARACTERS:
        raise ValueError(
            f"{prompt_name} prompt is still too large. "
            f"Current size: "
            f"{prompt_character_count} characters "
            f"(approximately "
            f"{estimated_prompt_tokens} tokens). "
            f"Maximum permitted size: "
            f"{MAX_PROMPT_CHARACTERS} characters."
        )

    return (
        prompt_character_count,
        estimated_prompt_tokens,
    )


def run_ai_analysis(
    engine_results: dict[str, Any],
    business_results: dict[str, Any],
    holding_results: dict[str, Any] | None = None,
    language: str = "en",
) -> dict[str, Any]:
    """
    Run the complete ORIEN AI analysis flow.

    Args:
        engine_results:
            Deterministic ORIEN engine output.

        business_results:
            Department-level business evaluation output.

        holding_results:
            Optional holding-level evaluation output.

        language:
            Report language. Supported values are
            "en" and "tr".

    Returns:
        dict[str, Any]:
            Parsed AI report and execution metadata.
    """

    normalized_language = normalize_language(
        language
    )

    _validate_input_context(
        engine_results=engine_results,
        business_results=business_results,
        holding_results=holding_results,
    )

    print("\n" + "=" * 60)
    print("ORIEN AI ANALYSIS")
    print("=" * 60)
    print(
        f"Language: "
        f"{normalized_language.upper()}"
    )
    print(
        "Scope: "
        + (
            "HOLDING"
            if holding_results is not None
            else "COMPANY"
        )
    )
    print("=" * 60)

    (
        analysis_engine_context,
        analysis_business_context,
        analysis_holding_context,
        decision_engine_context,
        decision_business_context,
        decision_holding_context,
    ) = build_split_executive_contexts(
        engine_results=engine_results,
        business_results=business_results,
        holding_results=holding_results,
    )

    (
        analysis_prompt,
        decision_prompt,
    ) = build_prompts(
        analysis_engine_results=(
            analysis_engine_context
        ),
        analysis_business_results=(
            analysis_business_context
        ),
        analysis_holding_results=(
            analysis_holding_context
        ),
        decision_engine_results=(
            decision_engine_context
        ),
        decision_business_results=(
            decision_business_context
        ),
        decision_holding_results=(
            decision_holding_context
        ),
        language=normalized_language,
    )

    (
        analysis_prompt_character_count,
        estimated_analysis_tokens,
    ) = _validate_prompt(
        prompt=analysis_prompt,
        prompt_name="Analysis",
    )

    (
        decision_prompt_character_count,
        estimated_decision_tokens,
    ) = _validate_prompt(
        prompt=decision_prompt,
        prompt_name="Decision",
    )

    combined_prompt_character_count = (
        analysis_prompt_character_count
        + decision_prompt_character_count
    )

    print(
        "Split AI prompts prepared successfully: "
        f"{combined_prompt_character_count} "
        "combined characters across two separate requests."
    )

    ai_manager = AIManager()

    response_text = ai_manager.generate_report(
        analysis_prompt=analysis_prompt,
        decision_prompt=decision_prompt,
    )

    if (
        not isinstance(response_text, str)
        or not response_text.strip()
    ):
        raise ValueError(
            "AI provider returned an empty response."
        )

    parsed_response = parse_response(
        response_text=response_text,
        language=normalized_language,
    )

    if not isinstance(parsed_response, dict):
        parsed_response = {
            "analysis": response_text,
            "raw_report": response_text,
        }

    parsed_response["provider"] = getattr(
        ai_manager,
        "provider",
        "Unknown",
    )

    parsed_response["analysis_scope"] = (
        "HOLDING"
        if holding_results is not None
        else "COMPANY"
    )

    parsed_response["language"] = (
        normalized_language
    )

    parsed_response[
        "estimated_analysis_input_tokens"
    ] = estimated_analysis_tokens

    parsed_response[
        "estimated_decision_input_tokens"
    ] = estimated_decision_tokens

    parsed_response[
        "estimated_total_input_tokens"
    ] = (
        estimated_analysis_tokens
        + estimated_decision_tokens
    )

    parsed_response[
        "analysis_prompt_characters"
    ] = analysis_prompt_character_count

    parsed_response[
        "decision_prompt_characters"
    ] = decision_prompt_character_count

    parsed_response[
        "combined_prompt_characters"
    ] = combined_prompt_character_count

    return parsed_response