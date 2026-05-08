from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from typing import Any


DEFAULT_LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


class JsonFormatter(logging.Formatter):
    """Simple JSON log formatter.

    Keeps logs machine-readable without adding external dependencies.
    """

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "level": record.levelname,
            "time": self.formatTime(record, self.datefmt),
            "name": record.name,
            "message": record.getMessage(),
        }

        # If a caller provided structured fields via `extra={...}`
        # they will appear as attributes on the record.
        reserved = {
            "name",
            "msg",
            "args",
            "levelname",
            "levelno",
            "pathname",
            "filename",
            "module",
            "exc_info",
            "exc_text",
            "stack_info",
            "lineno",
            "funcName",
            "created",
            "msecs",
            "relativeCreated",
            "thread",
            "threadName",
            "processName",
            "process",
            # `logging` internally uses the LogRecord attribute `message`.
            # If callers also pass `extra={"message": ...}`, logging raises.
            "message",
        }

        # Prevent KeyError when callers pass `extra` fields that clash with
        # LogRecord attributes that logging treats as reserved.
        # (Specifically: `extra={"message": ...}` overwrites the built-in message.)
        payload["message"] = record.getMessage()

        for k, v in record.__dict__.items():
            if k in reserved:
                continue
            payload[k] = v

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False)


def _configure_root_logger() -> None:
    root = logging.getLogger()
    if root.handlers:
        return

    level = DEFAULT_LOG_LEVEL
    root.setLevel(level)

    handler = logging.StreamHandler()
    handler.setLevel(level)
    handler.setFormatter(JsonFormatter())
    root.addHandler(handler)


def get_logger(name: str = "hippocratic_ai") -> logging.Logger:
    """Get a production-style logger.

    - Logs as JSON to stdout.
    - Supports structured `extra` fields.
    """

    _configure_root_logger()

    logger = logging.getLogger(name)
    logger.propagate = False
    return logger


@dataclass(frozen=True)
class LogContext:
    """Typed helper for consistent contextual fields."""

    iteration: int | None = None
    agent_name: str | None = None
    model: str | None = None

    def as_extra(self) -> dict[str, Any]:
        extra: dict[str, Any] = {}
        if self.iteration is not None:
            extra["iteration"] = self.iteration
        if self.agent_name is not None:
            extra["agent_name"] = self.agent_name
        if self.model is not None:
            extra["model"] = self.model
        return extra

