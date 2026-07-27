"""
ORIEN Data Analysis Module

This module performs descriptive statistical analysis
on validated datasets within the ORIEN decision
intelligence pipeline.

Generated metrics include:
- Entity count
- Revenue statistics
- Operational cost statistics
- Customer satisfaction statistics
- Incident statistics

Author: Başak Erdem
Project: ORIEN
"""

import pandas as pd


def analyze_data(data: pd.DataFrame) -> dict:
    """
    Perform descriptive statistical analysis on a validated dataset.

    Args:
        data: Validated and preprocessed dataset.

    Returns:
        Dictionary containing aggregated statistical metrics.
    """

    analysis = {
        "entity_count": int(len(data)),
        "average_monthly_revenue": round(
            float(data["monthly_revenue"].mean()),
            2,
        ),
        "total_monthly_revenue": round(
            float(data["monthly_revenue"].sum()),
            2,
        ),
        "average_operational_cost": round(
            float(data["operational_cost"].mean()),
            2,
        ),
        "total_operational_cost": round(
            float(data["operational_cost"].sum()),
            2,
        ),
        "average_customer_satisfaction": round(
            float(data["customer_satisfaction"].mean()),
            2,
        ),
        "total_incident_count": int(
            data["incident_count"].sum()
        ),
        "average_incident_count": round(
            float(data["incident_count"].mean()),
            2,
        ),
        "max_monthly_revenue": round(
            float(data["monthly_revenue"].max()),
            2,
        ),
        "min_monthly_revenue": round(
            float(data["monthly_revenue"].min()),
            2,
        ),
        "max_operational_cost": round(
            float(data["operational_cost"].max()),
            2,
        ),
        "min_operational_cost": round(
            float(data["operational_cost"].min()),
            2,
        ),
        "max_customer_satisfaction": round(
            float(data["customer_satisfaction"].max()),
            2,
        ),
        "min_customer_satisfaction": round(
            float(data["customer_satisfaction"].min()),
            2,
        ),
    }

    return analysis