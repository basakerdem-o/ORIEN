"""
ORIEN Decision Engine Module

This module generates explainable decision recommendations
from enterprise risk scores and category-level risk indicators.

The engine supports:

- Record-level decision generation
- Risk-based priority assignment
- Action-required identification
- Dominant risk category detection
- Department-specific recommendations
- Escalation and response guidance

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any

import pandas as pd


ACTION_THRESHOLD = 60.0

CRITICAL_ACTION_THRESHOLD = 80.0


RISK_PRIORITY = {
    "UNKNOWN": 0,
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}


DECISION_MAP = {
    "LOW": "No immediate action required",
    "MEDIUM": "Review recommended",
    "HIGH": "Further assessment required",
    "CRITICAL": "Immediate attention required",
    "UNKNOWN": "Risk assessment unavailable",
}


ESCALATION_MAP = {
    "LOW": "Routine monitoring",
    "MEDIUM": "Department review",
    "HIGH": "Management escalation",
    "CRITICAL": "Executive escalation",
    "UNKNOWN": "Data validation required",
}


RESPONSE_TIME_MAP = {
    "LOW": "Periodic review",
    "MEDIUM": "Review within 30 days",
    "HIGH": "Review within 7 days",
    "CRITICAL": "Immediate review",
    "UNKNOWN": "Review after data validation",
}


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


CATEGORY_LABELS = {
    "financial": "Financial",
    "operational": "Operational",
    "human_resources": "Human Resources",
    "inventory": "Inventory and Supply Chain",
    "legal": "Legal and Compliance",
    "marketing": "Marketing",
    "public_relations": "Public Relations",
    "research_development": (
        "Research and Development"
    ),
    "general": "General Enterprise",
}


CATEGORY_RECOMMENDATIONS = {
    "financial": {
        "LOW": (
            "Maintain current financial controls "
            "and continue periodic budget monitoring."
        ),
        "MEDIUM": (
            "Review cost structure, budget variance, "
            "profitability, and cash-flow performance."
        ),
        "HIGH": (
            "Initiate financial performance assessment "
            "and implement cost and liquidity controls."
        ),
        "CRITICAL": (
            "Escalate financial exposure immediately "
            "and prepare an executive recovery plan."
        ),
    },
    "operational": {
        "LOW": (
            "Maintain current operational controls "
            "and routine performance monitoring."
        ),
        "MEDIUM": (
            "Review process efficiency, incidents, "
            "downtime, and productivity indicators."
        ),
        "HIGH": (
            "Launch an operational improvement plan "
            "with responsible owners and deadlines."
        ),
        "CRITICAL": (
            "Activate immediate operational response "
            "and business continuity procedures."
        ),
    },
    "human_resources": {
        "LOW": (
            "Maintain current workforce practices "
            "and periodic employee monitoring."
        ),
        "MEDIUM": (
            "Review employee turnover, absenteeism, "
            "training, and satisfaction indicators."
        ),
        "HIGH": (
            "Implement a workforce retention and "
            "employee engagement action plan."
        ),
        "CRITICAL": (
            "Escalate workforce instability and "
            "activate urgent HR intervention."
        ),
    },
    "inventory": {
        "LOW": (
            "Maintain current inventory controls "
            "and supplier monitoring."
        ),
        "MEDIUM": (
            "Review stock levels, obsolete inventory, "
            "stockouts, and supplier delays."
        ),
        "HIGH": (
            "Implement inventory optimization and "
            "supplier recovery actions."
        ),
        "CRITICAL": (
            "Escalate supply-chain disruption and "
            "activate continuity measures."
        ),
    },
    "legal": {
        "LOW": (
            "Maintain routine compliance monitoring "
            "and contract controls."
        ),
        "MEDIUM": (
            "Review legal cases, contract delays, "
            "and compliance exceptions."
        ),
        "HIGH": (
            "Initiate a focused legal and compliance "
            "assessment."
        ),
        "CRITICAL": (
            "Escalate legal or compliance exposure "
            "to executive management immediately."
        ),
    },
    "marketing": {
        "LOW": (
            "Maintain current campaign monitoring "
            "and acquisition controls."
        ),
        "MEDIUM": (
            "Review marketing ROI, campaign success, "
            "and customer acquisition costs."
        ),
        "HIGH": (
            "Reallocate marketing resources and "
            "correct underperforming campaigns."
        ),
        "CRITICAL": (
            "Suspend materially ineffective campaigns "
            "and initiate an urgent marketing review."
        ),
    },
    "public_relations": {
        "LOW": (
            "Maintain routine reputation and media "
            "monitoring."
        ),
        "MEDIUM": (
            "Review negative news, media visibility, "
            "and reputation indicators."
        ),
        "HIGH": (
            "Prepare a reputation recovery and "
            "stakeholder communication plan."
        ),
        "CRITICAL": (
            "Activate crisis communication and "
            "executive reputation management."
        ),
    },
    "research_development": {
        "LOW": (
            "Maintain current innovation governance "
            "and project monitoring."
        ),
        "MEDIUM": (
            "Review project delays, innovation output, "
            "and research budget adequacy."
        ),
        "HIGH": (
            "Reprioritize research projects and "
            "strengthen delivery governance."
        ),
        "CRITICAL": (
            "Escalate major project failure risks "
            "and restructure the innovation portfolio."
        ),
    },
    "general": {
        "LOW": (
            "Maintain routine monitoring and current "
            "management controls."
        ),
        "MEDIUM": (
            "Review the record and investigate the "
            "main contributors to risk."
        ),
        "HIGH": (
            "Perform a detailed assessment and assign "
            "a responsible management owner."
        ),
        "CRITICAL": (
            "Initiate immediate executive review and "
            "corrective action."
        ),
    },
}


def _normalize_risk_level(
    risk_level: Any,
) -> str:
    """
    Normalize a raw risk level into a standard
    ORIEN risk classification.
    """

    if not isinstance(risk_level, str):
        return "UNKNOWN"

    normalized_level = (
        risk_level
        .strip()
        .upper()
    )

    if normalized_level not in RISK_PRIORITY:
        return "UNKNOWN"

    return normalized_level


def _find_dominant_risk_category(
    row: pd.Series,
) -> tuple[str, float | None]:
    """
    Determine the category with the highest available
    risk score for one record.

    Args:
        row: One dataset row.

    Returns:
        Tuple containing:
        - dominant category key
        - dominant category score
    """

    category_scores: dict[str, float] = {}

    for category_name, column_name in (
        CATEGORY_COLUMNS.items()
    ):
        if column_name not in row.index:
            continue

        value = pd.to_numeric(
            pd.Series([row[column_name]]),
            errors="coerce",
        ).iloc[0]

        if pd.notna(value):
            category_scores[
                category_name
            ] = float(value)

    if not category_scores:
        return "general", None

    dominant_category = max(
        category_scores,
        key=category_scores.get,
    )

    return (
        dominant_category,
        round(
            category_scores[
                dominant_category
            ],
            2,
        ),
    )


def _generate_recommendation(
    category_name: str,
    risk_level: str,
) -> str:
    """
    Generate a category-specific recommendation.
    """

    category_recommendations = (
        CATEGORY_RECOMMENDATIONS.get(
            category_name,
            CATEGORY_RECOMMENDATIONS["general"],
        )
    )

    return category_recommendations.get(
        risk_level,
        (
            "Validate the available risk data before "
            "making a management decision."
        ),
    )


def _determine_action_required(
    risk_score: float,
    risk_level: str,
) -> bool:
    """
    Determine whether a record requires action.
    """

    return bool(
        risk_score > ACTION_THRESHOLD
        or risk_level in {
            "HIGH",
            "CRITICAL",
        }
    )


def _determine_critical_action(
    risk_score: float,
    risk_level: str,
) -> bool:
    """
    Determine whether immediate critical action
    is required.
    """

    return bool(
        risk_score > CRITICAL_ACTION_THRESHOLD
        or risk_level == "CRITICAL"
    )


def _build_decision_reason(
    risk_score: float,
    risk_level: str,
    dominant_category: str,
    dominant_category_score: float | None,
) -> str:
    """
    Create an explainable reason for the decision.
    """

    category_label = CATEGORY_LABELS.get(
        dominant_category,
        CATEGORY_LABELS["general"],
    )

    if dominant_category_score is None:
        return (
            f"Overall risk score is {risk_score:.2f} "
            f"and the assigned risk level is "
            f"{risk_level}. No category-level score "
            "was available."
        )

    return (
        f"Overall risk score is {risk_score:.2f} "
        f"with a {risk_level} risk level. "
        f"The highest category risk is "
        f"{category_label} at "
        f"{dominant_category_score:.2f}."
    )


def generate_decisions(
    data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate decision recommendations from enterprise
    risk scores and risk categories.

    Args:
        data:
            Dataset containing at least:
            - risk_score
            - risk_level

    Returns:
        Dataset containing:
        - decision
        - priority
        - action_required
        - critical_action_required
        - escalation_level
        - response_time
        - dominant_risk_category
        - dominant_risk_score
        - recommended_action
        - decision_reason
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError(
            "Decision engine input must be a "
            "pandas DataFrame."
        )

    if data.empty:
        raise ValueError(
            "Decision engine cannot process an "
            "empty dataset."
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

    result["risk_score"] = (
        result["risk_score"]
        .clip(
            lower=0,
            upper=100,
        )
        .round(2)
    )

    normalized_risk_levels = (
        result["risk_level"]
        .apply(_normalize_risk_level)
    )

    result["risk_level"] = (
        normalized_risk_levels
    )

    result["decision"] = (
        normalized_risk_levels
        .map(DECISION_MAP)
    )

    result["priority"] = (
        normalized_risk_levels
        .map(RISK_PRIORITY)
        .fillna(0)
        .astype(int)
    )

    result["escalation_level"] = (
        normalized_risk_levels
        .map(ESCALATION_MAP)
    )

    result["response_time"] = (
        normalized_risk_levels
        .map(RESPONSE_TIME_MAP)
    )

    dominant_results = result.apply(
        _find_dominant_risk_category,
        axis=1,
    )

    result[
        "dominant_risk_category"
    ] = dominant_results.apply(
        lambda value: value[0]
    )

    result[
        "dominant_risk_score"
    ] = dominant_results.apply(
        lambda value: value[1]
    )

    result["action_required"] = [
        _determine_action_required(
            risk_score=risk_score,
            risk_level=risk_level,
        )
        for risk_score, risk_level in zip(
            result["risk_score"],
            result["risk_level"],
        )
    ]

    result[
        "critical_action_required"
    ] = [
        _determine_critical_action(
            risk_score=risk_score,
            risk_level=risk_level,
        )
        for risk_score, risk_level in zip(
            result["risk_score"],
            result["risk_level"],
        )
    ]

    result["recommended_action"] = [
        _generate_recommendation(
            category_name=category_name,
            risk_level=risk_level,
        )
        for category_name, risk_level in zip(
            result[
                "dominant_risk_category"
            ],
            result["risk_level"],
        )
    ]

    result["decision_reason"] = [
        _build_decision_reason(
            risk_score=risk_score,
            risk_level=risk_level,
            dominant_category=category_name,
            dominant_category_score=(
                category_score
            ),
        )
        for (
            risk_score,
            risk_level,
            category_name,
            category_score,
        ) in zip(
            result["risk_score"],
            result["risk_level"],
            result[
                "dominant_risk_category"
            ],
            result[
                "dominant_risk_score"
            ],
        )
    ]

    return result