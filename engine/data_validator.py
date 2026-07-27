"""
ORIEN Data Validator Module

This module checks whether an input dataset is suitable
for the ORIEN decision intelligence pipeline.

Main checks:
- Empty dataset
- Required columns
- Missing values
- Duplicate records

Author: Başak Erdem
Project: ORIEN
"""

import pandas as pd


def validate_data(
    data: pd.DataFrame,
    required_columns: list[str],
) -> dict:
    """
    Validate the input dataset before it enters the ORIEN pipeline.

    Args:
        data: Dataset to validate.
        required_columns: Columns that must exist in the dataset.

    Returns:
        Dictionary containing validation results and summary information.
    """
    missing_columns = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    missing_values = data.isnull().sum().to_dict()
    duplicate_count = int(data.duplicated().sum())

    has_missing_values = any(
        value > 0
        for value in missing_values.values()
    )

    is_valid = (
        not data.empty
        and not missing_columns
        and not has_missing_values
        and duplicate_count == 0
    )

    return {
        "is_valid": is_valid,
        "row_count": int(data.shape[0]),
        "column_count": int(data.shape[1]),
        "missing_columns": missing_columns,
        "missing_values": missing_values,
        "duplicate_count": duplicate_count,
    }