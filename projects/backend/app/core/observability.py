"""Instrumentation optionnelle GlitchTip (compatible SDK Sentry) pour FastAPI."""

import logging

import sentry_sdk

from app.core.config import Settings

logger = logging.getLogger(__name__)


def init_glitchtip(settings: Settings) -> bool:
	"""Active sentry-sdk uniquement lorsque GLITCHTIP_DSN est renseigné."""
	dsn = settings.glitchtip_dsn.strip()
	if not dsn:
		return False

	try:
		sentry_sdk.init(
			dsn=dsn,
			environment=settings.app_env,
			traces_sample_rate=settings.glitchtip_traces_sample_rate,
			send_default_pii=False,
		)
	except Exception:
		logger.warning(
			"GlitchTip initialization skipped due to invalid configuration",
			exc_info=True,
		)
		return False

	return True
