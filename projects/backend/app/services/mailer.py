"""Service d'envoi d'emails SMTP (Mailpit en dev/démo) en stdlib Python pure."""

import logging
import smtplib
from email.message import EmailMessage

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def send_email(to_email: str, subject: str, body: str) -> bool:
	"""Envoie un email via SMTP si SMTP_HOST est configuré ; no-op sinon."""
	settings = get_settings()
	host = settings.smtp_host.strip()
	if not host:
		return False

	msg = EmailMessage()
	msg["From"] = settings.smtp_from
	msg["To"] = to_email
	msg["Subject"] = subject
	msg.set_content(body)

	try:
		with smtplib.SMTP(host, settings.smtp_port, timeout=5) as client:
			client.send_message(msg)
		return True
	except Exception:
		logger.warning("SMTP send failed for %s (%s)", to_email, subject, exc_info=True)
		return False


def send_password_reset_email(to_email: str, name: str, token: str) -> bool:
	"""Envoie le lien et le jeton de réinitialisation de mot de passe."""
	settings = get_settings()
	base_url = settings.app_public_url.rstrip("/")
	reset_link = f"{base_url}/login?reset_token={token}"
	body = (
		f"Bonjour {name},\n\n"
		"Une demande de réinitialisation de mot de passe a été effectuée "
		"pour votre compte Delphes.\n"
		f"Lien direct : {reset_link}\n"
		f"Jeton (valable 15 minutes) : {token}\n\n"
		"Si vous n'êtes pas à l'origine de cette demande, ignorez simplement ce message.\n"
	)
	return send_email(to_email, "[Delphes] Réinitialisation de votre mot de passe", body)


def send_dossier_status_email(
	to_email: str,
	name: str,
	dossier_title: str,
	status_value: str,
	comment: str | None = None,
) -> bool:
	"""Informe l'auteur d'un dossier de la décision rendue par la commission."""
	comment_block = f"\nCommentaire de la commission :\n{comment}\n" if comment else ""
	body = (
		f"Bonjour {name},\n\n"
		f'Le statut de votre demande "{dossier_title}" vient d\'être mis à jour : {status_value}.\n'
		f"{comment_block}\n"
		"Connectez-vous à votre espace Delphes pour consulter le détail complet.\n"
	)
	return send_email(
		to_email,
		f"[Delphes] Mise à jour de votre dossier : {dossier_title} ({status_value})",
		body,
	)
