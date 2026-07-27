"""
ORIEN Data Loader Module

This module is responsible for loading structured data into the
ORIEN decision intelligence pipeline.

Current support:
- CSV files

Planned future support:
- Excel files
- SQL databases
- APIs
- Microsoft Fabric
- OneLake

Author: Başak Erdem
Project: ORIEN
"""

from pathlib import Path

import pandas as pd


def load_csv(file_path: str) -> pd.DataFrame:
    """
    Load a CSV dataset into a pandas DataFrame.

    Args:
        file_path: Path to the CSV file.

    Returns:
        Loaded dataset as a pandas DataFrame.

    Raises:
        FileNotFoundError: If the specified file does not exist.
        ValueError: If the specified file is not a CSV file
            or if the loaded dataset is empty.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    if path.suffix.lower() != ".csv":
        raise ValueError(
            "The provided file must be a CSV file."
        )

    data = pd.read_csv(path)

    if data.empty:
        raise ValueError(
            "The loaded dataset is empty."
        )

    print(
        f"Dataset loaded successfully: "
        f"{data.shape[0]} rows, "
        f"{data.shape[1]} columns."
    )

    return data