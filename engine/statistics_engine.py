"""
ORIEN Statistics Engine Module

This module performs descriptive statistical
analysis on validated datasets within the
ORIEN decision intelligence pipeline.

Generated statistics include:
- Mean
- Median
- Standard deviation
- Variance
- Minimum values
- Maximum values
- Correlation matrix

Author: Başak Erdem
Project: ORIEN
"""

import pandas as pd


def calculate_statistics(
    data: pd.DataFrame,
) -> dict:
    """
    Calculate descriptive statistics and correlations.

    Args:
        data: Preprocessed dataset.

    Returns:
        Dictionary containing aggregated statistical results.
    """

    numeric_data = data.select_dtypes(
        include="number"
    )

    statistics = {
        "means": (
            numeric_data.mean()
            .round(2)
            .to_dict()
        ),
        "medians": (
            numeric_data.median()
            .round(2)
            .to_dict()
        ),
        "standard_deviations": (
            numeric_data.std()
            .round(2)
            .to_dict()
        ),
        "variances": (
            numeric_data.var()
            .round(2)
            .to_dict()
        ),
        "minimum_values": (
            numeric_data.min()
            .to_dict()
        ),
        "maximum_values": (
            numeric_data.max()
            .to_dict()
        ),
        "correlation_matrix": (
            numeric_data.corr()
            .round(3)
            .to_dict()
        ),
    }

    return statistics