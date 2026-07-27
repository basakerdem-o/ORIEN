"""
ORIEN Microsoft Foundry Client Module

This module provides a client for communicating
with Microsoft Foundry models to generate
AI-powered interpretations and reports.

Author: Başak Erdem
Project: ORIEN
"""

from openai import OpenAI

from integrations.microsoft.config import (
    FOUNDRY_API_KEY,
    FOUNDRY_ENDPOINT,
    FOUNDRY_MODEL,
    validate_foundry_config,
)


class FoundryClient:
    """
    Client for interacting with Microsoft Foundry models.
    """

    def _init_(self) -> None:
        """
        Initialize the Microsoft Foundry client.

        Raises:
            ValueError: If the required environment
                variables are not configured.
        """
        validate_foundry_config()

        endpoint = FOUNDRY_ENDPOINT.rstrip("/")

        self.client = OpenAI(
            api_key=FOUNDRY_API_KEY,
            base_url=f"{endpoint}/openai/v1",
        )

        self.model = FOUNDRY_MODEL

    def generate(
        self,
        prompt: str,
    ) -> str:
        """
        Generate an AI response from the provided prompt.

        Args:
            prompt: Prompt sent to the language model.

        Returns:
            Generated response text.

        Raises:
            ValueError: If the prompt is empty.
            RuntimeError: If the API returns an empty response.
        """
        if not prompt.strip():
            raise ValueError(
                "Prompt cannot be empty."
            )

        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )

        content = response.output_text

        if not content:
            raise RuntimeError(
                "Microsoft Foundry returned an empty response."
            )

        return content