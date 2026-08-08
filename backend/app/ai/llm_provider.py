from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LLMResponse:
    text: str


class LLMProvider(Protocol):
    def complete(self, *, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Return a generated model response."""


class DeterministicPOCLLMProvider:
    """Safe local fallback used until a real LLM provider is configured."""

    def complete(self, *, system_prompt: str, user_prompt: str) -> LLMResponse:
        del system_prompt
        return LLMResponse(
            text=(
                "I found relevant document context for this POC query. "
                "A production LLM provider can be configured behind this interface "
                "to generate richer natural-language answers.\n\n"
                f"Question: {user_prompt}"
            )
        )
