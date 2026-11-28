"""Pydantic configuration model, safe parsing, and structured logging."""

from __future__ import annotations

import logging
import os
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


def get_logger(name: str = "fde_00_2.config") -> logging.Logger:
    """Configure and return a structured-style logger without leaking secrets."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


class AgentConfig(BaseModel):
    """Validated runtime configuration for an AI workflow agent."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    agent_name: str = Field(..., min_length=1, max_length=100)
    max_steps: int = Field(default=10, ge=1, le=200)
    timeout_seconds: float = Field(default=30.0, gt=0.0, le=300.0)
    api_key: Optional[str] = Field(default=None, min_length=1)

    @field_validator("agent_name")
    @classmethod
    def validate_agent_name(cls, value: str) -> str:
        """Ensure agent_name is non-empty after whitespace trimming."""
        if not value:
            raise ValueError("agent_name cannot be blank")
        return value

    @field_validator("api_key")
    @classmethod
    def validate_api_key(cls, value: Optional[str]) -> Optional[str]:
        """Reject blank strings while allowing None or non-empty keys."""
        if value is not None and value == "":
            raise ValueError("api_key cannot be an empty string")
        return value


def load_agent_config(
    *,
    agent_name: Optional[str] = None,
    max_steps: Optional[object] = None,
    timeout_seconds: Optional[object] = None,
    api_key: Optional[str] = None,
    environ: Optional[dict[str, str]] = None,
) -> Optional[AgentConfig]:
    """Build an AgentConfig from explicit arguments or environment variables.

    Returns None if Pydantic validation fails, logging the validation error
    without printing sensitive values.
    """
    logger = get_logger()
    env = environ if environ is not None else dict(os.environ)

    raw_name = agent_name if agent_name is not None else env.get("AGENT_NAME", "")
    raw_steps = max_steps if max_steps is not None else env.get("MAX_STEPS", 10)
    raw_timeout = (
        timeout_seconds
        if timeout_seconds is not None
        else env.get("TIMEOUT_SECONDS", 30.0)
    )
    raw_api_key = api_key if api_key is not None else env.get("API_KEY")

    try:
        config = AgentConfig(
            agent_name=raw_name,
            max_steps=raw_steps,
            timeout_seconds=raw_timeout,
            api_key=raw_api_key,
        )
        logger.info(
            "Loaded AgentConfig for agent=%s max_steps=%d timeout_seconds=%.1f has_api_key=%s",
            config.agent_name,
            config.max_steps,
            config.timeout_seconds,
            config.api_key is not None,
        )
        return config
    except ValidationError as exc:
        logger.warning("AgentConfig validation failed: %s", exc.errors())
        return None
