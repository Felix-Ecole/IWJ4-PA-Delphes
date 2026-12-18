from datetime import UTC, date, datetime

from app.models.enums import DossierStatus, UserRole
from app.schemas.campaign import CampaignCreate
from app.schemas.dossier import DossierCreate, DossierListItem
from app.schemas.user import AuthorSummary, UserRead


def test_dossier_create_normalizes_objectives_and_uses_campaign_id() -> None:
	"""Vérifie la normalisation de objectives (str -> list[str]), campaign_id et budget int."""
	payload = DossierCreate(
		campaign_id=1,
		title="Cloud Migration",
		description="Migrate core services",
		objectives="Reduce cost by 20%\n\nImprove SLA",  # pyright: ignore[reportArgumentType]
		budget=45000,
		timeline="Q2 2025",
	)
	assert payload.campaign_id == 1
	assert payload.budget == 45000
	assert payload.objectives == ["Reduce cost by 20%", "Improve SLA"]


def test_dossier_list_item_uses_unified_author_and_iso_date() -> None:
	"""Vérifie la structure normalisée DossierListItem (author unifié, date ISO, budget int)."""
	item = DossierListItem(
		id=1,
		title="Cloud Migration",
		budget=45000,
		status=DossierStatus.PENDING,
		submitted_at=datetime(2025, 1, 8, 12, 0, tzinfo=UTC),
		campaign_id=1,
		campaign_name="Digital Transformation 2025",
		author=AuthorSummary(id=2, name="Sophie Martin", initials="SM", department="Tech"),
	)
	dumped = item.model_dump(mode="json")
	assert "author" in dumped
	assert "employee" not in dumped
	assert dumped["budget"] == 45000
	assert dumped["submitted_at"].startswith("2025-01-08T12:00:00")


def test_manager_role_and_campaign_iso_date() -> None:
	"""Vérifie la prise en charge du rôle Manager et du format ISO 8601 des campagnes."""
	user = UserRead(
		id=10,
		email="marc.manager@company.com",
		name="Marc Manager",
		initials="MM",
		role=UserRole.MANAGER,
		department="Tech",
		manager_id=None,
		totp_enabled=False,
		is_active=True,
		created_at=datetime(2025, 1, 1, 8, 0, tzinfo=UTC),
	)
	campaign = CampaignCreate(
		name="Innovation Q1", closes_at=date(2025, 3, 31), total_budget=500000
	)
	assert user.role == UserRole.MANAGER
	assert campaign.closes_at.isoformat() == "2025-03-31"
