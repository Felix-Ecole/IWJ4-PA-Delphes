from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from tortoise.functions import Count, Sum

from app.api.deps import require_roles
from app.core.security import hash_password
from app.models.campaign import Campaign
from app.models.dossier import Dossier
from app.models.enums import DossierStatus, UserRole
from app.models.user import User
from app.schemas.admin import AdminStatsResponse
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services.campaigns import serialize_campaigns
from app.services.dossiers import compute_initials, serialize_dossier_list_item

router = APIRouter(tags=["Admin"])

AdminUser = Annotated[User, Depends(require_roles(UserRole.SUPER_ADMIN))]


@router.get("/admin/stats", response_model=AdminStatsResponse)
async def get_admin_stats(current_user: AdminUser) -> AdminStatsResponse:
	"""Retourne les indicateurs agrégés SQL et les dossiers en attente pour le dashboard admin."""
	grouped = (
		await Dossier.all()
		.group_by("status")
		.annotate(total_budget=Sum("budget"), cnt=Count("id"))
		.values("status", "total_budget", "cnt")
	)

	counts: dict[DossierStatus, int] = {
		DossierStatus.APPROVED: 0,
		DossierStatus.REJECTED: 0,
		DossierStatus.PENDING: 0,
	}
	total_budget = 0
	for row in grouped:
		st = row["status"]
		counts[st] = int(row["cnt"] or 0)
		total_budget += int(row["total_budget"] or 0)

	total_submissions = sum(counts.values())
	approved_count = counts[DossierStatus.APPROVED]
	acceptance_rate = (
		round((approved_count / total_submissions) * 100, 1) if total_submissions > 0 else 0.0
	)

	campaigns = await Campaign.all().order_by("-closes_at", "id")
	pending = (
		await Dossier.filter(status=DossierStatus.PENDING)
		.select_related("author", "campaign")
		.prefetch_related("campaign__phases")
		.order_by("-submitted_at", "-id")
	)

	return AdminStatsResponse(
		total_submissions=total_submissions,
		approved_count=approved_count,
		rejected_count=counts[DossierStatus.REJECTED],
		pending_count=counts[DossierStatus.PENDING],
		acceptance_rate=acceptance_rate,
		total_budget=total_budget,
		campaigns=await serialize_campaigns(campaigns),
		pending_dossiers=[serialize_dossier_list_item(dossier) for dossier in pending],
	)


@router.get("/users", response_model=list[UserRead])
async def list_users(
	current_user: AdminUser,
	role: Annotated[UserRole | None, Query()] = None,
	department: Annotated[str | None, Query()] = None,
) -> list[UserRead]:
	"""Liste les comptes utilisateurs avec filtres optionnels."""
	query = User.all().order_by("id")
	if role is not None:
		query = query.filter(role=role)
	if department is not None:
		query = query.filter(department=department)
	users = await query
	return [UserRead.model_validate(u) for u in users]


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, current_user: AdminUser) -> UserRead:
	"""Crée un compte utilisateur avec initiales auto-calculées et validation manager_id."""
	existing = await User.get_or_none(email=payload.email)
	if existing is not None:
		raise HTTPException(
			status_code=status.HTTP_409_CONFLICT,
			detail=f"User with email {payload.email} already exists",
		)

	if payload.manager_id is not None:
		manager = await User.get_or_none(id=payload.manager_id)
		if manager is None:
			raise HTTPException(
				status_code=status.HTTP_404_NOT_FOUND,
				detail=f"Manager {payload.manager_id} not found",
			)

	user = await User.create(
		email=payload.email,
		name=payload.name,
		initials=compute_initials(payload.name),
		password_hash=hash_password(payload.password),
		role=payload.role,
		department=payload.department,
		manager_id=payload.manager_id,
	)
	return UserRead.model_validate(user)


@router.patch("/users/{user_id}", response_model=UserRead)
async def update_user(
	user_id: int,
	payload: UserUpdate,
	current_user: AdminUser,
) -> UserRead:
	"""Met à jour le rôle, le département, le manager ou l'état actif d'un utilisateur."""
	user = await User.get_or_none(id=user_id)
	if user is None:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=f"User {user_id} not found",
		)

	if payload.manager_id is not None:
		if payload.manager_id == user_id:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail="A user cannot be their own manager",
			)
		manager = await User.get_or_none(id=payload.manager_id)
		if manager is None:
			raise HTTPException(
				status_code=status.HTTP_404_NOT_FOUND,
				detail=f"Manager {payload.manager_id} not found",
			)

	if payload.is_active is False and user_id == current_user.id:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="A Super Admin cannot deactivate their own account",
		)

	if payload.name is not None:
		user.name = payload.name
		user.initials = compute_initials(payload.name)
	if payload.role is not None:
		user.role = payload.role
	if payload.department is not None:
		user.department = payload.department
	if "manager_id" in payload.model_fields_set:
		user.manager_id = payload.manager_id
	if payload.is_active is not None:
		user.is_active = payload.is_active

	await user.save()
	return UserRead.model_validate(user)
