"""
ORIEN Report Generator Module

This module generates structured summary reports
from the final decision results produced by the
ORIEN decision intelligence pipeline.

The report generator supports:

- Record-level risk summaries
- Risk and decision distributions
- Priority and action metrics
- Category-level risk summaries
- Department-level summaries
- Company-level summaries
- Time-based risk summaries
- Highest-risk record identification
- Executive escalation metrics

The original report fields are preserved for
compatibility with existing business evaluators.

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any

import pandas as pd


CATEGORY_COLUMNS = {
    "financial": "financial_risk_score",
    "operational": "operational_risk_score",
    "human_resources": (
        "human_resources_risk_score"
    ),
    "inventory": "inventory_risk_score",
    "legal": "legal_risk_score",
    "marketing": "marketing_risk_score",
    "public_relations": (
        "public_relations_risk_score"
    ),
    "research_development": (
        "research_development_risk_score"
    ),
}


RISK_ORDER = [
    "LOW",
    "MEDIUM",
    "HIGH",
    "CRITICAL",
    "UNKNOWN",
]


def _validate_input(
    decision_result: pd.DataFrame,
) -> None:
    """
    Validate the report generator input.
    """

    if not isinstance(
        decision_result,
        pd.DataFrame,
    ):
        raise TypeError(
            "Report generator input must be a "
            "pandas DataFrame."
        )

    if decision_result.empty:
        raise ValueError(
            "Report generator cannot process an "
            "empty dataset."
        )

    required_columns = [
        "risk_score",
        "risk_level",
        "decision",
        "priority",
        "action_required",
    ]

    missing_columns = [
        column_name
        for column_name in required_columns
        if column_name not in decision_result.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            f"{missing_columns}"
        )


def _normalize_risk_level(
    risk_level: Any,
) -> str:
    """
    Normalize risk levels into standard ORIEN values.
    """

    if not isinstance(risk_level, str):
        return "UNKNOWN"

    normalized_level = (
        risk_level
        .strip()
        .upper()
    )

    if normalized_level not in RISK_ORDER:
        return "UNKNOWN"

    return normalized_level


def _create_distribution(
    values: pd.Series,
) -> dict[str, int]:
    """
    Create a clean dictionary distribution.
    """

    distribution = (
        values
        .dropna()
        .astype(str)
        .value_counts()
        .to_dict()
    )

    return {
        str(key): int(value)
        for key, value in distribution.items()
    }


def _create_risk_distribution(
    risk_levels: pd.Series,
) -> dict[str, int]:
    """
    Create a risk distribution containing all
    standard ORIEN risk levels.
    """

    normalized_levels = risk_levels.apply(
        _normalize_risk_level
    )

    counts = normalized_levels.value_counts()

    return {
        risk_level: int(
            counts.get(
                risk_level,
                0,
            )
        )
        for risk_level in RISK_ORDER
    }


def _safe_mean(
    values: pd.Series,
) -> float:
    """
    Calculate a safe rounded mean.
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    if numeric_values.dropna().empty:
        return 0.0

    return round(
        float(numeric_values.mean()),
        2,
    )


def _safe_max(
    values: pd.Series,
) -> float:
    """
    Calculate a safe rounded maximum.
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    if numeric_values.dropna().empty:
        return 0.0

    return round(
        float(numeric_values.max()),
        2,
    )


def _safe_min(
    values: pd.Series,
) -> float:
    """
    Calculate a safe rounded minimum.
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    if numeric_values.dropna().empty:
        return 0.0

    return round(
        float(numeric_values.min()),
        2,
    )


def _safe_boolean_sum(
    values: pd.Series,
) -> int:
    """
    Count truthy values safely.
    """

    normalized_values = values.fillna(
        False
    ).astype(bool)

    return int(
        normalized_values.sum()
    )


def _generate_category_summary(
    data: pd.DataFrame,
) -> dict[str, dict[str, Any]]:
    """
    Generate risk summaries for each supported
    enterprise risk category.
    """

    category_summary: dict[
        str,
        dict[str, Any],
    ] = {}

    for category_name, column_name in (
        CATEGORY_COLUMNS.items()
    ):
        if column_name not in data.columns:
            continue

        category_values = pd.to_numeric(
            data[column_name],
            errors="coerce",
        )

        valid_values = category_values.dropna()

        if valid_values.empty:
            continue

        category_summary[category_name] = {
            "average_risk_score": round(
                float(valid_values.mean()),
                2,
            ),
            "maximum_risk_score": round(
                float(valid_values.max()),
                2,
            ),
            "minimum_risk_score": round(
                float(valid_values.min()),
                2,
            ),
            "records_evaluated": int(
                valid_values.count()
            ),
            "high_risk_records": int(
                (valid_values >= 60).sum()
            ),
            "critical_risk_records": int(
                (valid_values >= 80).sum()
            ),
        }

    return category_summary


def _generate_group_summary(
    data: pd.DataFrame,
    group_column: str,
) -> dict[str, dict[str, Any]]:
    """
    Generate summaries grouped by company,
    department, sector, or another identifier.
    """

    if group_column not in data.columns:
        return {}

    grouped_summary: dict[
        str,
        dict[str, Any],
    ] = {}

    valid_data = data.dropna(
        subset=[group_column]
    )

    for group_name, group_data in valid_data.groupby(
        group_column,
        dropna=False,
    ):
        normalized_risk_levels = (
            group_data["risk_level"]
            .apply(_normalize_risk_level)
        )

        group_entry: dict[str, Any] = {
            "record_count": int(
                len(group_data)
            ),
            "average_risk_score": _safe_mean(
                group_data["risk_score"]
            ),
            "maximum_risk_score": _safe_max(
                group_data["risk_score"]
            ),
            "minimum_risk_score": _safe_min(
                group_data["risk_score"]
            ),
            "risk_distribution": (
                _create_risk_distribution(
                    normalized_risk_levels
                )
            ),
            "high_priority_cases": int(
                (
                    pd.to_numeric(
                        group_data["priority"],
                        errors="coerce",
                    ) >= 3
                ).sum()
            ),
            "action_required_cases": (
                _safe_boolean_sum(
                    group_data[
                        "action_required"
                    ]
                )
            ),
        }

        if (
            "critical_action_required"
            in group_data.columns
        ):
            group_entry[
                "critical_action_required_cases"
            ] = _safe_boolean_sum(
                group_data[
                    "critical_action_required"
                ]
            )

        if (
            "dominant_risk_category"
            in group_data.columns
        ):
            dominant_distribution = (
                _create_distribution(
                    group_data[
                        "dominant_risk_category"
                    ]
                )
            )

            group_entry[
                "dominant_risk_distribution"
            ] = dominant_distribution

            if dominant_distribution:
                group_entry[
                    "most_common_risk_category"
                ] = max(
                    dominant_distribution,
                    key=dominant_distribution.get,
                )
            else:
                group_entry[
                    "most_common_risk_category"
                ] = None

        grouped_summary[
            str(group_name)
        ] = group_entry

    return grouped_summary


def _generate_time_summary(
    data: pd.DataFrame,
) -> list[dict[str, Any]]:
    """
    Generate monthly or yearly risk summaries
    when time columns are available.
    """

    if (
        "year" not in data.columns
        and "month" not in data.columns
    ):
        return []

    grouping_columns: list[str] = []

    if "year" in data.columns:
        grouping_columns.append("year")

    if "month" in data.columns:
        grouping_columns.append("month")

    time_summary: list[
        dict[str, Any]
    ] = []

    grouped_data = data.groupby(
        grouping_columns,
        dropna=False,
    )

    for group_key, group_data in grouped_data:
        if not isinstance(
            group_key,
            tuple,
        ):
            group_key = (
                group_key,
            )

        period_data = dict(
            zip(
                grouping_columns,
                group_key,
            )
        )

        period_data.update(
            {
                "record_count": int(
                    len(group_data)
                ),
                "average_risk_score": (
                    _safe_mean(
                        group_data[
                            "risk_score"
                        ]
                    )
                ),
                "high_priority_cases": int(
                    (
                        pd.to_numeric(
                            group_data[
                                "priority"
                            ],
                            errors="coerce",
                        ) >= 3
                    ).sum()
                ),
                "action_required_cases": (
                    _safe_boolean_sum(
                        group_data[
                            "action_required"
                        ]
                    )
                ),
            }
        )

        time_summary.append(
            period_data
        )

    return time_summary


def _generate_top_risk_records(
    data: pd.DataFrame,
    record_limit: int = 10,
) -> list[dict[str, Any]]:
    """
    Return the highest-risk records with
    organizational and decision details.
    """

    sorted_data = data.sort_values(
        by="risk_score",
        ascending=False,
    ).head(record_limit)

    preferred_columns = [
        "record_id",
        "entity_id",
        "company_id",
        "company_name",
        "sector",
        "department_id",
        "department_name",
        "year",
        "month",
        "risk_score",
        "risk_level",
        "decision",
        "priority",
        "action_required",
        "critical_action_required",
        "dominant_risk_category",
        "dominant_risk_score",
        "escalation_level",
        "response_time",
        "recommended_action",
        "explanation_summary",
    ]

    available_columns = [
        column_name
        for column_name in preferred_columns
        if column_name in sorted_data.columns
    ]

    top_records: list[
        dict[str, Any]
    ] = []

    for _, row in sorted_data[
        available_columns
    ].iterrows():
        record: dict[str, Any] = {}

        for column_name in available_columns:
            value = row[column_name]

            if pd.isna(value):
                record[column_name] = None

            elif isinstance(
                value,
                bool,
            ):
                record[column_name] = bool(
                    value
                )

            elif isinstance(
                value,
                int,
            ):
                record[column_name] = int(
                    value
                )

            elif isinstance(
                value,
                float,
            ):
                record[column_name] = round(
                    float(value),
                    2,
                )

            else:
                record[column_name] = str(
                    value
                )

        top_records.append(
            record
        )

    return top_records


def _generate_executive_summary(
    report: dict[str, Any],
) -> str:
    """
    Generate a concise executive summary
    from aggregated report metrics.
    """

    entity_count = report[
        "entity_count"
    ]

    average_risk_score = report[
        "average_risk_score"
    ]

    high_priority_cases = report[
        "high_priority_cases"
    ]

    action_required_cases = report[
        "action_required_cases"
    ]

    critical_risk_cases = report[
        "risk_distribution"
    ].get(
        "CRITICAL",
        0,
    )

    high_risk_cases = report[
        "risk_distribution"
    ].get(
        "HIGH",
        0,
    )

    return (
        f"{entity_count} enterprise records were "
        f"evaluated. The average risk score is "
        f"{average_risk_score:.2f}. "
        f"{high_risk_cases} records are classified "
        f"as HIGH risk and {critical_risk_cases} "
        f"records are classified as CRITICAL risk. "
        f"{high_priority_cases} records have high "
        f"priority and {action_required_cases} "
        f"records require management action."
    )


def generate_report(
    decision_result: pd.DataFrame,
) -> dict[str, Any]:
    """
    Generate a structured enterprise report from
    final decision and explainability results.

    Args:
        decision_result:
            Dataset containing final risk,
            decision, and explanation outputs.

    Returns:
        Dictionary containing record-level,
        department-level, company-level, and
        executive report metrics.
    """

    _validate_input(
        decision_result
    )

    result = decision_result.copy()

    result["risk_score"] = pd.to_numeric(
        result["risk_score"],
        errors="coerce",
    )

    if result["risk_score"].isna().any():
        invalid_count = int(
            result["risk_score"]
            .isna()
            .sum()
        )

        raise ValueError(
            f"Risk score contains {invalid_count} "
            "invalid or missing values."
        )

    result["risk_level"] = (
        result["risk_level"]
        .apply(_normalize_risk_level)
    )

    result["priority"] = pd.to_numeric(
        result["priority"],
        errors="coerce",
    ).fillna(0)

    report: dict[str, Any] = {
        # Original fields preserved for compatibility.
        "entity_count": int(
            len(result)
        ),
        "risk_distribution": (
            _create_risk_distribution(
                result["risk_level"]
            )
        ),
        "decision_distribution": (
            _create_distribution(
                result["decision"]
            )
        ),
        "average_risk_score": _safe_mean(
            result["risk_score"]
        ),
        "high_priority_cases": int(
            (
                result["priority"] >= 3
            ).sum()
        ),
        "action_required_cases": (
            _safe_boolean_sum(
                result[
                    "action_required"
                ]
            )
        ),

        # Additional enterprise metrics.
        "maximum_risk_score": _safe_max(
            result["risk_score"]
        ),
        "minimum_risk_score": _safe_min(
            result["risk_score"]
        ),
        "low_risk_cases": int(
            (
                result["risk_level"]
                == "LOW"
            ).sum()
        ),
        "medium_risk_cases": int(
            (
                result["risk_level"]
                == "MEDIUM"
            ).sum()
        ),
        "high_risk_cases": int(
            (
                result["risk_level"]
                == "HIGH"
            ).sum()
        ),
        "critical_risk_cases": int(
            (
                result["risk_level"]
                == "CRITICAL"
            ).sum()
        ),
    }

    if (
        "critical_action_required"
        in result.columns
    ):
        report[
            "critical_action_required_cases"
        ] = _safe_boolean_sum(
            result[
                "critical_action_required"
            ]
        )
    else:
        report[
            "critical_action_required_cases"
        ] = int(
            (
                result["risk_level"]
                == "CRITICAL"
            ).sum()
        )

    if "escalation_level" in result.columns:
        report[
            "escalation_distribution"
        ] = _create_distribution(
            result[
                "escalation_level"
            ]
        )

    if "response_time" in result.columns:
        report[
            "response_time_distribution"
        ] = _create_distribution(
            result[
                "response_time"
            ]
        )

    if (
        "dominant_risk_category"
        in result.columns
    ):
        dominant_risk_distribution = (
            _create_distribution(
                result[
                    "dominant_risk_category"
                ]
            )
        )

        report[
            "dominant_risk_distribution"
        ] = dominant_risk_distribution

        if dominant_risk_distribution:
            report[
                "most_common_risk_category"
            ] = max(
                dominant_risk_distribution,
                key=(
                    dominant_risk_distribution.get
                ),
            )
        else:
            report[
                "most_common_risk_category"
            ] = None

    report["category_risk_summary"] = (
        _generate_category_summary(
            result
        )
    )

    report["department_summary"] = (
        _generate_group_summary(
            data=result,
            group_column="department_name",
        )
    )

    report["company_summary"] = (
        _generate_group_summary(
            data=result,
            group_column="company_name",
        )
    )

    report["sector_summary"] = (
        _generate_group_summary(
            data=result,
            group_column="sector",
        )
    )

    report["time_summary"] = (
        _generate_time_summary(
            result
        )
    )

    report["top_risk_records"] = (
        _generate_top_risk_records(
            data=result,
            record_limit=10,
        )
    )

    report["executive_summary"] = (
        _generate_executive_summary(
            report
        )
    )

    return report