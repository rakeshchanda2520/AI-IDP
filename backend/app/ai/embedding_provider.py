from typing import Protocol


class EmbeddingProvider(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding vector per text."""


class NoopEmbeddingProvider:
    def embed(self, texts: list[str]) -> list[list[float]]:
        return [[] for _ in texts]
