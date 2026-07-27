"""
ORIEN Data Preprocessing Module

This module performs basic data preprocessing
to prepare validated datasets for the ORIEN
decision intelligence pipeline.

Current preprocessing steps:
- Handle missing numeric values
- Handle missing categorical values

Author: Başak Erdem
Project: ORIEN
"""

import pandas as pd


def preprocess_data(
    data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Preprocess a validated dataset.

    Args:
        data: Validated dataset to preprocess.

    Returns:
        Preprocessed dataset with missing values handled.
    """

    processed_data = data.copy()

    # Identify numeric columns.
    numeric_columns = processed_data.select_dtypes(
        include="number"
    ).columns

    # Identify categorical columns.
    categorical_columns = processed_data.select_dtypes(
        exclude="number"
    ).columns

    # Fill missing numeric values with the median.
    for column in numeric_columns:
        if processed_data[column].isnull().any():
            median_value = processed_data[column].median()
            processed_data[column] = (
                processed_data[column].fillna(
                    median_value
                )
            )

    # Fill missing categorical values with the mode.
    for column in categorical_columns:
        if processed_data[column].isnull().any():
            mode_values = processed_data[column].mode()

            if not mode_values.empty:
                processed_data[column] = (
                    processed_data[column].fillna(
                        mode_values.iloc[0]
                    )
                )

    return processed_data