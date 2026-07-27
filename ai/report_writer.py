"""
ORIEN AI Report Writer Module

This module writes ORIEN AI analysis results in multiple report formats.

Supported formats:
- Markdown
- JSON
- Plain text
- PDF
- PNG charts embedded in Markdown and PDF

The writer supports both company-level and holding-level analysis reports,
as well as English and Turkish output.

Author: Başak Erdem
Project: ORIEN
"""

from __future__ import annotations

import json
import math
import re
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)


REPORTS_DIRECTORY = Path("reports")
CHARTS_DIRECTORY = REPORTS_DIRECTORY / "charts"
SUPPORTED_LANGUAGES = {"en", "tr"}

EXCLUDED_SECTIONS = {
    "raw_report",
}

METADATA_SECTIONS = {
    "provider",
    "analysis_scope",
    "language",
    "detected_language",
    "recognized_sections",
    "estimated_analysis_input_tokens",
    "estimated_decision_input_tokens",
    "estimated_total_input_tokens",
    "analysis_prompt_characters",
    "decision_prompt_characters",
    "combined_prompt_characters",
    "charts",
}

SECTION_TRANSLATIONS = {
    "Full Report": {
        "en": "Full Report",
        "tr": "Tam Rapor",
    },
    "Executive Summary": {
        "en": "Executive Summary",
        "tr": "Yönetici Özeti",
    },
    "Portfolio and Company Findings": {
        "en": "Portfolio and Company Findings",
        "tr": "Portföy ve Şirket Bulguları",
    },
    "Material Department Findings": {
        "en": "Material Department Findings",
        "tr": "Önemli Departman Bulguları",
    },
    "Cross-Department and Cross-Company Analysis": {
        "en": "Cross-Department and Cross-Company Analysis",
        "tr": "Departmanlar Arası ve Şirketler Arası Analiz",
    },
    "Decision Alignment": {
        "en": "Decision Alignment",
        "tr": "Karar Uyumu",
    },
    "Strategic Recommendations": {
        "en": "Strategic Recommendations",
        "tr": "Stratejik Öneriler",
    },
    "Resource Allocation Priorities": {
        "en": "Resource Allocation Priorities",
        "tr": "Kaynak Tahsisi Öncelikleri",
    },
    "Forward-Looking Risk Conditions": {
        "en": "Forward-Looking Risk Conditions",
        "tr": "İleriye Dönük Risk Koşulları",
    },
    "Executive Decision": {
        "en": "Executive Decision",
        "tr": "Yönetici Kararı",
    },
    "Executive Statement": {
        "en": "Executive Statement",
        "tr": "Yönetici Açıklaması",
    },
    # Legacy keys
    "Key Findings": {
        "en": "Key Findings",
        "tr": "Temel Bulgular",
    },
    "Company Comparison": {
        "en": "Company Comparison",
        "tr": "Şirket Karşılaştırması",
    },
    "Department Analysis": {
        "en": "Department Analysis",
        "tr": "Departman Analizi",
    },
    "Cross-Department Analysis": {
        "en": "Cross-Department Analysis",
        "tr": "Departmanlar Arası Analiz",
    },
    "Cross-Company Analysis": {
        "en": "Cross-Company Analysis",
        "tr": "Şirketler Arası Analiz",
    },
    "Decision Conflict Analysis": {
        "en": "Decision Conflict Analysis",
        "tr": "Karar Çatışması Analizi",
    },
    "Future Risk Scenarios": {
        "en": "Future Risk Scenarios",
        "tr": "Gelecek Risk Senaryoları",
    },
}

LABELS = {
    "en": {
        "title": "ORIEN AI Analysis Report",
        "scope": "Analysis Scope",
        "provider": "AI Provider",
        "language": "Report Language",
        "company": "Company",
        "holding": "Holding",
        "charts": "Visual Analysis",
        "risk_distribution": "Risk Distribution",
        "company_risk": "Company Risk Scores",
        "revenue_cost": "Revenue and Operational Cost",
        "satisfaction": "Customer Satisfaction",
        "incidents": "Incident Count",
        "risk_level": "Risk Level",
        "case_count": "Case Count",
        "risk_score": "Risk Score",
        "company_name": "Company",
        "amount": "Amount",
        "revenue": "Revenue",
        "cost": "Operational Cost",
        "satisfaction_score": "Satisfaction Score",
        "incident_count": "Incident Count",
        "generated": "Generated",
    },
    "tr": {
        "title": "ORIEN Yapay Zekâ Analiz Raporu",
        "scope": "Analiz Kapsamı",
        "provider": "Yapay Zekâ Sağlayıcısı",
        "language": "Rapor Dili",
        "company": "Şirket",
        "holding": "Holding",
        "charts": "Görsel Analiz",
        "risk_distribution": "Risk Dağılımı",
        "company_risk": "Şirket Risk Skorları",
        "revenue_cost": "Gelir ve Operasyonel Maliyet",
        "satisfaction": "Müşteri Memnuniyeti",
        "incidents": "Olay Sayısı",
        "risk_level": "Risk Seviyesi",
        "case_count": "Vaka Sayısı",
        "risk_score": "Risk Skoru",
        "company_name": "Şirket",
        "amount": "Tutar",
        "revenue": "Gelir",
        "cost": "Operasyonel Maliyet",
        "satisfaction_score": "Memnuniyet Skoru",
        "incident_count": "Olay Sayısı",
        "generated": "Oluşturulma Zamanı",
    },
}


def normalize_language(language: str | None) -> str:
    """Normalize and validate the report language."""

    normalized = str(language or "en").strip().lower()

    if normalized not in SUPPORTED_LANGUAGES:
        raise ValueError(
            "language must be either 'en' or 'tr'."
        )

    return normalized


def get_report_language(report: dict[str, Any]) -> str:
    """Read the report language from report metadata."""

    return normalize_language(
        report.get("language", "en")
    )


def ensure_reports_directory() -> None:
    """Create report and chart directories when needed."""

    REPORTS_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    CHARTS_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )


def format_section_title(
    section: str,
    language: str = "en",
) -> str:
    """Convert an internal section name into a localized title."""

    normalized_language = normalize_language(language)

    translated = SECTION_TRANSLATIONS.get(
        str(section)
    )

    if translated:
        return translated[normalized_language]

    return (
        str(section)
        .replace("_", " ")
        .strip()
        .title()
    )


def normalize_scope(report: dict[str, Any]) -> str:
    """Determine whether the report is company or holding level."""

    scope = str(
        report.get(
            "analysis_scope",
            "company",
        )
    ).strip().lower()

    return "holding" if scope == "holding" else "company"


def _safe_filename(value: str) -> str:
    """Convert text to a filesystem-safe lowercase name."""

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        str(value).strip().lower(),
    )

    safe_name = re.sub(r"_+", "_", safe_name)

    return safe_name.strip("_")


def build_report_name(
    report: dict[str, Any],
    report_name: str | None = None,
) -> str:
    """Generate a safe report filename with language suffix."""

    language = get_report_language(report)

    if report_name:
        safe_name = _safe_filename(report_name)

        if safe_name:
            if not safe_name.endswith(f"_{language}"):
                safe_name = f"{safe_name}_{language}"

            return safe_name

    scope = normalize_scope(report)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    return (
        f"orien_{scope}_analysis_"
        f"{language}_{timestamp}"
    )


def filter_report(
    report: dict[str, Any],
) -> dict[str, Any]:
    """Remove internal-only and empty report sections."""

    return {
        key: value
        for key, value in report.items()
        if key not in EXCLUDED_SECTIONS
        and value not in (None, "", [], {})
    }


def format_markdown_content(
    content: Any,
    heading_level: int = 2,
    language: str = "en",
) -> str:
    """Convert nested report content into readable Markdown."""

    if isinstance(content, dict):
        lines: list[str] = []

        for key, value in content.items():
            title = format_section_title(
                str(key),
                language=language,
            )

            if isinstance(value, (dict, list)):
                heading_marks = "#" * min(
                    heading_level,
                    6,
                )
                lines.extend(
                    [
                        f"{heading_marks} {title}",
                        "",
                        format_markdown_content(
                            value,
                            heading_level=heading_level + 1,
                            language=language,
                        ),
                    ]
                )
            else:
                lines.append(f"*{title}:* {value}")

            lines.append("")

        return "\n".join(lines).strip()

    if isinstance(content, list):
        lines: list[str] = []

        for item in content:
            if isinstance(item, (dict, list)):
                formatted_item = format_markdown_content(
                    item,
                    heading_level=heading_level + 1,
                    language=language,
                )
                lines.append(f"- {formatted_item}")
            else:
                lines.append(f"- {item}")

        return "\n".join(lines)

    return str(content)


def format_text_content(
    content: Any,
    indent_level: int = 0,
    language: str = "en",
) -> str:
    """Convert nested report content into readable plain text."""

    indent = "    " * indent_level

    if isinstance(content, dict):
        lines: list[str] = []

        for key, value in content.items():
            title = format_section_title(
                str(key),
                language=language,
            )

            if isinstance(value, (dict, list)):
                lines.append(f"{indent}{title}:")
                lines.append(
                    format_text_content(
                        value,
                        indent_level=indent_level + 1,
                        language=language,
                    )
                )
            else:
                lines.append(f"{indent}{title}: {value}")

        return "\n".join(lines)

    if isinstance(content, list):
        lines: list[str] = []

        for item in content:
            if isinstance(item, (dict, list)):
                lines.append(f"{indent}-")
                lines.append(
                    format_text_content(
                        item,
                        indent_level=indent_level + 1,
                        language=language,
                    )
                )
            else:
                lines.append(f"{indent}- {item}")

        return "\n".join(lines)

    return f"{indent}{content}"


def _register_pdf_font() -> str:
    """Register a Unicode font family for Turkish characters."""

    font_candidates = [
        (
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        ),
        (
            Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
        ),
        (
            Path("/System/Library/Fonts/Supplemental/Times New Roman.ttf"),
            Path("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"),
        ),
        (
            Path("/Library/Fonts/Arial.ttf"),
            Path("/Library/Fonts/Arial Bold.ttf"),
        ),
        (
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        ),
        (
            Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"),
            Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"),
        ),
    ]

    regular_name = "ORIENUnicode"
    bold_name = "ORIENUnicode-Bold"

    for regular_path, bold_path in font_candidates:
        if not regular_path.exists():
            continue

        try:
            pdfmetrics.registerFont(
                TTFont(regular_name, str(regular_path))
            )

            if bold_path.exists():
                pdfmetrics.registerFont(
                    TTFont(bold_name, str(bold_path))
                )
            else:
                pdfmetrics.registerFont(
                    TTFont(bold_name, str(regular_path))
                )

            pdfmetrics.registerFontFamily(
                regular_name,
                normal=regular_name,
                bold=bold_name,
                italic=regular_name,
                boldItalic=bold_name,
            )
            return regular_name

        except Exception:
            continue

    return "Helvetica"


def add_pdf_content(
    story: list[Any],
    content: Any,
    styles: Any,
    heading_level: int = 2,
    language: str = "en",
) -> None:
    """Add nested report content to a PDF story."""

    if isinstance(content, dict):
        for key, value in content.items():
            title = format_section_title(
                str(key),
                language=language,
            )

            if isinstance(value, (dict, list)):
                style_name = (
                    "Heading2"
                    if heading_level <= 2
                    else "Heading3"
                )

                story.append(
                    Paragraph(
                        escape(title),
                        styles[style_name],
                    )
                )
                story.append(Spacer(1, 0.15 * cm))

                add_pdf_content(
                    story=story,
                    content=value,
                    styles=styles,
                    heading_level=heading_level + 1,
                    language=language,
                )
            else:
                story.append(
                    Paragraph(
                        (
                            f"<b>{escape(title)}:</b> "
                            f"{escape(str(value))}"
                        ),
                        styles["BodyText"],
                    )
                )
                story.append(Spacer(1, 0.12 * cm))

        return

    if isinstance(content, list):
        for item in content:
            if isinstance(item, (dict, list)):
                add_pdf_content(
                    story=story,
                    content=item,
                    styles=styles,
                    heading_level=heading_level + 1,
                    language=language,
                )
            else:
                story.append(
                    Paragraph(
                        f"• {escape(str(item))}",
                        styles["BodyText"],
                    )
                )
                story.append(Spacer(1, 0.12 * cm))

        return

    for paragraph in str(content).splitlines():
        if not paragraph.strip():
            story.append(Spacer(1, 0.15 * cm))
            continue

        story.append(
            Paragraph(
                escape(paragraph),
                styles["BodyText"],
            )
        )
        story.append(Spacer(1, 0.12 * cm))


def _to_number(value: Any) -> float | None:
    """Convert a value to a finite float when possible."""

    if isinstance(value, bool):
        return None

    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    return number if math.isfinite(number) else None


def _extract_company_rows(chart_data: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Extract company rows without changing the holding-level structure.

    Supported inputs:
    - Holding payloads containing ``company_results``
    - A single company result containing ``engine_results``
    - Direct engine payloads containing ``analysis_result`` / ``report_result``
    - Simpler ``companies`` / ``company_data`` / ``entities`` collections
    """

    def build_native_row(
        company_id: str,
        company_result: dict[str, Any],
    ) -> dict[str, Any]:
        engine_results = company_result.get("engine_results")
        if not isinstance(engine_results, dict):
            engine_results = company_result

        analysis_result = engine_results.get("analysis_result", {})
        report_result = engine_results.get("report_result", {})

        if not isinstance(analysis_result, dict):
            analysis_result = {}
        if not isinstance(report_result, dict):
            report_result = {}

        return {
            "company_id": company_id,
            "company_name": company_result.get(
                "company_name",
                company_result.get("name", company_id),
            ),
            "sector": company_result.get("sector"),
            "average_risk_score": report_result.get("average_risk_score"),
            "risk_distribution": report_result.get("risk_distribution", {}),
            "total_revenue": analysis_result.get(
                "total_revenue",
                analysis_result.get("revenue"),
            ),
            "total_operational_cost": analysis_result.get(
                "total_operational_cost",
                analysis_result.get(
                    "total_cost",
                    analysis_result.get("operational_cost"),
                ),
            ),
            "average_customer_satisfaction": analysis_result.get(
                "average_customer_satisfaction",
                analysis_result.get(
                    "avg_satisfaction",
                    analysis_result.get("customer_satisfaction"),
                ),
            ),
            "total_incidents": analysis_result.get(
                "total_incidents",
                analysis_result.get("incident_count"),
            ),
        }

    company_results = chart_data.get("company_results")

    if isinstance(company_results, dict):
        rows = [
            build_native_row(str(company_id), company_result)
            for company_id, company_result in company_results.items()
            if isinstance(company_result, dict)
        ]
        if rows:
            return rows

    # Company-level runner output: one company wrapper with engine_results.
    if isinstance(chart_data.get("engine_results"), dict):
        company_id = str(
            chart_data.get("company_id")
            or chart_data.get("entity_id")
            or chart_data.get("company_name")
            or "Company"
        )
        return [build_native_row(company_id, chart_data)]

    # Direct engine result payload passed as chart_data.
    if any(
        isinstance(chart_data.get(key), dict)
        for key in ("analysis_result", "report_result")
    ):
        company_id = str(
            chart_data.get("company_id")
            or chart_data.get("entity_id")
            or chart_data.get("company_name")
            or "Company"
        )
        return [build_native_row(company_id, chart_data)]

    possible_values = [
        chart_data.get("companies"),
        chart_data.get("company_data"),
        chart_data.get("entities"),
    ]

    for value in possible_values:
        if isinstance(value, list):
            rows = [item for item in value if isinstance(item, dict)]
            if rows:
                return rows

        if isinstance(value, dict):
            rows: list[dict[str, Any]] = []
            for name, item in value.items():
                if not isinstance(item, dict):
                    continue
                row = dict(item)
                row.setdefault("company_name", str(name))
                rows.append(row)
            if rows:
                return rows

    return []


def _find_value(row: dict[str, Any], keys: tuple[str, ...]) -> Any:
    """Find the first direct or nested value matching candidate keys."""

    for key in keys:
        if key in row:
            return row[key]

    for value in row.values():
        if isinstance(value, dict):
            nested = _find_value(value, keys)
            if nested is not None:
                return nested

    return None


def _extract_risk_distribution(
    chart_data: dict[str, Any],
) -> dict[str, float]:
    """Extract or aggregate risk distribution data."""

    candidates = [
        chart_data.get("risk_distribution"),
        _find_value(
            chart_data.get("report_result", {}),
            ("risk_distribution",),
        ),
        _find_value(
            chart_data.get("engine_results", {}),
            ("risk_distribution",),
        ),
        _find_value(
            chart_data.get("holding_results", {}),
            ("risk_distribution", "aggregate_risk_distribution"),
        ),
    ]

    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue

        result: dict[str, float] = {}

        for key, value in candidate.items():
            number = _to_number(value)
            if number is not None:
                result[str(key).upper()] = number

        if result:
            return result

    company_results = chart_data.get("company_results")

    if isinstance(company_results, dict):
        aggregate: dict[str, float] = {}

        for company_result in company_results.values():
            if not isinstance(company_result, dict):
                continue

            engine_results = company_result.get("engine_results", {})
            if not isinstance(engine_results, dict):
                continue

            report_result = engine_results.get("report_result", {})
            if not isinstance(report_result, dict):
                continue

            distribution = report_result.get("risk_distribution", {})
            if not isinstance(distribution, dict):
                continue

            for level, value in distribution.items():
                number = _to_number(value)
                if number is None:
                    continue

                normalized_level = str(level).upper()
                aggregate[normalized_level] = (
                    aggregate.get(normalized_level, 0.0) + number
                )

        if aggregate:
            return aggregate

    return {}


def _save_bar_chart(
    labels: list[str],
    values: list[float],
    title: str,
    x_label: str,
    y_label: str,
    output_path: Path,
    second_values: list[float] | None = None,
    legend_labels: tuple[str, str] | None = None,
) -> Path:
    """Create and save a presentation-ready bar chart."""

    figure_width = max(8.0, min(16.0, len(labels) * 1.2))
    fig, axis = plt.subplots(figsize=(figure_width, 5.5))
    positions = list(range(len(labels)))

    if second_values is None:
        axis.bar(positions, values)
    else:
        width = 0.38
        axis.bar(
            [position - width / 2 for position in positions],
            values,
            width=width,
            label=(legend_labels or ("Series 1", "Series 2"))[0],
        )
        axis.bar(
            [position + width / 2 for position in positions],
            second_values,
            width=width,
            label=(legend_labels or ("Series 1", "Series 2"))[1],
        )
        axis.legend()

    axis.set_title(title)
    axis.set_xlabel(x_label)
    axis.set_ylabel(y_label)
    axis.set_xticks(positions)
    axis.set_xticklabels(labels, rotation=25, ha="right")
    axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

    return output_path


def generate_charts(
    chart_data: dict[str, Any] | None,
    report_name: str,
    language: str,
) -> list[Path]:
    """Generate available ORIEN charts from supplied numeric data."""

    if not chart_data or not isinstance(chart_data, dict):
        return []

    normalized_language = normalize_language(language)
    labels = LABELS[normalized_language]
    chart_directory = CHARTS_DIRECTORY / normalized_language
    chart_directory.mkdir(parents=True, exist_ok=True)
    chart_paths: list[Path] = []

    risk_distribution = _extract_risk_distribution(chart_data)

    if risk_distribution:
        ordered_levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        risk_labels = [
            level
            for level in ordered_levels
            if level in risk_distribution
        ]
        risk_labels.extend(
            level
            for level in risk_distribution
            if level not in risk_labels
        )

        values = [risk_distribution[level] for level in risk_labels]
        chart_paths.append(
            _save_bar_chart(
                labels=risk_labels,
                values=values,
                title=labels["risk_distribution"],
                x_label=labels["risk_level"],
                y_label=labels["case_count"],
                output_path=(
                    chart_directory
                    / f"{report_name}_risk_distribution.png"
                ),
            )
        )

    rows = _extract_company_rows(chart_data)

    if rows:
        company_names: list[str] = []
        risk_scores: list[float] = []
        revenues: list[float] = []
        costs: list[float] = []
        satisfaction_scores: list[float] = []
        incidents: list[float] = []

        for index, row in enumerate(rows, start=1):
            name = _find_value(
                row,
                (
                    "company_name",
                    "name",
                    "entity_id",
                    "company",
                ),
            )
            company_name = str(name or f"Company {index}")

            risk_score = _to_number(
                _find_value(
                    row,
                    (
                        "average_risk_score",
                        "risk_score",
                        "overall_risk",
                        "score",
                    ),
                )
            )
            revenue = _to_number(
                _find_value(
                    row,
                    (
                        "monthly_revenue",
                        "total_revenue",
                        "average_revenue",
                        "revenue",
                    ),
                )
            )
            cost = _to_number(
                _find_value(
                    row,
                    (
                        "operational_cost",
                        "total_operational_cost",
                        "total_cost",
                        "average_cost",
                        "cost",
                    ),
                )
            )
            satisfaction = _to_number(
                _find_value(
                    row,
                    (
                        "customer_satisfaction",
                        "average_customer_satisfaction",
                        "average_satisfaction",
                        "satisfaction",
                    ),
                )
            )
            incident = _to_number(
                _find_value(
                    row,
                    (
                        "incident_count",
                        "total_incidents",
                        "average_incidents",
                        "incidents",
                    ),
                )
            )

            if risk_score is not None:
                company_names.append(company_name)
                risk_scores.append(risk_score)

            if revenue is not None and cost is not None:
                revenues.append(revenue)
                costs.append(cost)

            if satisfaction is not None:
                satisfaction_scores.append(satisfaction)

            if incident is not None:
                incidents.append(incident)

        if len(risk_scores) == len(company_names) and risk_scores:
            chart_paths.append(
                _save_bar_chart(
                    labels=company_names,
                    values=risk_scores,
                    title=labels["company_risk"],
                    x_label=labels["company_name"],
                    y_label=labels["risk_score"],
                    output_path=(
                        chart_directory
                        / f"{report_name}_company_risk.png"
                    ),
                )
            )

        if (
            revenues
            and costs
            and len(revenues) == len(costs) == len(rows)
        ):
            names = [
                str(
                    _find_value(
                        row,
                        (
                            "company_name",
                            "name",
                            "entity_id",
                            "company",
                        ),
                    )
                    or f"Company {index}"
                )
                for index, row in enumerate(rows, start=1)
            ]
            chart_paths.append(
                _save_bar_chart(
                    labels=names,
                    values=revenues,
                    second_values=costs,
                    legend_labels=(
                        labels["revenue"],
                        labels["cost"],
                    ),
                    title=labels["revenue_cost"],
                    x_label=labels["company_name"],
                    y_label=labels["amount"],
                    output_path=(
                        chart_directory
                        / f"{report_name}_revenue_cost.png"
                    ),
                )
            )

        if satisfaction_scores and len(satisfaction_scores) == len(rows):
            names = [
                str(
                    _find_value(
                        row,
                        (
                            "company_name",
                            "name",
                            "entity_id",
                            "company",
                        ),
                    )
                    or f"Company {index}"
                )
                for index, row in enumerate(rows, start=1)
            ]
            chart_paths.append(
                _save_bar_chart(
                    labels=names,
                    values=satisfaction_scores,
                    title=labels["satisfaction"],
                    x_label=labels["company_name"],
                    y_label=labels["satisfaction_score"],
                    output_path=(
                        chart_directory
                        / f"{report_name}_satisfaction.png"
                    ),
                )
            )

        if incidents and len(incidents) == len(rows):
            names = [
                str(
                    _find_value(
                        row,
                        (
                            "company_name",
                            "name",
                            "entity_id",
                            "company",
                        ),
                    )
                    or f"Company {index}"
                )
                for index, row in enumerate(rows, start=1)
            ]
            chart_paths.append(
                _save_bar_chart(
                    labels=names,
                    values=incidents,
                    title=labels["incidents"],
                    x_label=labels["company_name"],
                    y_label=labels["incident_count"],
                    output_path=(
                        chart_directory
                        / f"{report_name}_incidents.png"
                    ),
                )
            )

    return chart_paths


def write_markdown_report(
    report: dict[str, Any],
    report_name: str,
    chart_paths: list[Path] | None = None,
) -> Path:
    """Write the AI report as a localized Markdown file."""

    ensure_reports_directory()
    report_path = REPORTS_DIRECTORY / f"{report_name}.md"
    filtered_report = filter_report(report)
    scope = normalize_scope(report)
    language = get_report_language(report)
    labels = LABELS[language]

    with report_path.open("w", encoding="utf-8") as file:
        file.write(f"# {labels['title']}\n\n")
        file.write(
            f"*{labels['scope']}:* "
            f"{labels[scope]}\n\n"
        )

        provider = filtered_report.get("provider")
        if provider:
            file.write(
                f"*{labels['provider']}:* {provider}\n\n"
            )

        file.write(
            f"*{labels['language']}:* "
            f"{language.upper()}\n\n"
        )

        if chart_paths:
            file.write(f"## {labels['charts']}\n\n")

            for chart_path in chart_paths:
                relative_path = Path("charts") / language / chart_path.name
                file.write(f"![{chart_path.stem}]({relative_path.as_posix()})\n\n")

        for section, content in filtered_report.items():
            if section in METADATA_SECTIONS:
                continue

            section_title = format_section_title(
                section,
                language=language,
            )
            file.write(f"## {section_title}\n\n")
            file.write(
                format_markdown_content(
                    content,
                    heading_level=3,
                    language=language,
                )
            )
            file.write("\n\n")

    return report_path


def write_json_report(
    report: dict[str, Any],
    report_name: str,
    chart_paths: list[Path] | None = None,
) -> Path:
    """Write the AI report as a JSON file."""

    ensure_reports_directory()
    report_path = REPORTS_DIRECTORY / f"{report_name}.json"
    filtered_report = filter_report(report)

    if chart_paths:
        filtered_report = dict(filtered_report)
        filtered_report["charts"] = [
            str(path) for path in chart_paths
        ]

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(
            filtered_report,
            file,
            ensure_ascii=False,
            indent=4,
            default=str,
        )

    return report_path


def write_text_report(
    report: dict[str, Any],
    report_name: str,
    chart_paths: list[Path] | None = None,
) -> Path:
    """Write the AI report as a localized plain-text file."""

    ensure_reports_directory()
    report_path = REPORTS_DIRECTORY / f"{report_name}.txt"
    filtered_report = filter_report(report)
    scope = normalize_scope(report)
    language = get_report_language(report)
    labels = LABELS[language]

    with report_path.open("w", encoding="utf-8") as file:
        file.write(labels["title"].upper() + "\n")
        file.write("=" * len(labels["title"]) + "\n\n")
        file.write(
            f"{labels['scope']}: {labels[scope]}\n"
        )

        provider = filtered_report.get("provider")
        if provider:
            file.write(
                f"{labels['provider']}: {provider}\n"
            )

        file.write(
            f"{labels['language']}: {language.upper()}\n"
        )
        file.write("\n")

        if chart_paths:
            file.write(f"{labels['charts']}\n")
            file.write("-" * len(labels["charts"]) + "\n")
            for chart_path in chart_paths:
                file.write(f"- {chart_path}\n")
            file.write("\n")

        for section, content in filtered_report.items():
            if section in METADATA_SECTIONS:
                continue

            section_title = format_section_title(
                section,
                language=language,
            )
            file.write(f"{section_title}\n")
            file.write("-" * len(section_title) + "\n")
            file.write(
                format_text_content(
                    content,
                    language=language,
                )
            )
            file.write("\n\n")

    return report_path


def write_pdf_report(
    report: dict[str, Any],
    report_name: str,
    chart_paths: list[Path] | None = None,
) -> Path:
    """Write the AI report as a localized PDF file."""

    ensure_reports_directory()
    report_path = REPORTS_DIRECTORY / f"{report_name}.pdf"
    filtered_report = filter_report(report)
    scope = normalize_scope(report)
    language = get_report_language(report)
    labels = LABELS[language]

    document = SimpleDocTemplate(
        str(report_path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=labels["title"],
        author="Başak Erdem",
    )

    styles = getSampleStyleSheet()
    font_name = _register_pdf_font()

    for style_name in (
        "Title",
        "Heading1",
        "Heading2",
        "Heading3",
        "BodyText",
        "Normal",
    ):
        styles[style_name].fontName = font_name

    story: list[Any] = []
    story.append(
        Paragraph(
            escape(labels["title"]),
            styles["Title"],
        )
    )
    story.append(Spacer(1, 0.4 * cm))
    story.append(
        Paragraph(
            (
                f"<b>{escape(labels['scope'])}:</b> "
                f"{escape(labels[scope])}"
            ),
            styles["BodyText"],
        )
    )

    provider = filtered_report.get("provider")
    if provider:
        story.append(
            Paragraph(
                (
                    f"<b>{escape(labels['provider'])}:</b> "
                    f"{escape(str(provider))}"
                ),
                styles["BodyText"],
            )
        )

    story.append(
        Paragraph(
            (
                f"<b>{escape(labels['language'])}:</b> "
                f"{language.upper()}"
            ),
            styles["BodyText"],
        )
    )
    story.append(Spacer(1, 0.6 * cm))

    if chart_paths:
        story.append(
            Paragraph(
                escape(labels["charts"]),
                styles["Heading1"],
            )
        )
        story.append(Spacer(1, 0.2 * cm))

        for index, chart_path in enumerate(chart_paths):
            if not chart_path.exists():
                continue

            chart_image = Image(str(chart_path))
            max_width = 16.5 * cm
            max_height = 11.0 * cm
            width_ratio = max_width / chart_image.imageWidth
            height_ratio = max_height / chart_image.imageHeight
            scale = min(width_ratio, height_ratio, 1.0)
            chart_image.drawWidth = chart_image.imageWidth * scale
            chart_image.drawHeight = chart_image.imageHeight * scale
            story.append(chart_image)
            story.append(Spacer(1, 0.4 * cm))

            if index < len(chart_paths) - 1:
                story.append(Spacer(1, 0.2 * cm))

        story.append(PageBreak())

    for section, content in filtered_report.items():
        if section in METADATA_SECTIONS:
            continue

        section_title = format_section_title(
            section,
            language=language,
        )
        story.append(
            Paragraph(
                escape(section_title),
                styles["Heading1"],
            )
        )
        story.append(Spacer(1, 0.2 * cm))

        add_pdf_content(
            story=story,
            content=content,
            styles=styles,
            language=language,
        )
        story.append(Spacer(1, 0.4 * cm))

    document.build(story)

    return report_path


def generate_reports(
    report: dict[str, Any],
    report_name: str | None = None,
    chart_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Generate all supported report formats and available charts.

    Args:
        report:
            Parsed AI analysis report.

        report_name:
            Optional custom filename without extension.
            The report language suffix is added automatically.

        chart_data:
            Optional numeric ORIEN data used to generate charts.
            When omitted or insufficient, reports are generated
            without charts and no error is raised.

    Returns:
        Dictionary containing generated report and chart paths.
    """

    if not isinstance(report, dict):
        raise TypeError(
            "report must be a dictionary."
        )

    if not report:
        raise ValueError(
            "report cannot be empty."
        )

    if chart_data is not None and not isinstance(chart_data, dict):
        raise TypeError(
            "chart_data must be a dictionary or None."
        )

    final_report_name = build_report_name(
        report=report,
        report_name=report_name,
    )
    language = get_report_language(report)

    chart_paths = generate_charts(
        chart_data=chart_data,
        report_name=final_report_name,
        language=language,
    )

    markdown_path = write_markdown_report(
        report=report,
        report_name=final_report_name,
        chart_paths=chart_paths,
    )
    json_path = write_json_report(
        report=report,
        report_name=final_report_name,
        chart_paths=chart_paths,
    )
    text_path = write_text_report(
        report=report,
        report_name=final_report_name,
        chart_paths=chart_paths,
    )
    pdf_path = write_pdf_report(
        report=report,
        report_name=final_report_name,
        chart_paths=chart_paths,
    )

    return {
        "markdown": str(markdown_path),
        "json": str(json_path),
        "text": str(text_path),
        "pdf": str(pdf_path),
        "charts": [str(path) for path in chart_paths],
        "language": language,
        "report_name": final_report_name,
    }