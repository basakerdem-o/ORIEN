"""
ORIEN Microsoft Foundry Configuration Module

This module loads and validates the environment
variables required for the Microsoft Foundry
integration.

Required environment variables:
- FOUNDRY_ENDPOINT
- FOUNDRY_API_KEY
- FOUNDRY_MODEL

Author: Başak Erdem
Project: ORIEN
"""

import os

from dotenv import load_dotenv

load_dotenv()


FOUNDRY_ENDPOINT = os.getenv("FOUNDRY_ENDPOINT")
FOUNDRY_API_KEY = os.getenv("FOUNDRY_API_KEY")
FOUNDRY_MODEL = os.getenv("FOUNDRY_MODEL")


def validate_foundry_config() -> None:
    """
    Validate that all required Microsoft Foundry
    environment variables are configured.

    Raises:
        ValueError: If one or more required environment
            variables are missing.
    """
    missing_variables = []

    if not FOUNDRY_ENDPOINT:
        missing_variables.append("FOUNDRY_ENDPOINT")

    if not FOUNDRY_API_KEY:
        missing_variables.append("FOUNDRY_API_KEY")

    if not FOUNDRY_MODEL:
        missing_variables.append("FOUNDRY_MODEL")

    if missing_variables:
        missing_text = ", ".join(missing_variables)

        raise ValueError(
            "Missing Microsoft Foundry "
            f"environment variables: {missing_text}"
        )