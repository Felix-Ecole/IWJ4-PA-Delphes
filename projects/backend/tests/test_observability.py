from unittest.mock import patch

import sentry_sdk
from sentry_sdk.consts import DEFAULT_OPTIONS

from app.core.config import Settings
from app.core.observability import init_glitchtip


def test_init_glitchtip_disabled_when_dsn_empty() -> None:
	settings = Settings(glitchtip_dsn="")
	with patch("app.core.observability.sentry_sdk.init") as mock_init:
		assert init_glitchtip(settings) is False
		mock_init.assert_not_called()

	whitespace_settings = Settings(glitchtip_dsn="   ")
	with patch("app.core.observability.sentry_sdk.init") as mock_init:
		assert init_glitchtip(whitespace_settings) is False
		mock_init.assert_not_called()


def test_init_glitchtip_enabled_when_dsn_provided() -> None:
	dsn = "https://abc123@glitchtip.example.com/1"
	settings = Settings(
		app_env="production",
		glitchtip_dsn=dsn,
		glitchtip_traces_sample_rate=0.25,
	)
	with patch("app.core.observability.sentry_sdk.init") as mock_init:
		assert init_glitchtip(settings) is True
		mock_init.assert_called_once_with(
			dsn=dsn,
			environment="production",
			traces_sample_rate=0.25,
		)
		called_kwargs = mock_init.call_args.kwargs
		assert set(called_kwargs).issubset(DEFAULT_OPTIONS)


def test_init_glitchtip_real_sentry_sdk_accepts_options() -> None:
	"""Vérifie sans mock que sentry-sdk accepte réellement les options passées."""
	settings = Settings(
		app_env="test",
		glitchtip_dsn="https://public@example.com/1",
		glitchtip_traces_sample_rate=0.0,
	)
	try:
		assert init_glitchtip(settings) is True
	finally:
		sentry_sdk.init(dsn=None)
