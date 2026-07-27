"""
ORIEN Explainability Module

This module generates human-readable explanations
for risk-based enterprise decisions within the ORIEN
decision intelligence pipeline.

The module explains:

- Overall risk score and risk level
- Decision recommendation
- Dominant risk category
- Category-level risk contribution
- Escalation level
- Response time
- Recommended management action

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any

import pandas as pd


RISK_EXPLANATIONS = {
    "LOW": (
        "Low risk detected. Current controls appear adequate "
        "and no immediate corrective action is required."
    ),
    "MEDIUM": (
        "Moderate risk detected. The record should be reviewed "
        "and monitored for possible deterioration."
    ),
    "HIGH": (
        "High risk detected. Management assessment and a defined "
        "corrective action plan are required."
    ),
    "CRITICAL": (
        "Critical risk detected. Immediate executive attention "
        "and corrective action are required."
    ),
    "UNKNOWN": (
        "The risk level could not be determined from the "
        "available data."
    ),
}


CATEGORY_LABELS = {
    "financial": "financial performance",
    "operational": "operational performance",
    "human_resources": "human resources",
    "inventory": "inventory and supply chain",
    "legal": "legal and compliance",
    "marketing": "marketing performance",
    "public_relations": "public relations and reputation",
    "research_development": (
        "research and development"
    ),
    "general": "general enterprise performance",
}


def _normalize_risk_level(
    risk_level: Any,
) -> str:
    """
    Normalize a raw risk level into a supported
    ORIEN risk classification.
    """

    if not isinstance(risk_level, str):
        return "UNKNOWN"

    normalized_level = (
        risk_level
        .strip()
        .upper()
    )

    if normalized_level not in RISK_EXPLANATIONS:
        return "UNKNOWN"

    return normalized_level


def _safe_text(
    value: Any,
    default: str,
) -> str:
    """
    Return a clean text value or a default.
    """

    if value is None:
        return default

    if pd.isna(value):
        return default

    text = str(value).strip()

    if not text:
        return default

    return text


def _safe_score(
    value: Any,
) -> float | None:
    """
    Convert a value into a valid numerical score.
    """

    numeric_value = pd.to_numeric(
        pd.Series([value]),
        errors="coerce",
    ).iloc[0]

    if pd.isna(numeric_value):
        return None

    return round(
        float(numeric_value),
        2,
    )


def _format_category_name(
    category_name: Any,
) -> str:
    """
    Convert an internal category key into
    human-readable text.
    """

    normalized_category = _safe_text(
        category_name,
        "general",
    ).lower()

    return CATEGORY_LABELS.get(
        normalized_category,
        normalized_category.replace(
            "_",
            " ",
        ),
    )


def _build_explanation(
    row: pd.Series,
) -> str:
    """
    Build one complete human-readable explanation.
    """

    risk_level = _normalize_risk_level(
        row.get("risk_level")
    )

    risk_score = _safe_score(
        row.get("risk_score")
    )

    decision = _safe_text(
        row.get("decision"),
        "No decision recommendation is available.",
    )

    dominant_category = _safe_text(
        row.get("dominant_risk_category"),
        "general",
    )

    dominant_category_label = (
        _format_category_name(
            dominant_category
        )
    )

    dominant_risk_score = _safe_score(
        row.get("dominant_risk_score")
    )

    escalation_level = _safe_text(
        row.get("escalation_level"),
        "No escalation level is available.",
    )

    response_time = _safe_text(
        row.get("response_time"),
        "No response time is available.",
    )

    recommended_action = _safe_text(
        row.get("recommended_action"),
        "Review the available risk indicators.",
    )

    decision_reason = _safe_text(
        row.get("decision_reason"),
        "",
    )

    explanation_parts: list[str] = []

    if risk_score is not None:
        explanation_parts.append(
            f"The overall risk score is "
            f"{risk_score:.2f}, classified as "
            f"{risk_level}."
        )
    else:
        explanation_parts.append(
            f"The assigned risk level is "
            f"{risk_level}."
        )

    explanation_parts.append(
        RISK_EXPLANATIONS[risk_level]
    )

    if dominant_risk_score is not None:
        explanation_parts.append(
            f"The main risk driver is "
            f"{dominant_category_label}, with a "
            f"category risk score of "
            f"{dominant_risk_score:.2f}."
        )
    else:
        explanation_parts.append(
            f"The main available risk area is "
            f"{dominant_category_label}."
        )

    explanation_parts.append(
        f"Decision: {decision}."
    )

    explanation_parts.append(
        f"Escalation level: "
        f"{escalation_level}."
    )

    explanation_parts.append(
        f"Expected response time: "
        f"{response_time}."
    )

    explanation_parts.append(
        f"Recommended action: "
        f"{recommended_action}"
    )

    if decision_reason:
        explanation_parts.append(
            f"Decision basis: "
            f"{decision_reason}"
        )

    return " ".join(
        explanation_parts
    )


def _build_summary_explanation(
    row: pd.Series,
) -> str:
    """
    Build a shorter explanation for reports,
    dashboards, and executive summaries.
    """

    risk_level = _normalize_risk_level(
        row.get("risk_level")
    )

    risk_score = _safe_score(
        row.get("risk_score")
    )

    dominant_category = (
        _format_category_name(
            row.get(
                "dominant_risk_category",
                "general",
            )
        )
    )

    recommended_action = _safe_text(
        row.get("recommended_action"),
        "Review the available risk indicators.",
    )

    if risk_score is None:
        return (
            f"{risk_level} risk detected, mainly related "
            f"to {dominant_category}. "
            f"{recommended_action}"
        )

    return (
        f"{risk_level} risk detected at "
        f"{risk_score:.2f}, mainly related to "
        f"{dominant_category}. "
        f"{recommended_action}"
    )


def generate_explanations(
    data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate human-readable explanations from
    risk and decision engine results.

    Args:
        data:
            Dataset containing at least:
            - risk_score
            - risk_level

            The function can also use:
            - decision
            - dominant_risk_category
            - dominant_risk_score
            - escalation_level
            - response_time
            - recommended_action
            - decision_reason

    Returns:
        Dataset containing:
        - explanation
        - explanation_summary

    Raises:
        TypeError:
            If the input is not a pandas DataFrame.

        ValueError:
            If the dataset is empty or required
            columns are missing.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError(
            "Explainability input must be a "
            "pandas DataFrame."
        )

    if data.empty:
        raise ValueError(
            "Explainability module cannot process "
            "an empty dataset."
        )

    result = data.copy()

    required_columns = [
        "risk_score",
        "risk_level",
    ]

    missing_columns = [
        column_name
        for column_name in required_columns
        if column_name not in result.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            f"{missing_columns}"
        )

    result["risk_level"] = (
        result["risk_level"]
        .apply(_normalize_risk_level)
    )

    result["risk_score"] = pd.to_numeric(
        result["risk_score"],
        errors="coerce",
    )

    result["explanation"] = result.apply(
        _build_explanation,
        axis=1,
    )

    result["explanation_summary"] = (
        result.apply(
            _build_summary_explanation,
            axis=1,
        )
    )

    return result