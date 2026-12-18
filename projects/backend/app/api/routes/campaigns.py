from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from tortoise.transactions import in_transaction

from app.api.deps import CurrentUser, require_roles
from app.models.campaign import Campaign, CampaignPhase
from app.models.enums import CampaignStatus, PhaseStatus, PhaseType, UserRole
from app.models.user import User
from app.schemas.campaign import (
	CampaignCreate,
	CampaignPhaseRead,
	CampaignPhasesUpdateRequest,
	CampaignRead,
	CampaignUpdate,
)
from app.services.campaigns import (
	PHASE_TEMPLATES,
	ensure_campaign_balance_for_closure,
	get_campaign_or_404,
	resolve_campaign_status_from_phases,
	serialize_campaign,
	serialize_campaigns,
	sort_phases,
)

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])

AdminUser = Annotated[User, Depends(require_roles(UserRole.SUPER_ADMIN))]


@router.get("", response_model=list[CampaignRead])
async def list_campaigns(
	current_user: CurrentUser,
	status_filter: Annotated[CampaignStatus | None, Query(alias="status")] = None,
) -> list[CampaignRead]:
	"""Liste les campagnes avec filtrage optionnel par statut."""
	query = Campaign.all().order_by("-closes_at", "id")
	if status_filter is not None:
		query = query.filter(status=status_filter)
	campaigns = await query
	return await serialize_campaigns(campaigns)


@router.post("", response_model=CampaignRead, status_code=status.HTTP_201_CREATED)
async def create_campaign(payload: CampaignCreate, current_user: AdminUser) -> CampaignRead:
	"""Crée une campagne et initialise automatiquement ses 3 phases ordonnées."""
	async with in_transaction():
		campaign = await Campaign.create(
			name=payload.name,
			closes_at=payload.closes_at,
			status=payload.status,
			total_budget=payload.total_budget,
		)
		for phase_type, phase_name, default_status in PHASE_TEMPLATES:
			await CampaignPhase.create(
				campaign=campaign,
				type=phase_type,
				name=phase_name,
				status=default_status,
			)
	return await serialize_campaign(campaign)


@router.get("/{campaign_id}", response_model=CampaignRead)
async def get_campaign(campaign_id: int, current_user: CurrentUser) -> CampaignRead:
	"""Retourne le détail d'une campagne avec enveloppe budgétaire et phases."""
	campaign = await get_campaign_or_404(campaign_id)
	return await serialize_campaign(campaign)


@router.patch("/{campaign_id}", response_model=CampaignRead)
async def update_campaign(
	campaign_id: int,
	payload: CampaignUpdate,
	current_user: AdminUser,
) -> CampaignRead:
	"""Met à jour une campagne en bloquant le passage à Closed/Done si le budget est négatif."""
	campaign = await get_campaign_or_404(campaign_id)
	target_status = payload.status if payload.status is not None else campaign.status
	target_budget = (
		payload.total_budget if payload.total_budget is not None else campaign.total_budget
	)

	if target_status in (CampaignStatus.CLOSED, CampaignStatus.DONE):
		await ensure_campaign_balance_for_closure(campaign, target_total_budget=target_budget)

	if payload.name is not None:
		campaign.name = payload.name
	if payload.closes_at is not None:
		campaign.closes_at = payload.closes_at
	if payload.total_budget is not None:
		campaign.total_budget = payload.total_budget
	if payload.status is not None:
		campaign.status = payload.status

	await campaign.save()
	return await serialize_campaign(campaign)


@router.get("/{campaign_id}/phases", response_model=list[CampaignPhaseRead])
async def list_campaign_phases(
	campaign_id: int,
	current_user: CurrentUser,
) -> list[CampaignPhaseRead]:
	"""Retourne les 3 phases ordonnées d'une campagne."""
	await get_campaign_or_404(campaign_id)
	phases = sort_phases(await CampaignPhase.filter(campaign_id=campaign_id).all())
	return [CampaignPhaseRead.model_validate(phase) for phase in phases]


@router.put("/{campaign_id}/phases", response_model=list[CampaignPhaseRead])
async def update_campaign_phases(
	campaign_id: int,
	payload: CampaignPhasesUpdateRequest,
	current_user: AdminUser,
) -> list[CampaignPhaseRead]:
	"""Met à jour les dates/statuts des 3 phases en bloquant la clôture si budget < 0."""
	campaign = await get_campaign_or_404(campaign_id)
	existing_phases = await CampaignPhase.filter(campaign_id=campaign_id).all()
	by_type = {phase.type: phase for phase in existing_phases}

	seen_types: set[PhaseType] = set()
	resulting_statuses: dict[PhaseType, PhaseStatus] = {
		phase.type: phase.status for phase in existing_phases
	}
	for item in payload.phases:
		if item.type in seen_types:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail=f"Duplicate phase type in payload: {item.type.value}",
			)
		if item.type not in by_type:
			raise HTTPException(
				status_code=status.HTTP_404_NOT_FOUND,
				detail=f"Phase {item.type.value} not found for campaign {campaign_id}",
			)
		seen_types.add(item.type)
		if item.status is not None:
			resulting_statuses[item.type] = item.status

	active_count = sum(1 for st in resulting_statuses.values() if st == PhaseStatus.ACTIVE)
	if active_count > 1:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Only one campaign phase can be Active at a time",
		)

	if resulting_statuses.get(PhaseType.CLOSURE) in (
		PhaseStatus.ACTIVE,
		PhaseStatus.COMPLETED,
	):
		await ensure_campaign_balance_for_closure(campaign)

	synced_status = resolve_campaign_status_from_phases(resulting_statuses)

	async with in_transaction():
		for item in payload.phases:
			phase = by_type[item.type]
			if item.start_date is not None:
				phase.start_date = item.start_date
			if item.end_date is not None:
				phase.end_date = item.end_date
			if item.status is not None:
				phase.status = item.status
			await phase.save()

		if synced_status is not None and campaign.status != synced_status:
			campaign.status = synced_status
			await campaign.save()

	ordered = sort_phases(list(by_type.values()))
	return [CampaignPhaseRead.model_validate(phase) for phase in ordered]
