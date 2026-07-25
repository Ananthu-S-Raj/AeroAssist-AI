from __future__ import annotations

import json

import requests
import requests.exceptions

from app.ai.llm.llm_provider import LLMProvider
from app.core.config import get_settings
from app.core.exceptions import AIServiceError

settings = get_settings()


class OllamaLLMProvider(LLMProvider):
    def __init__(self, model: str | None = None) -> None:
        self._model = model or settings.ollama_llm_model

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        temperature: float | None = None,
        timeout: int | None = None,
    ) -> str:
        payload: dict = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "temperature": temperature if temperature is not None else settings.ollama_temperature,
        }
        if system:
            payload["system"] = system

        read_timeout = timeout if timeout is not None else settings.ollama_timeout
        try:
            response = requests.post(
                f"{settings.ollama_base_url}/api/generate",
                json=payload,
                timeout=(5, read_timeout),
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")
        except requests.exceptions.ConnectionError:
            raise AIServiceError(
                message=f"Cannot connect to Ollama at {settings.ollama_base_url}.",
                error_code="OLLAMA_CONNECTION_ERROR",
            )
        except requests.exceptions.Timeout:
            raise AIServiceError(
                message="Ollama LLM request timed out.",
                error_code="OLLAMA_TIMEOUT",
            )
        except requests.exceptions.HTTPError as exc:
            raise AIServiceError(
                message=f"Ollama returned an error: {exc}",
                error_code="OLLAMA_HTTP_ERROR",
            )
        except (KeyError, ValueError, json.JSONDecodeError):
            raise AIServiceError(
                message="Unexpected response from Ollama.",
                error_code="OLLAMA_RESPONSE_ERROR",
            )
