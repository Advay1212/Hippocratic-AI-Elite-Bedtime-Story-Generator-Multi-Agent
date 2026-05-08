from __future__ import annotations
import json
import time
import os
import logging
from typing import Any, Type, TypeVar
from openai import OpenAI, RateLimitError, AuthenticationError
from pydantic import BaseModel

from utils.logger import get_logger


T = TypeVar("T", bound=BaseModel)

_client: OpenAI | None = None

logger = get_logger("hippocratic_ai.utils.openai_client")


def get_client() -> OpenAI:

    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        _client = OpenAI(api_key=api_key)
    return _client


def chat(
    system_prompt: str,
    user_message: str,
    model: str = "gpt-3.5-turbo",
    temperature: float = 0.8,
    max_tokens: int = 2000,
    retries: int = 3,
) -> str:
    """Send a chat completion request with retry logic."""
    client = get_client()
    for attempt in range(retries):
        try:
            logger.info(
                "openai_chat_attempt",
                extra={"attempt": attempt, "model": model},
            )
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""
        except (RateLimitError, AuthenticationError) as e:
            logger.error(
                "openai_chat_non_retryable_error",
                extra={
                    "attempt": attempt,
                    "model": model,
                    "error_type": type(e).__name__,
                },
            )
            # Non-retryable: bad key or no credits — fail immediately
            raise
        except Exception as e:
            logger.warning(
                "openai_chat_retryable_error",
                extra={
                    "attempt": attempt,
                    "model": model,
                    "error_type": type(e).__name__,
                },
            )
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)
    return ""


def chat_json(
    system_prompt: str,
    user_message: str,
    schema: Type[T],
    model: str = "gpt-3.5-turbo",
    temperature: float = 0.3,
    max_tokens: int = 1500,
    retries: int = 3,
) -> T:
    """Send a chat request expecting JSON output, parse into a Pydantic model."""
    client = get_client()
    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
            raw = response.choices[0].message.content or "{}"
            data: dict[str, Any] = json.loads(raw)
            return schema.model_validate(data)
        except (RateLimitError, AuthenticationError):
            # Non-retryable — bubble up immediately
            raise
        except Exception as e:
            if attempt == retries - 1:
                raise RuntimeError(
                    f"Failed to get valid JSON response after {retries} attempts: {e}"
                ) from e
            time.sleep(2 ** attempt)
    raise RuntimeError("Unreachable")
