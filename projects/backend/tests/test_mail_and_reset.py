from collections.abc import Callable
from datetime import date, timedelta
from unittest.mock import MagicMock, patch

from httpx import AsyncClient

from app.core.config import get_settings
from app.core.security import create_access_token
from app.models.campaign import Campaign, CampaignPhase
from app.models.dossier import Dossier
from app.models.enums import CampaignStatus, DossierStatus, PhaseStatus, PhaseType
from app.models.user import User
from app.services.mailer import send_email


def test_send_email_noop_when_smtp_host_empty() -> None:
	with patch("app.services.mailer.smtplib.SMTP") as mock_smtp:
		assert send_email("user@delphes.fr", "Test", "Body") is False
		mock_smtp.assert_not_called()


async def test_forgot_and_reset_password_flow(
	client: AsyncClient,
	role_users: dict[str, User],
	monkeypatch: object,
) -> None:
	monkeypatch.setenv("SMTP_HOST", "mailpit")  # type: ignore[attr-defined]
	get_settings.cache_clear()

	sent_messages: list[object] = []
	smtp_instance = MagicMock()
	smtp_instance.send_message.side_effect = lambda msg: sent_messages.append(msg)
	smtp_cm = MagicMock()
	smtp_cm.__enter__.return_value = smtp_instance

	target_email = role_users["employee_team"].email
	try:
		with patch("app.services.mailer.smtplib.SMTP", return_value=smtp_cm):
			forgot_res = await client.post(
				"/api/auth/forgot-password",
				json={"email": target_email},
			)
			assert forgot_res.status_code == 200
			assert len(sent_messages) == 1
			email_body = sent_messages[0].get_content()  # type: ignore[attr-defined]

			# Extraire le token depuis la ligne "Jeton (valable 15 minutes) : <token>"
			token_line = next(
				line for line in email_body.splitlines() if "Jeton (valable 15 minutes) :" in line
			)
			reset_token = token_line.split(":", 1)[1].strip()

			# Un access token normal ne doit pas fonctionner sur /reset-password
			normal_token = create_access_token(
				subject=str(role_users["employee_team"].id), scope="access"
			)
			bad_scope = await client.post(
				"/api/auth/reset-password",
				json={"token": normal_token, "new_password": "new-password-123"},
			)
			assert bad_scope.status_code == 400

			reset_res = await client.post(
				"/api/auth/reset-password",
				json={"token": reset_token, "new_password": "new-password-123"},
			)
			assert reset_res.status_code == 200

			# Connexion avec le nouveau mot de passe
			login_res = await client.post(
				"/api/auth/login",
				json={"email": target_email, "password": "new-password-123"},
			)
			assert login_res.status_code == 200
			assert login_res.json()["access_token"]
	finally:
		get_settings.cache_clear()


async def test_commission_decision_sends_status_notification_email(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
	monkeypatch: object,
) -> None:
	campaign = await Campaign.create(
		name="Mail Notification Campaign",
		closes_at=date.today() + timedelta(days=15),
		status=CampaignStatus.CLOSED,
		total_budget=100000,
	)
	await CampaignPhase.create(
		campaign=campaign,
		type=PhaseType.REVIEW,
		name="Review phase",
		status=PhaseStatus.ACTIVE,
	)
	dossier = await Dossier.create(
		campaign=campaign,
		author=role_users["employee_team"],
		title="Mailpit Integration POC",
		description="Test email notifications.",
		objectives=["Notify author"],
		budget=12000,
		status=DossierStatus.PENDING,
	)

	monkeypatch.setenv("SMTP_HOST", "mailpit")  # type: ignore[attr-defined]
	get_settings.cache_clear()
	sent_messages: list[object] = []
	smtp_instance = MagicMock()
	smtp_instance.send_message.side_effect = lambda msg: sent_messages.append(msg)
	smtp_cm = MagicMock()
	smtp_cm.__enter__.return_value = smtp_instance

	try:
		as_user(role_users["commission"])
		with patch("app.services.mailer.smtplib.SMTP", return_value=smtp_cm):
			res = await client.post(
				f"/api/dossiers/{dossier.id}/decision",
				json={"decision": "Approved", "comment": "Budget validé par la commission."},
			)
			assert res.status_code == 200
			assert len(sent_messages) == 1
			msg = sent_messages[0]
			assert msg["To"] == role_users["employee_team"].email  # type: ignore[index]
			assert "Approved" in msg["Subject"]  # type: ignore[index]
			assert "Budget validé par la commission." in msg.get_content()  # type: ignore[attr-defined]
	finally:
		get_settings.cache_clear()
