"""
ORIEN Risk Engine Module

This module calculates sector-independent risk scores
for company, department, and monthly enterprise records.

The engine evaluates available indicators across:

- Financial performance
- Operational performance
- Human resources
- Inventory and supply chain
- Legal and compliance
- Marketing
- Public relations
- Research and development

Only indicators available in the supplied dataset are used.
Missing indicators do not automatically reduce or increase risk.

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any

import numpy as np
import pandas as pd


RISK_LEVEL_BINS = [
    -np.inf,
    30,
    60,
    80,
    np.inf,
]

RISK_LEVEL_LABELS = [
    "LOW",
    "MEDIUM",
    "HIGH",
    "CRITICAL",
]


def _numeric_series(
    data: pd.DataFrame,
    column_name: str,
) -> pd.Series:
    """
    Convert a column to a numeric pandas Series.

    Invalid values are converted to NaN.
    """

    return pd.to_numeric(
        data[column_name],
        errors="coerce",
    )


def _to_percentage(
    values: pd.Series,
) -> pd.Series:
    """
    Convert decimal rates to percentages when necessary.

    Examples:
        0.25 becomes 25
        25 remains 25
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    valid_values = numeric_values.dropna()

    if valid_values.empty:
        return numeric_values

    maximum_absolute_value = (
        valid_values.abs().max()
    )

    if maximum_absolute_value <= 1.5:
        return numeric_values * 100

    return numeric_values


def _safe_ratio(
    numerator: pd.Series,
    denominator: pd.Series,
) -> pd.Series:
    """
    Safely divide two numeric Series.

    Zero denominators are converted to NaN.
    """

    safe_denominator = denominator.replace(
        0,
        np.nan,
    )

    return numerator.div(
        safe_denominator
    )


def _higher_value_risk(
    values: pd.Series,
    maximum_acceptable_value: float,
) -> pd.Series:
    """
    Calculate risk where higher values indicate
    greater risk.
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    return (
        numeric_values
        .clip(lower=0)
        .div(maximum_acceptable_value)
        .clip(lower=0, upper=1)
    )


def _lower_percentage_risk(
    values: pd.Series,
) -> pd.Series:
    """
    Calculate risk where lower percentage values
    indicate greater risk.
    """

    percentage_values = _to_percentage(
        values
    ).clip(
        lower=0,
        upper=100,
    )

    return (
        100 - percentage_values
    ).div(100)


def _negative_value_risk(
    values: pd.Series,
    reference_values: pd.Series,
    maximum_negative_ratio: float = 0.50,
) -> pd.Series:
    """
    Calculate risk from negative monetary values.

    Positive values produce zero risk.
    Negative values are measured relative to
    a reference value such as revenue.
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    numeric_reference = pd.to_numeric(
        reference_values,
        errors="coerce",
    ).abs()

    negative_amount = (
        -numeric_values
    ).clip(lower=0)

    negative_ratio = _safe_ratio(
        negative_amount,
        numeric_reference,
    )

    return (
        negative_ratio
        .div(maximum_negative_ratio)
        .clip(lower=0, upper=1)
    )


def _low_target_risk(
    values: pd.Series,
    target_value: float,
) -> pd.Series:
    """
    Calculate risk where values below a target
    indicate increasing risk.
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    return (
        1
        - numeric_values.div(target_value)
    ).clip(
        lower=0,
        upper=1,
    )


def _add_component(
    component_values: dict[str, pd.Series],
    component_weights: dict[str, float],
    name: str,
    risk_values: pd.Series,
    weight: float,
) -> None:
    """
    Add one normalized risk component.
    """

    component_values[name] = (
        pd.to_numeric(
            risk_values,
            errors="coerce",
        ).clip(
            lower=0,
            upper=1,
        )
    )

    component_weights[name] = weight


def _calculate_weighted_score(
    index: pd.Index,
    component_values: dict[str, pd.Series],
    component_weights: dict[str, float],
) -> tuple[pd.Series, pd.Series]:
    """
    Calculate a weighted risk score using only
    available component values.

    Returns:
        Tuple containing:
        - normalized score between 0 and 100
        - available weight for each record
    """

    weighted_total = pd.Series(
        0.0,
        index=index,
        dtype="float64",
    )

    available_weight = pd.Series(
        0.0,
        index=index,
        dtype="float64",
    )

    for component_name, component_risk in (
        component_values.items()
    ):
        weight = component_weights[
            component_name
        ]

        valid_mask = component_risk.notna()

        weighted_total.loc[valid_mask] += (
            component_risk.loc[valid_mask]
            * weight
        )

        available_weight.loc[valid_mask] += (
            weight
        )

    normalized_score = (
        weighted_total
        .div(
            available_weight.replace(
                0,
                np.nan,
            )
        )
        .mul(100)
        .fillna(0)
        .clip(
            lower=0,
            upper=100,
        )
    )

    return normalized_score, available_weight


def _calculate_category_score(
    index: pd.Index,
    category_components: list[str],
    component_values: dict[str, pd.Series],
    component_weights: dict[str, float],
) -> pd.Series:
    """
    Calculate a category-level score using only
    components belonging to that category.
    """

    selected_values = {
        component_name: component_values[
            component_name
        ]
        for component_name in category_components
        if component_name in component_values
    }

    selected_weights = {
        component_name: component_weights[
            component_name
        ]
        for component_name in category_components
        if component_name in component_weights
    }

    if not selected_values:
        return pd.Series(
            np.nan,
            index=index,
            dtype="float64",
        )

    category_score, _ = (
        _calculate_weighted_score(
            index=index,
            component_values=selected_values,
            component_weights=selected_weights,
        )
    )

    return category_score.round(2)


def calculate_risk_scores(
    data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculate enterprise risk scores and levels.

    The function evaluates every record independently.
    It retains company, department, year, month, and
    other organizational fields from the input data.

    Existing risk_score and risk_level columns are
    recalculated and overwritten.

    Args:
        data:
            Preprocessed company or enterprise dataset.

    Returns:
        Dataset containing:
        - overall risk score
        - overall risk level
        - category-level risk components
        - available risk weight
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError(
            "Risk engine input must be a pandas DataFrame."
        )

    if data.empty:
        raise ValueError(
            "Risk engine cannot process an empty dataset."
        )

    result = data.copy()

    component_values: dict[
        str,
        pd.Series,
    ] = {}

    component_weights: dict[
        str,
        float,
    ] = {}

    category_components: dict[
        str,
        list[str],
    ] = {
        "financial": [],
        "operational": [],
        "human_resources": [],
        "inventory": [],
        "legal": [],
        "marketing": [],
        "public_relations": [],
        "research_development": [],
    }

    def register_component(
        category: str,
        name: str,
        values: pd.Series,
        weight: float,
    ) -> None:
        """
        Register a risk component and its category.
        """

        _add_component(
            component_values=component_values,
            component_weights=component_weights,
            name=name,
            risk_values=values,
            weight=weight,
        )

        category_components[
            category
        ].append(name)

    revenue = None
    operational_cost = None

    if "monthly_revenue" in result.columns:
        revenue = _numeric_series(
            result,
            "monthly_revenue",
        ).clip(lower=0)

    if "operational_cost" in result.columns:
        operational_cost = _numeric_series(
            result,
            "operational_cost",
        ).clip(lower=0)

    # -------------------------------------------------
    # Financial risk components
    # Total intended weight: 30
    # -------------------------------------------------

    if (
        revenue is not None
        and operational_cost is not None
    ):
        cost_ratio = _safe_ratio(
            operational_cost,
            revenue,
        )

        register_component(
            category="financial",
            name="cost_ratio_risk",
            values=(
                cost_ratio
                .div(1.20)
                .clip(
                    lower=0,
                    upper=1,
                )
            ),
            weight=10,
        )

    if "profit_margin" in result.columns:
        profit_margin = _to_percentage(
            result["profit_margin"]
        )

        profit_margin_risk = (
            20 - profit_margin
        ).div(40).clip(
            lower=0,
            upper=1,
        )

        register_component(
            category="financial",
            name="profit_margin_risk",
            values=profit_margin_risk,
            weight=7,
        )

    if (
        "budget_variance" in result.columns
        and revenue is not None
    ):
        budget_variance = _numeric_series(
            result,
            "budget_variance",
        )

        valid_variance = (
            budget_variance.dropna()
        )

        if (
            not valid_variance.empty
            and valid_variance.abs().max() <= 1.5
        ):
            budget_variance_ratio = (
                budget_variance.abs()
            )

        elif (
            not valid_variance.empty
            and valid_variance.abs().max() <= 100
        ):
            budget_variance_ratio = (
                budget_variance.abs()
                .div(100)
            )

        else:
            budget_variance_ratio = _safe_ratio(
                budget_variance.abs(),
                revenue,
            )

        register_component(
            category="financial",
            name="budget_variance_risk",
            values=(
                budget_variance_ratio
                .div(0.20)
                .clip(
                    lower=0,
                    upper=1,
                )
            ),
            weight=5,
        )

    if (
        "cash_flow" in result.columns
        and revenue is not None
    ):
        register_component(
            category="financial",
            name="cash_flow_risk",
            values=_negative_value_risk(
                values=result["cash_flow"],
                reference_values=revenue,
                maximum_negative_ratio=0.40,
            ),
            weight=5,
        )

    if (
        "net_profit" in result.columns
        and revenue is not None
    ):
        register_component(
            category="financial",
            name="net_profit_risk",
            values=_negative_value_risk(
                values=result["net_profit"],
                reference_values=revenue,
                maximum_negative_ratio=0.40,
            ),
            weight=3,
        )

    # -------------------------------------------------
    # Operational risk components
    # Total intended weight: 25
    # -------------------------------------------------

    if "customer_satisfaction" in result.columns:
        register_component(
            category="operational",
            name="customer_satisfaction_risk",
            values=_lower_percentage_risk(
                result[
                    "customer_satisfaction"
                ]
            ),
            weight=6,
        )

    if "incident_count" in result.columns:
        register_component(
            category="operational",
            name="incident_risk",
            values=_higher_value_risk(
                result["incident_count"],
                maximum_acceptable_value=10,
            ),
            weight=6,
        )

    if "process_efficiency" in result.columns:
        register_component(
            category="operational",
            name="process_efficiency_risk",
            values=_lower_percentage_risk(
                result["process_efficiency"]
            ),
            weight=5,
        )

    if (
        "operational_downtime_hours"
        in result.columns
    ):
        register_component(
            category="operational",
            name="downtime_risk",
            values=_higher_value_risk(
                result[
                    "operational_downtime_hours"
                ],
                maximum_acceptable_value=100,
            ),
            weight=4,
        )

    if "productivity_score" in result.columns:
        register_component(
            category="operational",
            name="productivity_risk",
            values=_lower_percentage_risk(
                result["productivity_score"]
            ),
            weight=4,
        )

    # -------------------------------------------------
    # Human resources risk components
    # Total intended weight: 10
    # -------------------------------------------------

    if "turnover_rate" in result.columns:
        turnover_rate = _to_percentage(
            result["turnover_rate"]
        )

        register_component(
            category="human_resources",
            name="turnover_risk",
            values=(
                turnover_rate
                .div(30)
                .clip(
                    lower=0,
                    upper=1,
                )
            ),
            weight=3,
        )

    if "absenteeism_rate" in result.columns:
        absenteeism_rate = _to_percentage(
            result["absenteeism_rate"]
        )

        register_component(
            category="human_resources",
            name="absenteeism_risk",
            values=(
                absenteeism_rate
                .div(15)
                .clip(
                    lower=0,
                    upper=1,
                )
            ),
            weight=2,
        )

    if "training_hours" in result.columns:
        register_component(
            category="human_resources",
            name="training_risk",
            values=_low_target_risk(
                result["training_hours"],
                target_value=20,
            ),
            weight=2,
        )

    if (
        "employee_satisfaction"
        in result.columns
    ):
        register_component(
            category="human_resources",
            name="employee_satisfaction_risk",
            values=_lower_percentage_risk(
                result[
                    "employee_satisfaction"
                ]
            ),
            weight=3,
        )

    # -------------------------------------------------
    # Inventory and supply-chain risk components
    # Total intended weight: 8
    # -------------------------------------------------

    if "inventory_turnover" in result.columns:
        register_component(
            category="inventory",
            name="inventory_turnover_risk",
            values=_low_target_risk(
                result["inventory_turnover"],
                target_value=8,
            ),
            weight=2,
        )

    if "stockout_count" in result.columns:
        register_component(
            category="inventory",
            name="stockout_risk",
            values=_higher_value_risk(
                result["stockout_count"],
                maximum_acceptable_value=10,
            ),
            weight=2,
        )

    if (
        "obsolete_inventory" in result.columns
        and revenue is not None
    ):
        obsolete_inventory = _numeric_series(
            result,
            "obsolete_inventory",
        ).clip(lower=0)

        obsolete_inventory_ratio = _safe_ratio(
            obsolete_inventory,
            revenue,
        )

        register_component(
            category="inventory",
            name="obsolete_inventory_risk",
            values=(
                obsolete_inventory_ratio
                .div(0.10)
                .clip(
                    lower=0,
                    upper=1,
                )
            ),
            weight=2,
        )

    if "supplier_delay_days" in result.columns:
        register_component(
            category="inventory",
            name="supplier_delay_risk",
            values=_higher_value_risk(
                result["supplier_delay_days"],
                maximum_acceptable_value=30,
            ),
            weight=2,
        )

    # -------------------------------------------------
    # Legal and compliance risk components
    # Total intended weight: 7
    # -------------------------------------------------

    if "legal_cases" in result.columns:
        register_component(
            category="legal",
            name="legal_case_risk",
            values=_higher_value_risk(
                result["legal_cases"],
                maximum_acceptable_value=10,
            ),
            weight=2,
        )

    if (
        "compliance_violations"
        in result.columns
    ):
        register_component(
            category="legal",
            name="compliance_violation_risk",
            values=_higher_value_risk(
                result[
                    "compliance_violations"
                ],
                maximum_acceptable_value=5,
            ),
            weight=3,
        )

    if (
        "contract_review_delay"
        in result.columns
    ):
        register_component(
            category="legal",
            name="contract_review_delay_risk",
            values=_higher_value_risk(
                result[
                    "contract_review_delay"
                ],
                maximum_acceptable_value=30,
            ),
            weight=2,
        )

    # -------------------------------------------------
    # Marketing risk components
    # Total intended weight: 6
    # -------------------------------------------------

    if "marketing_roi" in result.columns:
        marketing_roi = _to_percentage(
            result["marketing_roi"]
        )

        register_component(
            category="marketing",
            name="marketing_roi_risk",
            values=(
                20 - marketing_roi
            ).div(40).clip(
                lower=0,
                upper=1,
            ),
            weight=2,
        )

    if (
        "campaign_success_rate"
        in result.columns
    ):
        register_component(
            category="marketing",
            name="campaign_success_risk",
            values=_lower_percentage_risk(
                result[
                    "campaign_success_rate"
                ]
            ),
            weight=2,
        )

    if (
        "customer_acquisition_cost"
        in result.columns
        and revenue is not None
    ):
        acquisition_cost = _numeric_series(
            result,
            "customer_acquisition_cost",
        ).clip(lower=0)

        acquisition_cost_ratio = _safe_ratio(
            acquisition_cost,
            revenue,
        )

        register_component(
            category="marketing",
            name="acquisition_cost_risk",
            values=(
                acquisition_cost_ratio
                .div(0.10)
                .clip(
                    lower=0,
                    upper=1,
                )
            ),
            weight=2,
        )

    # -------------------------------------------------
    # Public relations risk components
    # Total intended weight: 6
    # -------------------------------------------------

    if "media_mentions" in result.columns:
        register_component(
            category="public_relations",
            name="media_visibility_risk",
            values=_low_target_risk(
                result["media_mentions"],
                target_value=20,
            ),
            weight=1,
        )

    if "negative_news" in result.columns:
        register_component(
            category="public_relations",
            name="negative_news_risk",
            values=_higher_value_risk(
                result["negative_news"],
                maximum_acceptable_value=10,
            ),
            weight=3,
        )

    if "reputation_score" in result.columns:
        register_component(
            category="public_relations",
            name="reputation_risk",
            values=_lower_percentage_risk(
                result["reputation_score"]
            ),
            weight=2,
        )

    # -------------------------------------------------
    # Research and development risk components
    # Total intended weight: 8
    # -------------------------------------------------

    if "active_projects" in result.columns:
        register_component(
            category="research_development",
            name="active_project_risk",
            values=_low_target_risk(
                result["active_projects"],
                target_value=3,
            ),
            weight=1,
        )

    if "project_delay_rate" in result.columns:
        project_delay_rate = _to_percentage(
            result["project_delay_rate"]
        )

        register_component(
            category="research_development",
            name="project_delay_risk",
            values=(
                project_delay_rate
                .div(50)
                .clip(
                    lower=0,
                    upper=1,
                )
            ),
            weight=3,
        )

    if "innovation_score" in result.columns:
        register_component(
            category="research_development",
            name="innovation_risk",
            values=_lower_percentage_risk(
                result["innovation_score"]
            ),
            weight=2,
        )

    if (
        "rd_budget" in result.columns
        and revenue is not None
    ):
        rd_budget = _numeric_series(
            result,
            "rd_budget",
        ).clip(lower=0)

        rd_budget_ratio = _safe_ratio(
            rd_budget,
            revenue,
        )

        register_component(
            category="research_development",
            name="rd_budget_risk",
            values=(
                1
                - rd_budget_ratio.div(0.05)
            ).clip(
                lower=0,
                upper=1,
            ),
            weight=2,
        )

    if not component_values:
        raise ValueError(
            "No supported risk indicators were found "
            "in the dataset."
        )

    risk_score, available_weight = (
        _calculate_weighted_score(
            index=result.index,
            component_values=component_values,
            component_weights=component_weights,
        )
    )

    result["risk_score"] = (
        risk_score.round(2)
    )

    result["risk_level"] = pd.cut(
        result["risk_score"],
        bins=RISK_LEVEL_BINS,
        labels=RISK_LEVEL_LABELS,
        include_lowest=True,
    ).astype(str)

    result["available_risk_weight"] = (
        available_weight.round(2)
    )

    for category_name, components in (
        category_components.items()
    ):
        result[
            f"{category_name}_risk_score"
        ] = _calculate_category_score(
            index=result.index,
            category_components=components,
            component_values=component_values,
            component_weights=component_weights,
        )

    return result