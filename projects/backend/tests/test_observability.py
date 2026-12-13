from unittest.mock import patch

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
			send_default_pii=False,
		)
