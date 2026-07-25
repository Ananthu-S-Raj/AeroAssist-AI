from __future__ import annotations

import requests
import requests.exceptions

from app.ai.providers.embedding_provider import EmbeddingProvider
from app.core.config import get_settings
from app.core.exceptions import ApplicationError

settings = get_settings()


class OllamaEmbeddingProvider(EmbeddingProvider):
    def generate(self, texts: list[str]) -> list[list[float]]:
        try:
            response = requests.post(
                f"{settings.ollama_base_url}/api/embed",
                json={"model": settings.ollama_embedding_model, "input": texts},
                timeout=(5, 120),
            )
            response.raise_for_status()
            data = response.json()
            return data["embeddings"]
        except requests.exceptions.ConnectionError:
            raise ApplicationError(
                message=f"Cannot connect to Ollama at {settings.ollama_base_url}.",
                error_code="OLLAMA_CONNECTION_ERROR",
            )
        except requests.exceptions.Timeout:
            raise ApplicationError(
                message="Ollama request timed out.",
                error_code="OLLAMA_TIMEOUT",
            )
        except requests.exceptions.HTTPError as exc:
            raise ApplicationError(
                message=f"Ollama returned an error: {exc}",
                error_code="OLLAMA_HTTP_ERROR",
            )
        except (KeyError, ValueError):
            raise ApplicationError(
                message="Unexpected response from Ollama.",
                error_code="OLLAMA_RESPONSE_ERROR",
            )

    def dimension(self) -> int:
        sample = self.generate(["test"])
        return len(sample[0])
