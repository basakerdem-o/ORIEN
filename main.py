"""
ORIEN Main Pipeline Module

Coordinates the complete ORIEN enterprise decision intelligence pipeline.

Architecture:
- Holding-level dataset loading
- Company-level data separation
- Company-level Engine processing
- Company-level Business department evaluations
- Holding-level management evaluation
- Compact holding AI context generation
- Holding-level AI executive analysis
- Multi-format report generation

Author: Başak Erdem
Project: ORIEN
"""

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

import ai.report_writer as report_writer_module
from ai.report_writer import generate_reports
from ai.runner import run_ai_analysis
from business.management.evaluator import ManagementEvaluator
from business.runner import run_business_evaluations
from engine.data_analysis import analyze_data
from engine.data_loader import load_csv
from engine.data_validator import validate_data
from engine.decision_engine import generate_decisions
from engine.explainability import generate_explanations
from engine.machine_learning import train_model
from engine.preprocessing import preprocess_data
from engine.report_generator import generate_report
from engine.risk_engine import calculate_risk_scores
from engine.statistics_engine import calculate_statistics
from engine.utils import print_section


DATA_PATH = "data/orienis_holding_2025_dataset.csv"

REPORT_CACHE_FILES = {
    "en": Path("reports/holding_analysis_en.json"),
    "tr": Path("reports/holding_analysis_tr.json"),
}


COMPANY_REPORT_LANGUAGES = ("en", "tr")


REQUIRED_COLUMNS = [
    "record_id",
    "holding_id",
    "holding_name",
    "company_id",
    "company_name",
    "sector",
    "department_id",
    "department_name",
    "year",
    "month",
    "monthly_revenue",
    "operational_cost",
    "customer_satisfaction",
    "incident_count",
]


def prepare_enterprise_data(
    data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepare holding data for compatibility
    with the current ORIEN Engine.
    """

    prepared_data = data.copy()

    if "entity_id" not in prepared_data.columns:
        prepared_data["entity_id"] = (
            prepared_data["record_id"]
        )

    return prepared_data


def to_python_value(
    value: Any,
) -> Any:
    """
    Convert NumPy-compatible scalar values into
    standard Python values when possible.
    """

    if hasattr(value, "item"):
        try:
            return value.item()
        except (ValueError, TypeError):
            return value

    return value


def compact_text(
    value: Any,
    max_length: int = 220,
) -> str | None:
    """
    Convert a value into a bounded text value.
    """

    if value is None:
        return None

    text = str(value).strip()

    if not text:
        return None

    if len(text) <= max_length:
        return text

    return (
        text[:max_length].rstrip()
        + "..."
    )


def compact_string_list(
    value: Any,
    max_items: int = 2,
    max_length: int = 180,
) -> list[str]:
    """
    Convert recommendation or observation content
    into a small list suitable for AI context.
    """

    compact_items: list[str] = []

    if isinstance(value, str):
        text = compact_text(
            value,
            max_length=max_length,
        )

        if text:
            compact_items.append(text)

        return compact_items

    if isinstance(value, list):
        for item in value:
            if isinstance(item, str):
                text = compact_text(
                    item,
                    max_length=max_length,
                )

            elif isinstance(item, dict):
                candidate = (
                    item.get("recommendation")
                    or item.get("action")
                    or item.get("description")
                    or item.get("message")
                    or item.get("observation")
                )

                text = compact_text(
                    candidate,
                    max_length=max_length,
                )

            else:
                text = None

            if (
                text
                and text not in compact_items
            ):
                compact_items.append(text)

            if len(compact_items) >= max_items:
                break

    elif isinstance(value, dict):
        for nested_value in value.values():
            text = compact_text(
                nested_value,
                max_length=max_length,
            )

            if (
                text
                and text not in compact_items
            ):
                compact_items.append(text)

            if len(compact_items) >= max_items:
                break

    return compact_items


def run_company_engine_pipeline(
    company_data: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Run the complete ORIEN Engine pipeline
    independently for one company.
    """

    validation_result = validate_data(
        company_data,
        REQUIRED_COLUMNS,
    )

    if not validation_result["is_valid"]:
        company_name = company_data[
            "company_name"
        ].iloc[0]

        raise ValueError(
            f"Dataset validation failed for "
            f"{company_name}: "
            f"{validation_result}"
        )

    processed_data = preprocess_data(
        company_data
    )

    analysis_result = analyze_data(
        processed_data
    )

    statistics_result = calculate_statistics(
        processed_data
    )

    model_result = train_model(
        processed_data
    )

    risk_result = calculate_risk_scores(
        processed_data
    )

    decision_result = generate_decisions(
        risk_result
    )

    explanation_result = generate_explanations(
        decision_result
    )

    report_result = generate_report(
        explanation_result
    )

    engine_results = {
        "validation_result": validation_result,
        "analysis_result": analysis_result,
        "statistics_result": statistics_result,
        "model_result": model_result,
        "risk_result": risk_result,
        "decision_result": decision_result,
        "explanation_result": explanation_result,
        "report_result": report_result,
    }

    return processed_data, engine_results


def get_department_status(
    evaluation: dict[str, Any],
) -> Any:
    """
    Extract the decision-relevant status from
    one department evaluation.

    Department-specific statuses take priority
    over generic messages such as
    'Evaluation completed'.
    """

    status_keys = (
        "financial_status",
        "accounting_status",
        "operational_status",
        "hr_status",
        "inventory_status",
        "legal_status",
        "marketing_status",
        "public_relations_status",
        "research_development_status",
        "management_status",
        "overall_risk_level",
        "risk_level",
        "overall_risk",
        "status",
    )

    for key in status_keys:
        value = evaluation.get(key)

        if value not in (
            None,
            "",
            [],
            {},
        ):
            return to_python_value(value)

    return "Not explicitly provided"


def get_department_interpretation(
    evaluation: dict[str, Any],
) -> str | None:
    """
    Extract one concise interpretation from
    a department evaluation.
    """

    interpretation_keys = (
        "financial_interpretation",
        "accounting_comment",
        "operational_interpretation",
        "hr_interpretation",
        "inventory_interpretation",
        "legal_interpretation",
        "marketing_interpretation",
        "public_relations_interpretation",
        "research_development_interpretation",
        "management_interpretation",
        "interpretation",
        "comment",
        "summary",
    )

    for key in interpretation_keys:
        value = evaluation.get(key)

        text = compact_text(
            value,
            max_length=220,
        )

        if text:
            return text

    return None


def get_department_recommendations(
    evaluation: dict[str, Any],
) -> list[str]:
    """
    Extract a bounded set of recommendations
    from a department evaluation.
    """

    recommendation_keys = (
        "recommendations",
        "recommendation",
        "required_actions",
        "actions",
        "next_actions",
    )

    for key in recommendation_keys:
        value = evaluation.get(key)

        recommendations = compact_string_list(
            value,
            max_items=2,
            max_length=180,
        )

        if recommendations:
            return recommendations

    return []


def get_department_observations(
    evaluation: dict[str, Any],
) -> list[str]:
    """
    Extract a bounded set of observations
    from a department evaluation.
    """

    observation_keys = (
        "key_observations",
        "observations",
        "key_findings",
        "findings",
    )

    for key in observation_keys:
        value = evaluation.get(key)

        observations = compact_string_list(
            value,
            max_items=2,
            max_length=180,
        )

        if observations:
            return observations

    return []


def compact_department_evaluation(
    evaluation: dict[str, Any],
) -> dict[str, Any]:
    """
    Preserve only decision-relevant department
    information for AI analysis.
    """

    compact_evaluation: dict[str, Any] = {
        "status": get_department_status(
            evaluation
        ),
    }

    risk_level = evaluation.get(
        "risk_level"
    )

    if risk_level not in (
        None,
        "",
        [],
        {},
    ):
        compact_evaluation["risk_level"] = (
            to_python_value(risk_level)
        )

    average_risk = (
        evaluation.get("average_risk_score")
        or evaluation.get("average_risk")
        or evaluation.get("overall_risk_score")
    )

    if average_risk is not None:
        compact_evaluation[
            "average_risk_score"
        ] = to_python_value(
            average_risk
        )

    interpretation = (
        get_department_interpretation(
            evaluation
        )
    )

    if interpretation:
        compact_evaluation[
            "interpretation"
        ] = interpretation

    observations = (
        get_department_observations(
            evaluation
        )
    )

    if observations:
        compact_evaluation[
            "key_observations"
        ] = observations

    recommendations = (
        get_department_recommendations(
            evaluation
        )
    )

    if recommendations:
        compact_evaluation[
            "recommendations"
        ] = recommendations

    return compact_evaluation


def print_company_evaluation_summary(
    company_name: str,
    engine_results: dict[str, Any],
    business_results: dict[str, Any],
) -> None:
    """
    Print a compact Engine and Business summary
    after processing one company.
    """

    report_result = engine_results.get(
        "report_result",
        {},
    )

    print("\nEngine Summary:")

    print(
        "- Average risk score: "
        f"{report_result.get('average_risk_score')}"
    )

    print(
        "- Risk distribution: "
        f"{report_result.get('risk_distribution', {})}"
    )

    print(
        "- High-priority cases: "
        f"{report_result.get('high_priority_cases', 0)}"
    )

    print(
        "- Action-required cases: "
        f"{report_result.get('action_required_cases', 0)}"
    )

    print("\nBusiness Department Summary:")

    if not isinstance(
        business_results,
        dict,
    ):
        print(
            "- No department evaluations available."
        )
        return

    department_found = False

    for department, evaluation in (
        business_results.items()
    ):
        if not isinstance(
            evaluation,
            dict,
        ):
            continue

        department_found = True

        status = get_department_status(
            evaluation
        )

        readable_department = (
            str(department)
            .replace("_", " ")
            .replace("-", " ")
            .title()
        )

        print(
            f"- {readable_department}: {status}"
        )

    if not department_found:
        print(
            "- No department evaluations available."
        )

    print(
        f"\n{company_name} Engine and Business "
        "evaluations completed."
    )


def process_companies(
    data: pd.DataFrame,
) -> dict[str, dict[str, Any]]:
    """
    Process every company independently.

    For each company:
    - Run the Engine
    - Run Business department evaluators
    - Preserve complete internal results
    """

    company_results: dict[
        str,
        dict[str, Any],
    ] = {}

    grouped_companies = data.groupby(
        "company_id",
        sort=True,
    )

    print_section(
        "ORIEN COMPANY PROCESSING STARTED"
    )

    print(
        "Total companies detected: "
        f"{grouped_companies.ngroups}"
    )

    for company_id, company_data in (
        grouped_companies
    ):
        company_data = company_data.copy()

        company_id_string = str(
            company_id
        )

        company_name = str(
            company_data[
                "company_name"
            ].iloc[0]
        )

        sector = str(
            company_data[
                "sector"
            ].iloc[0]
        )

        print_section(
            f"PROCESSING: {company_name}"
        )

        print(
            f"Company ID: {company_id_string}"
        )

        print(
            f"Sector: {sector}"
        )

        print(
            f"Records: {len(company_data)}"
        )

        print(
            "Departments: "
            f"{company_data['department_name'].nunique()}"
        )

        processed_data, engine_results = (
            run_company_engine_pipeline(
                company_data
            )
        )

        business_results = (
            run_business_evaluations(
                engine_results
            )
        )

        print_company_evaluation_summary(
            company_name=company_name,
            engine_results=engine_results,
            business_results=business_results,
        )

        company_results[
            company_id_string
        ] = {
            "company_id": company_id_string,
            "company_name": company_name,
            "sector": sector,
            "record_count": len(
                company_data
            ),
            "department_count": int(
                company_data[
                    "department_name"
                ].nunique()
            ),
            "processed_data": processed_data,
            "engine_results": engine_results,
            "business_results": business_results,
        }

        print(
            f"\n{company_name} processed "
            "successfully."
        )

    return company_results


def run_holding_management_evaluation(
    company_results: dict[
        str,
        dict[str, Any],
    ],
) -> dict[str, Any]:
    """
    Aggregate company-level results into
    a holding management evaluation.
    """

    print_section(
        "ORIEN HOLDING MANAGEMENT EVALUATION"
    )

    management_evaluator = (
        ManagementEvaluator()
    )

    holding_results = (
        management_evaluator.evaluate_holding(
            company_results
        )
    )

    print(
        "Holding-level management evaluation "
        "completed successfully."
    )

    return holding_results


def build_company_ai_summary(
    company_id: str,
    company_result: dict[str, Any],
) -> dict[str, Any]:
    """
    Build one compact company summary for
    holding-level AI analysis.
    """

    company_name = company_result.get(
        "company_name",
        company_id,
    )

    engine_results = company_result.get(
        "engine_results",
        {},
    )

    report_result = engine_results.get(
        "report_result",
        {},
    )

    analysis_result = engine_results.get(
        "analysis_result",
        {},
    )

    business_results = company_result.get(
        "business_results",
        {},
    )

    departments: dict[str, Any] = {}

    if isinstance(
        business_results,
        dict,
    ):
        for department, evaluation in (
            business_results.items()
        ):
            if not isinstance(
                evaluation,
                dict,
            ):
                continue

            compact_department = {
                "status": get_department_status(evaluation),
            }

            department_risk = evaluation.get("risk_level")
            if department_risk not in (None, "", [], {}):
                compact_department["risk_level"] = to_python_value(
                    department_risk
                )

            department_score = (
                evaluation.get("average_risk_score")
                or evaluation.get("average_risk")
                or evaluation.get("overall_risk_score")
            )
            if department_score is not None:
                compact_department["average_risk_score"] = to_python_value(
                    department_score
                )

            departments[str(department)] = compact_department

    return {
        "company_id": company_id,
        "company_name": company_name,
        "sector": company_result.get(
            "sector"
        ),
        "record_count": company_result.get(
            "record_count"
        ),
        "department_count": company_result.get(
            "department_count"
        ),
        "engine_results": {
            "average_risk_score": to_python_value(
                report_result.get(
                    "average_risk_score"
                )
            ),
            "risk_distribution": {
                str(key): to_python_value(value)
                for key, value in (
                    report_result.get(
                        "risk_distribution",
                        {},
                    )
                ).items()
            },
            "high_priority_cases": (
                to_python_value(
                    report_result.get(
                        "high_priority_cases",
                        0,
                    )
                )
            ),
            "action_required_cases": (
                to_python_value(
                    report_result.get(
                        "action_required_cases",
                        0,
                    )
                )
            ),
            "total_revenue": to_python_value(
                analysis_result.get(
                    "total_revenue"
                )
            ),
            "total_operational_cost": (
                to_python_value(
                    analysis_result.get(
                        "total_operational_cost",
                        analysis_result.get(
                            "total_cost"
                        ),
                    )
                )
            ),
            "average_customer_satisfaction": (
                to_python_value(
                    analysis_result.get(
                        "average_customer_satisfaction",
                        analysis_result.get(
                            "avg_satisfaction"
                        ),
                    )
                )
            ),
            "total_incidents": to_python_value(
                analysis_result.get(
                    "total_incidents"
                )
            ),
        },
        "business_results": departments,
    }



def safe_report_slug(
    value: Any,
) -> str:
    """
    Convert a company name or identifier into a filesystem-safe slug.
    """

    normalized = re.sub(
        r"[^A-Za-z0-9_-]+",
        "_",
        str(value).strip(),
    )

    normalized = re.sub(
        r"_+",
        "_",
        normalized,
    ).strip("_")

    return normalized.lower() or "company"


def get_company_report_name(
    company_id: str,
    company_name: str,
    language: str,
) -> str:
    """
    Build a stable report name for one company and language.
    """

    normalized_language = str(language).strip().lower()

    return (
        "orien_company_"
        f"{safe_report_slug(company_id)}_"
        f"{safe_report_slug(company_name)}_"
        f"{normalized_language}"
    )


def load_cached_company_ai_report(
    company_id: str,
    company_name: str,
    language: str,
) -> dict[str, Any] | None:
    """
    Load an existing company-level AI report JSON from reports/.

    Cached JSON files prevent repeated Groq requests when the same
    company-language report has already been generated.
    """

    normalized_language = str(language).strip().lower()

    report_name = get_company_report_name(
        company_id=company_id,
        company_name=company_name,
        language=normalized_language,
    )

    report_path = Path("reports") / f"{report_name}.json"

    if not report_path.exists():
        print(
            f"No cached {normalized_language.upper()} "
            f"company AI report found: {report_path}"
        )
        return None

    try:
        with report_path.open(
            "r",
            encoding="utf-8",
        ) as file:
            cached_report = json.load(file)

    except (
        OSError,
        json.JSONDecodeError,
    ) as error:
        print(
            f"Cached {normalized_language.upper()} "
            f"company AI report could not be loaded: {error}"
        )
        return None

    if not isinstance(cached_report, dict):
        print(
            f"Cached {normalized_language.upper()} "
            "company AI report is not a JSON object."
        )
        return None

    cached_report["language"] = normalized_language
    cached_report.setdefault(
        "analysis_scope",
        "company",
    )

    print_section(
        "USING CACHED "
        f"{normalized_language.upper()} COMPANY AI REPORT"
    )

    print(
        f"Loaded existing report: {report_path}"
    )

    print(
        "Groq request skipped for this company and language."
    )

    return cached_report


def run_company_ai_analysis(
    company_id: str,
    company_result: dict[str, Any],
    language: str = "en",
) -> dict[str, Any]:
    """
    Run an AI analysis for one company using its own Engine and
    Business evaluation results.
    """

    company_name = str(
        company_result.get(
            "company_name",
            company_id,
        )
    )

    engine_results = company_result.get(
        "engine_results",
        {},
    )

    business_results = company_result.get(
        "business_results",
        {},
    )

    compact_company_context = build_company_ai_summary(
        company_id=company_id,
        company_result=company_result,
    )

    company_management_context = {
        "analysis_scope": "COMPANY",
        "company_id": company_id,
        "company_name": company_name,
        "sector": company_result.get("sector"),
        "record_count": company_result.get("record_count"),
        "department_count": company_result.get("department_count"),
        "company_summary": compact_company_context,
        "evidence_rules": [
            (
                "Treat correlations as associations, "
                "not as proof of causality."
            ),
            (
                "Do not label a metric as a strength or "
                "weakness without a supplied target, "
                "threshold, benchmark, or comparison."
            ),
            (
                "Distinguish current evidence from "
                "hypothetical future scenarios."
            ),
        ],
    }

    print_section(
        f"ORIEN COMPANY AI ANALYSIS: {company_name}"
    )

    ai_report = run_ai_analysis(
        engine_results=engine_results,
        business_results=business_results,
        holding_results=company_management_context,
        language=language,
    )

    if isinstance(ai_report, dict):
        ai_report.setdefault(
            "analysis_scope",
            "company",
        )
        ai_report.setdefault(
            "company_id",
            company_id,
        )
        ai_report.setdefault(
            "company_name",
            company_name,
        )
        ai_report.setdefault(
            "sector",
            company_result.get("sector"),
        )

    print(
        f"{company_name} company-level AI analysis "
        "completed successfully."
    )

    return ai_report


def generate_company_ai_reports(
    company_results: dict[str, dict[str, Any]],
) -> dict[str, dict[str, dict[str, Any]]]:
    """
    Generate English and Turkish AI reports for every company.

    Output names are company-specific, for example:
    reports/orien_company_c001_example_company_en.pdf
    reports/orien_company_c001_example_company_tr.pdf
    """

    generated_reports: dict[
        str,
        dict[str, dict[str, Any]],
    ] = {}

    print_section(
        "ORIEN COMPANY AI REPORT GENERATION"
    )

    for company_id, company_result in (
        company_results.items()
    ):
        company_name = str(
            company_result.get(
                "company_name",
                company_id,
            )
        )

        generated_reports[company_id] = {}

        for language in COMPANY_REPORT_LANGUAGES:
            ai_report = load_cached_company_ai_report(
                company_id=company_id,
                company_name=company_name,
                language=language,
            )

            if ai_report is None:
                ai_report = run_company_ai_analysis(
                    company_id=company_id,
                    company_result=company_result,
                    language=language,
                )

            report_name = get_company_report_name(
                company_id=company_id,
                company_name=company_name,
                language=language,
            )

            report_paths = generate_reports(
                report=ai_report,
                report_name=report_name,
                chart_data={
                    "company_results": {
                        company_id: company_result,
                    },
                    "holding_results": {
                        "analysis_scope": "COMPANY",
                        "company_id": company_id,
                        "company_name": company_name,
                        "sector": company_result.get("sector"),
                    },
                },
            )

            generated_reports[
                company_id
            ][language] = report_paths

            print_generated_chart_diagnostics(
                language=(
                    f"{company_name} {language}"
                ),
                report_paths=report_paths,
            )

    return generated_reports


def print_company_report_paths(
    company_results: dict[str, dict[str, Any]],
    company_report_paths: dict[
        str,
        dict[str, dict[str, Any]],
    ],
) -> None:
    """
    Print all generated company-level report paths.
    """

    print_section(
        "ORIEN GENERATED COMPANY REPORTS"
    )

    for company_id, language_reports in (
        company_report_paths.items()
    ):
        company_name = str(
            company_results.get(
                company_id,
                {},
            ).get(
                "company_name",
                company_id,
            )
        )

        print(
            f"\n{company_name} ({company_id})"
        )

        for language, report_paths in (
            language_reports.items()
        ):
            print(
                f"  {language.upper()}:"
            )

            for report_format, report_path in (
                report_paths.items()
            ):
                if report_format == "charts":
                    continue

                print(
                    f"    {report_format.upper()}: "
                    f"{report_path}"
                )


def build_holding_ai_context(
    company_results: dict[
        str,
        dict[str, Any],
    ],
) -> tuple[
    dict[str, Any],
    dict[str, Any],
    list[dict[str, Any]],
]:
    """
    Build a compact AI context.

    Company information is stored in detail only
    once, under the holding context.

    Engine and Business root contexts contain only
    holding aggregates to prevent duplicate tokens.
    """

    company_contexts: list[
        dict[str, Any]
    ] = []

    company_risk_scores: dict[
        str,
        Any,
    ] = {}

    total_high_priority_cases = 0
    total_action_required_cases = 0

    aggregate_risk_distribution = {
        "LOW": 0,
        "MEDIUM": 0,
        "HIGH": 0,
        "CRITICAL": 0,
        "UNKNOWN": 0,
    }

    department_status_counts: dict[
        str,
        dict[str, int],
    ] = {}

    for company_id, company_result in (
        company_results.items()
    ):
        company_summary = (
            build_company_ai_summary(
                company_id=company_id,
                company_result=company_result,
            )
        )

        company_contexts.append(
            company_summary
        )

        company_name = company_summary[
            "company_name"
        ]

        engine_summary = company_summary[
            "engine_results"
        ]

        average_risk_score = (
            engine_summary.get(
                "average_risk_score"
            )
        )

        company_risk_scores[
            company_name
        ] = average_risk_score

        high_priority_cases = (
            engine_summary.get(
                "high_priority_cases",
                0,
            )
        )

        action_required_cases = (
            engine_summary.get(
                "action_required_cases",
                0,
            )
        )

        if isinstance(
            high_priority_cases,
            (int, float),
        ):
            total_high_priority_cases += (
                high_priority_cases
            )

        if isinstance(
            action_required_cases,
            (int, float),
        ):
            total_action_required_cases += (
                action_required_cases
            )

        risk_distribution = (
            engine_summary.get(
                "risk_distribution",
                {},
            )
        )

        for risk_level in (
            aggregate_risk_distribution
        ):
            value = risk_distribution.get(
                risk_level,
                0,
            )

            if isinstance(
                value,
                (int, float),
            ):
                aggregate_risk_distribution[
                    risk_level
                ] += int(value)

        business_summary = company_summary.get(
            "business_results",
            {},
        )

        for department, evaluation in (
            business_summary.items()
        ):
            status = str(
                evaluation.get(
                    "status",
                    "Not explicitly provided",
                )
            )

            if (
                department
                not in department_status_counts
            ):
                department_status_counts[
                    department
                ] = {}

            current_count = (
                department_status_counts[
                    department
                ].get(
                    status,
                    0,
                )
            )

            department_status_counts[
                department
            ][status] = current_count + 1

    numeric_risk_scores = [
        score
        for score in company_risk_scores.values()
        if isinstance(
            score,
            (int, float),
        )
    ]

    holding_average_risk_score = None

    if numeric_risk_scores:
        holding_average_risk_score = round(
            sum(numeric_risk_scores)
            / len(numeric_risk_scores),
            2,
        )

    engine_context = {
        "analysis_scope": "HOLDING",
        "company_count": len(
            company_contexts
        ),
        "holding_average_risk_score": (
            holding_average_risk_score
        ),
        "company_risk_scores": (
            company_risk_scores
        ),
        "aggregate_risk_distribution": (
            aggregate_risk_distribution
        ),
        "total_high_priority_cases": (
            total_high_priority_cases
        ),
        "total_action_required_cases": (
            total_action_required_cases
        ),
    }

    business_context = {
        "analysis_scope": "HOLDING",
        "company_count": len(
            company_contexts
        ),
        "department_status_counts": (
            department_status_counts
        ),
        "context_note": (
            "Detailed company-by-company department "
            "evaluations are supplied once in the "
            "holding context."
        ),
    }

    return (
        engine_context,
        business_context,
        company_contexts,
    )


def compact_holding_results(
    holding_results: dict[str, Any],
    company_contexts: list[
        dict[str, Any]
    ],
) -> dict[str, Any]:
    """
    Combine holding management findings with
    company-level summaries.

    The company summaries appear only here to
    prevent repeated AI context.
    """

    allowed_keys = (
        "holding_id",
        "holding_name",
        "risk_level",
        "overall_risk_level",
        "overall_risk",
        "overall_risk_score",
        "average_risk",
        "average_risk_score",
        "highest_risk_company",
        "lowest_risk_company",
        "company_ranking",
        "company_rankings",
        "company_scores",
        "company_risk_levels",
        "high_risk_companies",
        "critical_companies",
        "management_status",
        "management_interpretation",
        "executive_summary",
    )

    compact_results: dict[
        str,
        Any,
    ] = {
        "analysis_scope": "HOLDING",
        "company_count": len(
            company_contexts
        ),
    }

    for key in allowed_keys:
        value = holding_results.get(key)

        if value in (
            None,
            "",
            [],
            {},
        ):
            continue

        if isinstance(value, str):
            compact_results[key] = compact_text(
                value,
                max_length=400,
            )

        else:
            compact_results[key] = value

    holding_recommendations = []

    for recommendation_key in (
        "recommendations",
        "recommendation",
        "required_actions",
    ):
        holding_recommendations = (
            compact_string_list(
                holding_results.get(
                    recommendation_key
                ),
                max_items=4,
                max_length=200,
            )
        )

        if holding_recommendations:
            break

    if holding_recommendations:
        compact_results[
            "recommendations"
        ] = holding_recommendations

    compact_results["companies"] = (
        company_contexts
    )

    compact_results[
        "evidence_rules"
    ] = [
        (
            "Treat correlations as associations, "
            "not as proof of causality."
        ),
        (
            "Do not label a metric as a strength or "
            "weakness without a supplied target, "
            "threshold, benchmark, or comparison."
        ),
        (
            "Distinguish current evidence from "
            "hypothetical future scenarios."
        ),
        (
            "The lowest-risk company is not "
            "necessarily risk-free."
        ),
    ]

    return compact_results


def run_holding_ai_analysis(
    company_results: dict[
        str,
        dict[str, Any],
    ],
    holding_results: dict[str, Any],
    language: str = "en",
) -> dict[str, Any]:
    """
    Run the holding-level AI executive analysis
    with a bounded context size.
    """

    print_section(
        "ORIEN HOLDING AI ANALYSIS"
    )

    (
        engine_context,
        business_context,
        company_contexts,
    ) = build_holding_ai_context(
        company_results
    )

    compact_management_results = (
        compact_holding_results(
            holding_results=holding_results,
            company_contexts=company_contexts,
        )
    )

    print(
        "AI context prepared: "
        f"{len(company_contexts)} companies, "
        "compact Engine and Business summaries."
    )

    ai_report = run_ai_analysis(
        engine_results=engine_context,
        business_results=business_context,
        holding_results=(
            compact_management_results
        ),
        language=language,
    )

    print(
        "Holding-level AI analysis completed "
        "successfully."
    )

    return ai_report


def load_cached_ai_report(
    language: str,
) -> dict[str, Any] | None:
    """
    Load an existing holding AI report from reports/.

    This prevents a new Groq request when the English or Turkish
    report JSON already exists. The Engine and Business pipeline
    still runs so fresh company_results and holding_results remain
    available for chart generation.
    """

    normalized_language = str(language).strip().lower()
    report_path = REPORT_CACHE_FILES.get(
        normalized_language
    )

    if report_path is None:
        return None

    if not report_path.exists():
        print(
            f"No cached {normalized_language.upper()} "
            f"AI report found: {report_path}"
        )
        return None

    try:
        with report_path.open(
            "r",
            encoding="utf-8",
        ) as file:
            cached_report = json.load(file)

    except (
        OSError,
        json.JSONDecodeError,
    ) as error:
        print(
            f"Cached {normalized_language.upper()} "
            f"AI report could not be loaded: {error}"
        )
        return None

    if not isinstance(cached_report, dict):
        print(
            f"Cached {normalized_language.upper()} "
            "AI report is not a JSON object."
        )
        return None

    cached_report["language"] = normalized_language
    cached_report.setdefault(
        "analysis_scope",
        "holding",
    )

    print_section(
        f"USING CACHED "
        f"{normalized_language.upper()} AI REPORT"
    )

    print(
        f"Loaded existing report: {report_path}"
    )

    print(
        "Groq request skipped for this language."
    )

    return cached_report


def print_chart_data_diagnostics(
    company_results: dict[str, dict[str, Any]],
    holding_results: dict[str, Any],
) -> None:
    """
    Print the exact chart input structure before report generation.

    This diagnostic remains safe to keep in the project and helps verify
    which report_writer module is active and whether numeric company data
    is available to the chart generator.
    """

    print_section(
        "ORIEN CHART DATA DIAGNOSTICS"
    )

    print(
        "Active report_writer module: "
        f"{Path(report_writer_module.__file__).resolve()}"
    )

    print(
        "company_results type: "
        f"{type(company_results).__name__}"
    )

    print(
        "company count: "
        f"{len(company_results)}"
    )

    print(
        "holding_results type: "
        f"{type(holding_results).__name__}"
    )

    if not company_results:
        print(
            "No company results are available for charts."
        )
        return

    first_company_id, first_company = next(
        iter(company_results.items())
    )

    print(
        "first company id: "
        f"{first_company_id}"
    )

    print(
        "first company keys: "
        f"{list(first_company.keys())}"
    )

    engine_results = first_company.get(
        "engine_results",
        {},
    )

    print(
        "engine result keys: "
        f"{list(engine_results.keys())}"
        if isinstance(engine_results, dict)
        else "engine_results is not a dictionary"
    )

    if not isinstance(engine_results, dict):
        return

    analysis_result = engine_results.get(
        "analysis_result",
        {},
    )

    report_result = engine_results.get(
        "report_result",
        {},
    )

    print(
        "analysis result: "
        f"{analysis_result}"
    )

    print(
        "report result: "
        f"{report_result}"
    )


def print_generated_chart_diagnostics(
    language: str,
    report_paths: dict[str, Any],
) -> None:
    """
    Print chart paths returned by generate_reports and verify the files.
    """

    print_section(
        f"ORIEN {language.upper()} CHART OUTPUT"
    )

    chart_paths = report_paths.get(
        "charts",
        [],
    )

    print(
        "Charts returned by generate_reports: "
        f"{len(chart_paths)}"
    )

    if not chart_paths:
        print(
            "No chart paths were returned."
        )
        return

    for chart_path_value in chart_paths:
        chart_path = Path(chart_path_value)

        print(
            f"- {chart_path} | "
            f"exists={chart_path.exists()}"
        )


def print_holding_summary(
    data: pd.DataFrame,
    company_results: dict[
        str,
        dict[str, Any],
    ],
    holding_results: dict[str, Any],
) -> None:
    """
    Print a summary of the complete
    holding process.
    """

    print_section(
        "ORIEN HOLDING PROCESSING SUMMARY"
    )

    holding_name = data[
        "holding_name"
    ].iloc[0]

    print(
        f"Holding: {holding_name}"
    )

    print(
        f"Total records: {len(data)}"
    )

    print(
        "Total companies processed: "
        f"{len(company_results)}"
    )

    print(
        "Total departments represented: "
        f"{data['department_name'].nunique()}"
    )

    print(
        "Total months represented: "
        f"{data['month'].nunique()}"
    )

    overall_risk_level = (
        holding_results.get(
            "risk_level",
            holding_results.get(
                "overall_risk_level",
                "Unavailable",
            ),
        )
    )

    print(
        "Holding risk level: "
        f"{overall_risk_level}"
    )

    highest_risk_company = (
        holding_results.get(
            "highest_risk_company"
        )
    )

    if highest_risk_company:
        print(
            "Highest-risk company: "
            f"{highest_risk_company}"
        )

    lowest_risk_company = (
        holding_results.get(
            "lowest_risk_company"
        )
    )

    if lowest_risk_company:
        print(
            "Lowest-risk company: "
            f"{lowest_risk_company}"
        )

    print(
        "\nProcessed companies:"
    )

    for company_result in (
        company_results.values()
    ):
        print(
            "- "
            f"{company_result['company_name']} "
            f"({company_result['record_count']} "
            "records, "
            f"{company_result['department_count']} "
            "departments)"
        )


def print_report_paths(
    report_paths: dict[str, str],
) -> None:
    """
    Print generated report paths.
    """

    print_section(
        "ORIEN GENERATED REPORTS"
    )

    for report_format, report_path in (
        report_paths.items()
    ):
        print(
            f"{report_format.upper()}: "
            f"{report_path}"
        )



def _risk_label(score: Any, language: str) -> str:
    """Convert a numeric risk score into a readable portfolio label."""

    try:
        numeric_score = float(score)
    except (TypeError, ValueError):
        return "Belirsiz" if language == "tr" else "Unknown"

    if numeric_score < 25:
        return "Düşük" if language == "tr" else "Low"
    if numeric_score < 50:
        return "Orta" if language == "tr" else "Medium"
    if numeric_score < 75:
        return "Yüksek" if language == "tr" else "High"
    return "Kritik" if language == "tr" else "Critical"


def build_company_portfolio_report(
    company_results: dict[str, dict[str, Any]],
    language: str,
) -> dict[str, Any]:
    """
    Build a bilingual company portfolio report without an AI request.

    The narrative is derived directly from fresh Engine and Business
    outputs, so company reporting does not consume Groq quota.
    """

    normalized_language = str(language).strip().lower()
    if normalized_language not in {"en", "tr"}:
        raise ValueError("language must be either 'en' or 'tr'.")

    rows: list[dict[str, Any]] = []

    for company_id, company_result in company_results.items():
        engine_results = company_result.get("engine_results", {})
        report_result = engine_results.get("report_result", {})
        analysis_result = engine_results.get("analysis_result", {})

        risk_score = report_result.get("average_risk_score")
        try:
            sortable_risk = float(risk_score)
        except (TypeError, ValueError):
            sortable_risk = -1.0

        rows.append(
            {
                "company_id": company_id,
                "company_name": str(
                    company_result.get("company_name", company_id)
                ),
                "sector": str(company_result.get("sector", "N/A")),
                "risk_score": risk_score,
                "sortable_risk": sortable_risk,
                "risk_distribution": report_result.get(
                    "risk_distribution", {}
                ),
                "high_priority_cases": report_result.get(
                    "high_priority_cases", 0
                ),
                "action_required_cases": report_result.get(
                    "action_required_cases", 0
                ),
                "total_revenue": analysis_result.get("total_revenue"),
                "total_cost": analysis_result.get(
                    "total_operational_cost",
                    analysis_result.get("total_cost"),
                ),
                "satisfaction": analysis_result.get(
                    "average_customer_satisfaction",
                    analysis_result.get("avg_satisfaction"),
                ),
                "incidents": analysis_result.get("total_incidents"),
            }
        )

    ranked_rows = sorted(
        rows,
        key=lambda item: item["sortable_risk"],
        reverse=True,
    )

    valid_scores = [
        row["sortable_risk"]
        for row in rows
        if row["sortable_risk"] >= 0
    ]
    portfolio_average = (
        sum(valid_scores) / len(valid_scores)
        if valid_scores
        else None
    )

    total_action_required = sum(
        int(row["action_required_cases"] or 0)
        for row in rows
    )
    total_high_priority = sum(
        int(row["high_priority_cases"] or 0)
        for row in rows
    )

    if normalized_language == "tr":
        summary = (
            f"Portföyde {len(rows)} şirket değerlendirilmiştir. "
            f"Ortalama risk skoru "
            f"{portfolio_average:.2f}"
            if portfolio_average is not None
            else f"Portföyde {len(rows)} şirket değerlendirilmiştir."
        )
        if portfolio_average is not None:
            summary += (
                f" olup portföy sınıflandırması "
                f"{_risk_label(portfolio_average, 'tr')} düzeydedir. "
                f"Toplam {total_high_priority} yüksek öncelikli vaka ve "
                f"{total_action_required} aksiyon gerektiren vaka vardır."
            )

        findings = [
            (
                f"{index}. {row['company_name']} ({row['sector']}): "
                f"risk skoru {row['risk_score']}; "
                f"yüksek öncelikli vaka {row['high_priority_cases']}; "
                f"aksiyon gerektiren vaka {row['action_required_cases']}."
            )
            for index, row in enumerate(ranked_rows, start=1)
        ]

        recommendations = [
            (
                "En yüksek göreli risk skoruna sahip şirketlerde aksiyon "
                "gerektiren vakalar için yönetim incelemesi planlanmalıdır."
            ),
            (
                "Risk seviyeleri şirketler arasında karşılaştırmalı olarak "
                "izlenmeli; korelasyonlar nedensellik kanıtı olarak "
                "yorumlanmamalıdır."
            ),
            (
                "Müşteri memnuniyeti, operasyonel maliyet ve olay sayısı "
                "göstergeleri risk skorlarıyla birlikte düzenli takip "
                "edilmelidir."
            ),
        ]

        return {
            "analysis_scope": "company",
            "language": "tr",
            "provider": "ORIEN Engine and Business Evaluators",
            "Executive Summary": summary,
            "Portfolio and Company Findings": findings,
            "Decision Alignment": (
                "Şirket sıralaması, güncel Engine risk skorları ile "
                "yüksek öncelik ve aksiyon gereksinimi göstergelerine "
                "dayanmaktadır."
            ),
            "Strategic Recommendations": recommendations,
            "Executive Statement": (
                "Bu rapor şirket bazlı güncel hesaplamalardan otomatik "
                "üretilmiştir; yeni bir yapay zekâ isteği kullanmaz."
            ),
        }

    summary = (
        f"{len(rows)} companies were evaluated across the portfolio. "
        f"The average risk score is {portfolio_average:.2f}"
        if portfolio_average is not None
        else f"{len(rows)} companies were evaluated across the portfolio."
    )
    if portfolio_average is not None:
        summary += (
            f", corresponding to a {_risk_label(portfolio_average, 'en')} "
            f"portfolio classification. The portfolio contains "
            f"{total_high_priority} high-priority cases and "
            f"{total_action_required} action-required cases."
        )

    findings = [
        (
            f"{index}. {row['company_name']} ({row['sector']}): "
            f"risk score {row['risk_score']}; "
            f"high-priority cases {row['high_priority_cases']}; "
            f"action-required cases {row['action_required_cases']}."
        )
        for index, row in enumerate(ranked_rows, start=1)
    ]

    recommendations = [
        (
            "Schedule management review for action-required cases in "
            "companies with the highest relative risk scores."
        ),
        (
            "Track risk levels comparatively across companies and do not "
            "interpret correlations as proof of causality."
        ),
        (
            "Monitor customer satisfaction, operational cost, and incident "
            "indicators together with risk scores."
        ),
    ]

    return {
        "analysis_scope": "company",
        "language": "en",
        "provider": "ORIEN Engine and Business Evaluators",
        "Executive Summary": summary,
        "Portfolio and Company Findings": findings,
        "Decision Alignment": (
            "The company ranking is based on current Engine risk scores, "
            "high-priority cases, and action-required indicators."
        ),
        "Strategic Recommendations": recommendations,
        "Executive Statement": (
            "This report is generated automatically from current "
            "company-level calculations and does not use a new AI request."
        ),
    }


def build_holding_fallback_report(
    company_results: dict[str, dict[str, Any]],
    holding_results: dict[str, Any],
    language: str,
) -> dict[str, Any]:
    """
    Build a safe holding report when the AI provider is unavailable.

    This fallback keeps the pipeline operational without fabricating facts.
    """

    report = build_company_portfolio_report(
        company_results=company_results,
        language=language,
    )
    report["analysis_scope"] = "holding"
    report["provider"] = "ORIEN deterministic fallback"

    if language == "tr":
        report["Executive Statement"] = (
            "Yapay zekâ sağlayıcısına erişilemediği için bu holding raporu "
            "yalnızca güncel Engine, Business ve holding yönetim "
            "sonuçlarından üretilmiştir."
        )
    else:
        report["Executive Statement"] = (
            "Because the AI provider was unavailable, this holding report "
            "was generated only from current Engine, Business, and holding "
            "management results."
        )

    return report


def get_holding_report(
    company_results: dict[str, dict[str, Any]],
    holding_results: dict[str, Any],
    language: str,
) -> dict[str, Any]:
    """
    Reuse cached AI output, otherwise make at most one bounded AI request.

    If the provider rejects the request or quota is unavailable, a
    deterministic evidence-based fallback is returned.
    """

    cached_report = load_cached_ai_report(language)
    if cached_report is not None:
        return cached_report

    try:
        return run_holding_ai_analysis(
            company_results=company_results,
            holding_results=holding_results,
            language=language,
        )
    except Exception as error:
        print_section(
            f"ORIEN {language.upper()} AI FALLBACK"
        )
        print(
            "AI report request could not be completed. "
            f"Using deterministic fallback: {type(error).__name__}: {error}"
        )
        return build_holding_fallback_report(
            company_results=company_results,
            holding_results=holding_results,
            language=language,
        )


def main() -> None:
    """
    Run the complete ORIEN
    multi-company pipeline.
    """

    print_section(
        "ORIEN PIPELINE STARTED"
    )

    try:
        data = load_csv(
            DATA_PATH
        )

        data = prepare_enterprise_data(
            data
        )

        print_section(
            "ORIEN HOLDING DATASET"
        )

        print(
            "Dataset shape: "
            f"{data.shape[0]} rows, "
            f"{data.shape[1]} columns"
        )

        print(
            "Companies detected: "
            f"{data['company_id'].nunique()}"
        )

        print(
            "Departments detected: "
            f"{data['department_name'].nunique()}"
        )

        company_results = process_companies(
            data
        )

        holding_results = (
            run_holding_management_evaluation(
                company_results
            )
        )

        print_chart_data_diagnostics(
            company_results=company_results,
            holding_results=holding_results,
        )

        # Company reports are generated deterministically from fresh
        # Engine and Business outputs. This preserves meaningful analysis
        # without creating one AI request per company.
        company_chart_data = {
            "company_results": company_results,
            "holding_results": holding_results,
        }

        english_company_report = build_company_portfolio_report(
            company_results=company_results,
            language="en",
        )
        english_company_report_paths = generate_reports(
            report=english_company_report,
            report_name="company_analysis",
            chart_data=company_chart_data,
        )

        turkish_company_report = build_company_portfolio_report(
            company_results=company_results,
            language="tr",
        )
        turkish_company_report_paths = generate_reports(
            report=turkish_company_report,
            report_name="company_analysis",
            chart_data=company_chart_data,
        )

        english_report = get_holding_report(
            company_results=company_results,
            holding_results=holding_results,
            language="en",
        )
        english_report_paths = generate_reports(
            report=english_report,
            report_name="holding_analysis",
            chart_data=company_chart_data,
        )

        print_generated_chart_diagnostics(
            language="holding en",
            report_paths=english_report_paths,
        )

        turkish_report = get_holding_report(
            company_results=company_results,
            holding_results=holding_results,
            language="tr",
        )
        turkish_report_paths = generate_reports(
            report=turkish_report,
            report_name="holding_analysis",
            chart_data=company_chart_data,
        )

        print_generated_chart_diagnostics(
            language="holding tr",
            report_paths=turkish_report_paths,
        )

        print_holding_summary(
            data=data,
            company_results=company_results,
            holding_results=holding_results,
        )

        print_report_paths(
            english_company_report_paths
        )

        print_report_paths(
            turkish_company_report_paths
        )

        print_report_paths(
            english_report_paths
        )

        print_report_paths(
            turkish_report_paths
        )

        print_section(
            "ORIEN PIPELINE COMPLETED "
            "SUCCESSFULLY"
        )

        print(
            "Company-level Engine and Business evaluations, bilingual "
            "reports, and charts were completed without company AI calls."
        )

        print(
            "Holding-level management evaluation "
            "was completed."
        )

        print(
            "Holding-level AI executive analysis "
            "and report generation were completed."
        )

    except FileNotFoundError as error:
        print_section(
            "ORIEN FILE ERROR"
        )

        print(
            f"{type(error).__name__}: "
            f"{error}"
        )

    except (
        TypeError,
        ValueError,
    ) as error:
        print_section(
            "ORIEN CONFIGURATION OR DATA ERROR"
        )

        print(
            f"{type(error).__name__}: "
            f"{error}"
        )

    except Exception as error:
        print_section(
            "ORIEN PIPELINE ERROR"
        )

        print(
            f"{type(error).__name__}: "
            f"{error}"
        )


if __name__ == "__main__":
    main()