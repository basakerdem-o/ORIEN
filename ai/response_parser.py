"""
ORIEN AI Response Parser Module

This module parses AI-generated executive reports
into structured report sections.

It supports both English and Turkish report headings
while returning standardized English dictionary keys.

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any


SUPPORTED_LANGUAGES = {
    "en",
    "tr",
}


SECTION_TITLE_MAP = {
    # Executive Summary
    "Executive Summary": "Executive Summary",
    "Yönetici Özeti": "Executive Summary",

    # Portfolio and Company Findings
    "Portfolio and Company Findings":
        "Portfolio and Company Findings",
    "Portföy ve Şirket Bulguları":
        "Portfolio and Company Findings",

    # Material Department Findings
    "Material Department Findings":
        "Material Department Findings",
    "Önemli Departman Bulguları":
        "Material Department Findings",

    # Cross-Department and Cross-Company Analysis
    "Cross-Department and Cross-Company Analysis":
        "Cross-Department and Cross-Company Analysis",
    "Departmanlar Arası ve Şirketler Arası Analiz":
        "Cross-Department and Cross-Company Analysis",

    # Decision Alignment
    "Decision Alignment":
        "Decision Alignment",
    "Karar Uyumu":
        "Decision Alignment",

    # Strategic Recommendations
    "Strategic Recommendations":
        "Strategic Recommendations",
    "Stratejik Öneriler":
        "Strategic Recommendations",

    # Resource Allocation Priorities
    "Resource Allocation Priorities":
        "Resource Allocation Priorities",
    "Kaynak Tahsisi Öncelikleri":
        "Resource Allocation Priorities",

    # Forward-Looking Risk Conditions
    "Forward-Looking Risk Conditions":
        "Forward-Looking Risk Conditions",
    "İleriye Dönük Risk Koşulları":
        "Forward-Looking Risk Conditions",

    # Executive Decision
    "Executive Decision":
        "Executive Decision",
    "Yönetici Kararı":
        "Executive Decision",

    # Executive Statement
    "Executive Statement":
        "Executive Statement",
    "Yönetici Açıklaması":
        "Executive Statement",

    # Legacy English headings
    "Key Findings":
        "Key Findings",
    "Company Comparison":
        "Company Comparison",
    "Department Analysis":
        "Department Analysis",
    "Cross-Department Analysis":
        "Cross-Department Analysis",
    "Cross-Company Analysis":
        "Cross-Company Analysis",
    "Decision Conflict Analysis":
        "Decision Conflict Analysis",
    "Future Risk Scenarios":
        "Future Risk Scenarios",
}


TURKISH_HEADINGS = {
    heading.casefold()
    for heading in SECTION_TITLE_MAP
    if any(
        character in heading.casefold()
        for character in (
            "ç",
            "ğ",
            "ı",
            "ö",
            "ş",
            "ü",
        )
    )
}


def _normalize_language(
    language: str | None,
) -> str | None:
    """
    Normalize and validate an optional report language.
    """

    if language is None:
        return None

    normalized_language = str(
        language
    ).strip().lower()

    if normalized_language not in SUPPORTED_LANGUAGES:
        raise ValueError(
            "language must be either 'en', 'tr', or None."
        )

    return normalized_language


def _match_section(
    heading: str,
) -> str | None:
    """
    Match an English or Turkish heading to its canonical key.
    """

    normalized_heading = heading.casefold()

    for title, canonical_title in (
        SECTION_TITLE_MAP.items()
    ):
        if normalized_heading == title.casefold():
            return canonical_title

    return None


def _detect_language(
    response_text: str,
) -> str:
    """
    Detect report language from recognized Turkish headings.
    """

    for raw_line in response_text.splitlines():

        line = raw_line.strip()

        if not line.startswith("#"):
            continue

        heading = (
            line.lstrip("#")
            .strip()
            .casefold()
        )

        if heading in TURKISH_HEADINGS:
            return "tr"

    return "en"


def parse_response(
    response_text: str,
    language: str | None = None,
) -> dict[str, Any]:
    """
    Parse an ORIEN AI report into structured sections.

    English and Turkish headings are converted into
    standardized English dictionary keys.

    Args:
        response_text:
            Raw AI-generated report text.

        language:
            Optional expected report language.
            Supported values are "en", "tr", or None.

            When None, the language is detected from
            recognized report headings.

    Returns:
        dict[str, Any]:
            Parsed report sections, language metadata,
            and the original raw report.
    """

    if not isinstance(
        response_text,
        str,
    ):
        raise TypeError(
            "response_text must be a string."
        )

    if not response_text.strip():
        raise ValueError(
            "AI response is empty."
        )

    normalized_language = _normalize_language(
        language
    )

    detected_language = _detect_language(
        response_text
    )

    report_language = (
        normalized_language
        if normalized_language is not None
        else detected_language
    )

    parsed: dict[str, Any] = {
        "Full Report": "",
    }

    current_section = "Full Report"

    recognized_sections: list[str] = []

    for raw_line in response_text.splitlines():

        line = raw_line.strip()

        if not line:
            continue

        if line.startswith("#"):

            heading = (
                line.lstrip("#")
                .strip()
            )

            matched_section = _match_section(
                heading
            )

            if matched_section is not None:

                current_section = matched_section

                parsed.setdefault(
                    current_section,
                    "",
                )

                if (
                    current_section
                    not in recognized_sections
                ):
                    recognized_sections.append(
                        current_section
                    )

                continue

        parsed[current_section] += (
            line + "\n"
        )

    for section, content in list(
        parsed.items()
    ):
        if isinstance(
            content,
            str,
        ):
            parsed[section] = content.strip()

    parsed["language"] = report_language

    parsed["detected_language"] = (
        detected_language
    )

    parsed["recognized_sections"] = (
        recognized_sections
    )

    parsed["raw_report"] = response_text

    return parsed