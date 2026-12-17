from collections import defaultdict

from fastapi import HTTPException, status
from tortoise.functions import Count, Sum

from app.models.campaign import Campaign, CampaignPhase
from app.models.dossier import Dossier
from app.models.enums import CampaignStatus, DossierStatus, PhaseStatus, PhaseType
from app.schemas.campaign import CampaignPhaseRead, CampaignRead

PHASE_TEMPLATES: tuple[tuple[PhaseType, str, PhaseStatus], ...] = (
	(PhaseType.OPENING, "Opening phase", PhaseStatus.ACTIVE),
	(PhaseType.REVIEW, "Review phase", PhaseStatus.UPCOMING),
	(PhaseType.CLOSURE, "Closure phase", PhaseStatus.UPCOMING),
)

PHASE_ORDER: dict[PhaseType, int] = {
	PhaseType.OPENING: 0,
	PhaseType.REVIEW: 1,
	PhaseType.CLOSURE: 2,
}


async def get_campaign_or_404(campaign_id: int) -> Campaign:
	"""Charge une campagne par identifiant ou lève une 404."""
	campaign = await Campaign.get_or_none(id=campaign_id)
	if campaign is None:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=f"Campaign {campaign_id} not found",
		)
	return campaign


async def compute_campaign_metrics(campaign_ids: list[int]) -> dict[int, tuple[int, int]]:
	"""Calcule (allocated_budget, submissions_count) par campagne via agrégation SQL."""
	if not campaign_ids:
		return {}

	rows = (
		await Dossier.filter(campaign_id__in=campaign_ids)
		.group_by("campaign_id", "status")
		.annotate(total=Sum("budget"), cnt=Count("id"))
		.values("campaign_id", "status", "total", "cnt")
	)

	allocated: dict[int, int] = defaultdict(int)
	counts: dict[int, int] = defaultdict(int)
	for row in rows:
		cid = int(row["campaign_id"])
		counts[cid] += int(row["cnt"] or 0)
		if row["status"] == DossierStatus.APPROVED:
			allocated[cid] += int(row["total"] or 0)

	return {cid: (allocated[cid], counts[cid]) for cid in campaign_ids}


def sort_phases(phases: list[CampaignPhase]) -> list[CampaignPhase]:
	"""Trie les phases dans l'ordre métier (opening -> review -> closure)."""
	return sorted(phases, key=lambda phase: PHASE_ORDER.get(phase.type, 99))


def resolve_campaign_status_from_phases(
	statuses: dict[PhaseType, PhaseStatus],
) -> CampaignStatus | None:
	"""Déduit le statut global de campagne cohérent avec la phase active."""
	if statuses.get(PhaseType.OPENING) == PhaseStatus.ACTIVE:
		return CampaignStatus.OPEN
	if statuses.get(PhaseType.REVIEW) == PhaseStatus.ACTIVE:
		return CampaignStatus.CLOSED
	if statuses.get(PhaseType.CLOSURE) in (PhaseStatus.ACTIVE, PhaseStatus.COMPLETED):
		return CampaignStatus.DONE
	return None


async def serialize_campaigns(campaigns: list[Campaign]) -> list[CampaignRead]:
	"""Sérialise une liste de campagnes avec leurs phases et métriques budgétaires."""
	if not campaigns:
		return []

	campaign_ids = [campaign.id for campaign in campaigns]
	metrics = await compute_campaign_metrics(campaign_ids)
	all_phases = await CampaignPhase.filter(campaign_id__in=campaign_ids).all()

	phases_by_campaign: dict[int, list[CampaignPhase]] = defaultdict(list)
	for phase in all_phases:
		phases_by_campaign[phase.campaign_id].append(phase)

	result: list[CampaignRead] = []
	for campaign in campaigns:
		allocated, submissions_count = metrics.get(campaign.id, (0, 0))
		ordered_phases = sort_phases(phases_by_campaign.get(campaign.id, []))
		result.append(
			CampaignRead(
				id=campaign.id,
				name=campaign.name,
				closes_at=campaign.closes_at,
				status=campaign.status,
				total_budget=campaign.total_budget,
				allocated_budget=allocated,
				remaining_budget=campaign.total_budget - allocated,
				submissions_count=submissions_count,
				phases=[CampaignPhaseRead.model_validate(phase) for phase in ordered_phases],
			)
		)
	return result


async def serialize_campaign(campaign: Campaign) -> CampaignRead:
	"""Sérialise une campagne unique avec métriques et phases."""
	return (await serialize_campaigns([campaign]))[0]


async def get_active_phase(campaign_id: int) -> CampaignPhase | None:
	"""Retourne la phase actuellement active d'une campagne."""
	return await CampaignPhase.get_or_none(campaign_id=campaign_id, status=PhaseStatus.ACTIVE)


async def ensure_campaign_balance_for_closure(
	campaign: Campaign,
	target_total_budget: int | None = None,
) -> int:
	"""Bloque la clôture si le budget restant (total - approuvés) est négatif."""
	metrics = await compute_campaign_metrics([campaign.id])
	allocated, _ = metrics.get(campaign.id, (0, 0))
	total_budget = campaign.total_budget if target_total_budget is None else target_total_budget
	remaining = total_budget - allocated
	if remaining < 0:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail=(
				f"Cannot close campaign with negative remaining budget ({remaining} EUR). "
				"Adjust approved dossiers or total budget first."
			),
		)
	return remaining


async def assert_campaign_accepts_submissions(campaign: Campaign) -> None:
	"""Vérifie que la campagne est Open et dans sa phase opening."""
	if campaign.status != CampaignStatus.OPEN:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Campaign is not open for submissions",
		)
	active_phase = await get_active_phase(campaign.id)
	if active_phase is None or active_phase.type != PhaseType.OPENING:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Submissions and edits are only allowed during the opening phase",
		)


async def assert_campaign_allows_review(campaign: Campaign) -> None:
	"""Vérifie que la campagne est en phase review (décisions et commentaires ouverts)."""
	if campaign.status == CampaignStatus.DONE:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Campaign is archived and read-only",
		)
	active_phase = await get_active_phase(campaign.id)
	if active_phase is None or active_phase.type != PhaseType.REVIEW:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Decisions and comments are only allowed during the review phase",
		)


async def assert_campaign_not_in_closure(campaign: Campaign) -> None:
	"""Bloque toute écriture lorsque la campagne est en phase closure ou Done."""
	active_phase = await get_active_phase(campaign.id)
	if campaign.status == CampaignStatus.DONE or (
		active_phase is not None and active_phase.type == PhaseType.CLOSURE
	):
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Campaign is in closure phase (read-only)",
		)
