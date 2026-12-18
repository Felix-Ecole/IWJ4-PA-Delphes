from fastapi import HTTPException, status
from tortoise.exceptions import NoValuesFetched

from app.models.dossier import Dossier
from app.models.enums import PhaseStatus, UserRole
from app.models.user import User
from app.schemas.campaign import CampaignSummary
from app.schemas.dossier import AttachmentRead, DecisionRead, DossierDetail, DossierListItem
from app.schemas.user import AuthorSummary
from app.services.campaigns import compute_campaign_metrics


def compute_initials(name: str) -> str:
	"""Calcule les initiales majuscules sur 2 caractères à partir du nom complet."""
	parts = [part for part in name.strip().split() if part]
	if not parts:
		return "U"
	if len(parts) == 1:
		return parts[0][:2].upper()
	return f"{parts[0][0]}{parts[1][0]}".upper()


async def get_dossier_or_404(dossier_id: int) -> Dossier:
	"""Charge un dossier avec ses relations ou lève une 404."""
	dossier = await (
		Dossier.filter(id=dossier_id)
		.select_related("author", "campaign")
		.prefetch_related("attachments", "decisions__reviewer", "campaign__phases")
		.first()
	)
	if dossier is None:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=f"Dossier {dossier_id} not found",
		)
	return dossier


def _resolve_active_phase(dossier: Dossier) -> str | None:
	"""Retourne le type de phase active de la campagne si préchargée."""
	try:
		phases = list(dossier.campaign.phases)
	except NoValuesFetched:
		return None
	for phase in phases:
		if phase.status == PhaseStatus.ACTIVE:
			return phase.type.value
	return None


def assert_dossier_read_access(dossier: Dossier, current_user: User) -> None:
	"""Vérifie le droit de lecture sur un dossier selon les 4 rôles RBAC."""
	if current_user.role in (UserRole.SUPER_ADMIN, UserRole.COMMISSION_MEMBER):
		return
	if dossier.author_id == current_user.id:
		return
	if current_user.role == UserRole.MANAGER and dossier.author.manager_id == current_user.id:
		return
	raise HTTPException(
		status_code=status.HTTP_403_FORBIDDEN,
		detail="Insufficient permissions to access this dossier",
	)


def serialize_dossier_list_item(dossier: Dossier) -> DossierListItem:
	"""Sérialise un dossier pour les vues liste (author unifié, budget entier, ISO 8601)."""
	return DossierListItem(
		id=dossier.id,
		title=dossier.title,
		budget=dossier.budget,
		timeline=dossier.timeline,
		status=dossier.status,
		submitted_at=dossier.submitted_at,
		campaign_id=dossier.campaign_id,
		campaign_name=dossier.campaign.name,
		campaign_status=dossier.campaign.status.value,
		campaign_active_phase=_resolve_active_phase(dossier),
		author=AuthorSummary(
			id=dossier.author.id,
			name=dossier.author.name,
			initials=dossier.author.initials,
			department=dossier.author.department,
		),
	)


async def serialize_dossier_detail(dossier: Dossier) -> DossierDetail:
	"""Sérialise la fiche détaillée d'un dossier avec budget campagne restant."""
	metrics = await compute_campaign_metrics([dossier.campaign_id])
	allocated, _ = metrics.get(dossier.campaign_id, (0, 0))
	remaining_budget = dossier.campaign.total_budget - allocated

	attachments = [
		AttachmentRead(
			id=att.id,
			filename=att.filename,
			content_type=att.content_type,
			size_bytes=att.size_bytes,
			download_url=f"/api/attachments/{att.id}/download",
		)
		for att in dossier.attachments
	]
	decisions = [
		DecisionRead(
			id=dec.id,
			reviewer_id=dec.reviewer_id,
			reviewer_name=dec.reviewer.name,
			decision=dec.decision,
			comment=dec.comment,
			created_at=dec.created_at,
		)
		for dec in sorted(dossier.decisions, key=lambda item: item.created_at)
	]

	return DossierDetail(
		id=dossier.id,
		title=dossier.title,
		description=dossier.description,
		objectives=list(dossier.objectives or []),
		budget=dossier.budget,
		timeline=dossier.timeline,
		status=dossier.status,
		submitted_at=dossier.submitted_at,
		campaign=CampaignSummary(
			id=dossier.campaign.id,
			name=dossier.campaign.name,
			total_budget=dossier.campaign.total_budget,
			remaining_budget=remaining_budget,
		),
		campaign_status=dossier.campaign.status.value,
		campaign_active_phase=_resolve_active_phase(dossier),
		author=AuthorSummary(
			id=dossier.author.id,
			name=dossier.author.name,
			initials=dossier.author.initials,
			department=dossier.author.department,
		),
		attachments=attachments,
		decisions=decisions,
	)
