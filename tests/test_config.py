"""Unit tests for AgentConfig and load_agent_config."""

import pytest
from pydantic import ValidationError

from fde_00_2.config import AgentConfig, load_agent_config


def test_agent_config_defaults_and_optional_api_key() -> None:
    cfg = AgentConfig(agent_name="triage-agent")
    assert cfg.agent_name == "triage-agent"
    assert cfg.max_steps == 10
    assert cfg.timeout_seconds == 30.0
    assert cfg.api_key is None


def test_agent_config_accepts_placeholder_api_key() -> None:
    cfg = AgentConfig(agent_name="triage-agent", api_key="test-key-123")
    assert cfg.api_key == "test-key-123"


def test_agent_config_trims_whitespace() -> None:
    cfg = AgentConfig(agent_name="  northwind-bot  ", api_key="  test-key-123  ")
    assert cfg.agent_name == "northwind-bot"
    assert cfg.api_key == "test-key-123"


def test_agent_config_rejects_blank_agent_name() -> None:
    with pytest.raises(ValidationError):
        AgentConfig(agent_name="   ")


def test_agent_config_rejects_empty_api_key_string() -> None:
    with pytest.raises(ValidationError):
        AgentConfig(agent_name="triage-agent", api_key="   ")


def test_agent_config_rejects_invalid_max_steps_low() -> None:
    with pytest.raises(ValidationError):
        AgentConfig(agent_name="triage-agent", max_steps=0)


def test_agent_config_rejects_invalid_timeout() -> None:
    with pytest.raises(ValidationError):
        AgentConfig(agent_name="triage-agent", timeout_seconds=-5.0)


def test_agent_config_forbids_extra_fields() -> None:
    with pytest.raises(ValidationError):
        AgentConfig(agent_name="triage-agent", unexpected_field="value")


def test_load_agent_config_from_env() -> None:
    env = {
        "AGENT_NAME": "shipment-checker",
        "MAX_STEPS": "25",
        "TIMEOUT_SECONDS": "15.5",
        "API_KEY": "test-key-123",
    }
    cfg = load_agent_config(environ=env)
    assert cfg is not None
    assert cfg.agent_name == "shipment-checker"
    assert cfg.max_steps == 25
    assert cfg.timeout_seconds == 15.5
    assert cfg.api_key == "test-key-123"


def test_load_agent_config_returns_none_on_invalid_input() -> None:
    cfg = load_agent_config(agent_name="triage-agent", max_steps="not-an-int", environ={})
    assert cfg is None
