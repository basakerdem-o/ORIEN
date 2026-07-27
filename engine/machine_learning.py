"""
ORIEN Machine Learning Module

This module trains a machine learning model
using validated datasets within the ORIEN
decision intelligence pipeline.

Author: Başak Erdem
Project: ORIEN
"""

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

SATISFACTION_THRESHOLD = 60
INCIDENT_THRESHOLD = 2


def train_model(
    data: pd.DataFrame,
) -> RandomForestClassifier:
    """
    Train a Random Forest classifier using validated data.

    Args:
        data: Validated dataset used for model training.

    Returns:
        Trained Random Forest model.
    """

    model_data = data.copy()

    # Create a rule-based target label for demonstration purposes.
    model_data["risk_target"] = (
        (
            model_data["operational_cost"]
            > model_data["monthly_revenue"]
        )
        | (
            model_data["customer_satisfaction"]
            < SATISFACTION_THRESHOLD
        )
        | (
            model_data["incident_count"]
            >= INCIDENT_THRESHOLD
        )
    ).astype(int)

    feature_columns = [
        "monthly_revenue",
        "operational_cost",
        "customer_satisfaction",
        "incident_count",
    ]

    X = model_data[feature_columns]
    y = model_data["risk_target"]

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
    )

    model.fit(X, y)

    joblib.dump(
        model,
        "models/orien_risk_model.pkl",
    )

    return model