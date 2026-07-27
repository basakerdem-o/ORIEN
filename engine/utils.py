"""
ORIEN Utility Module

This module provides shared utility functions
used throughout the ORIEN decision intelligence
pipeline.

Utilities include:
- Section formatting
- Directory creation
- Required column validation
- Percentage formatting

Author: Başak Erdem
Project: ORIEN
"""

from pathlib import Path
from typing import Iterable


def print_section(
    title: str,
    width: int = 60,
) -> None:
    """
    Print a formatted section title.

    Args:
        title: Title to display.
        width: Length of the separator line.
    """
    print(f"\n{title}")
    print("=" * width)


def ensure_directory(
    directory_path: str,
) -> Path:
    """
    Create a directory if it does not already exist.

    Args:
        directory_path: Path of the directory to create.

    Returns:
        Path object representing the directory.
    """
    path = Path(directory_path)
    path.mkdir(
        parents=True,
        exist_ok=True,
    )
    return path


def check_required_columns(
    available_columns: Iterable[str],
    required_columns: Iterable[str],
) -> list[str]:
    """
    Identify missing required columns.

    Args:
        available_columns: Columns available in the dataset.
        required_columns: Columns expected by the module.

    Returns:
        List of missing column names.
    """
    available = set(available_columns)

    return [
        column
        for column in required_columns
        if column not in available
    ]


def format_percentage(
    value: float,
) -> str:
    """
    Format a decimal value as a percentage.

    Args:
        value: Decimal value to format.

    Returns:
        Percentage string with two decimal places.

    Example:
        0.825 -> 82.50%
    """
    return f"{value * 100:.2f}%"