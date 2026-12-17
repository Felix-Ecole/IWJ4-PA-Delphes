import asyncio
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from tortoise.expressions import Q
from tortoise.transactions import in_transaction

from app.api.deps import CurrentUser, require_roles
from app.core.config import Settings, get_settings
from app.models.attachment import Attachment
from app.models.decision import CommissionDecision
from app.models.dossier import Dossier
from app.models.enums import DossierStatus, UserRole
from app.models.user import User
from app.schemas.dossier import (
	AttachmentRead,
	CommentCreate,
	DecisionCreate,
	DecisionRead,
	DossierCreate,
	DossierDetail,
	DossierListItem,
	DossierUpdate,
)
from app.services.campaigns import (
	assert_campaign_accepts_submissions,
	assert_campaign_allows_review,
	assert_campaign_not_in_closure,
	get_campaign_or_404,
)
from app.services.dossiers import (
	assert_dossier_read_access,
	get_dossier_or_404,
	serialize_dossier_detail,
	serialize_dossier_list_item,
)
from app.services.mailer import send_dossier_status_email

router = APIRouter(tags=["Dossiers"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".xlsx"}

SubmitterUser = Annotated[User, Depends(require_roles(UserRole.EMPLOYEE, UserRole.MANAGER))]
CommissionUser = Annotated[User, Depends(require_roles(UserRole.COMMISSION_MEMBER))]
AppSettings = Annotated[Settings, Depends(get_settings)]


@router.get("/dossiers", response_model=list[DossierListItem])
async def list_dossiers(
	current_user: CurrentUser,
	status_filter: Annotated[DossierStatus | None, Query(alias="status")] = None,
	campaign_id: Annotated[int | None, Query()] = None,
	search: Annotated[str | None, Query()] = None,
	mine: Annotated[bool, Query()] = False,
) -> list[DossierListItem]:
	"""Liste les dossiers selon le périmètre RBAC (Employee, Manager, Commission, Admin)."""
	query = (
		Dossier.all()
		.select_related("author", "campaign")
		.prefetch_related("campaign__phases")
		.order_by("-submitted_at", "-id")
	)

	if current_user.role == UserRole.EMPLOYEE or mine:
		query = query.filter(author_id=current_user.id)
	elif current_user.role == UserRole.MANAGER:
		query = query.filter(Q(author_id=current_user.id) | Q(author__manager_id=current_user.id))

	if status_filter is not None:
		query = query.filter(status=status_filter)
	if campaign_id is not None:
		query = query.filter(campaign_id=campaign_id)
	if search:
		query = query.filter(Q(title__icontains=search) | Q(author__name__icontains=search))

	dossiers = await query
	return [serialize_dossier_list_item(dossier) for dossier in dossiers]


@router.post("/dossiers", response_model=DossierDetail, status_code=status.HTTP_201_CREATED)
async def create_dossier(
	payload: DossierCreate,
	current_user: SubmitterUser,
) -> DossierDetail:
	"""Crée une nouvelle demande de projet si la campagne est Open et en phase opening."""
	campaign = await get_campaign_or_404(payload.campaign_id)
	await assert_campaign_accepts_submissions(campaign)

	dossier = await Dossier.create(
		campaign=campaign,
		author=current_user,
		title=payload.title,
		description=payload.description,
		objectives=payload.objectives,
		budget=payload.budget,
		timeline=payload.timeline,
		status=DossierStatus.PENDING,
	)
	loaded = await get_dossier_or_404(dossier.id)
	return await serialize_dossier_detail(loaded)


@router.get("/dossiers/{dossier_id}", response_model=DossierDetail)
async def get_dossier(dossier_id: int, current_user: CurrentUser) -> DossierDetail:
	"""Retourne la fiche détaillée d'un dossier après vérification des droits de lecture."""
	dossier = await get_dossier_or_404(dossier_id)
	assert_dossier_read_access(dossier, current_user)
	return await serialize_dossier_detail(dossier)


@router.patch("/dossiers/{dossier_id}", response_model=DossierDetail)
async def update_dossier(
	dossier_id: int,
	payload: DossierUpdate,
	current_user: SubmitterUser,
) -> DossierDetail:
	"""Modifie un dossier Pending de l'auteur pendant la phase opening."""
	dossier = await get_dossier_or_404(dossier_id)
	if dossier.author_id != current_user.id:
		raise HTTPException(
			status_code=status.HTTP_403_FORBIDDEN,
			detail="Only the author can edit this dossier",
		)
	if dossier.status != DossierStatus.PENDING:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Only pending dossiers can be edited",
		)
	await assert_campaign_accepts_submissions(dossier.campaign)

	if payload.title is not None:
		dossier.title = payload.title
	if payload.description is not None:
		dossier.description = payload.description
	if payload.objectives is not None:
		dossier.objectives = payload.objectives
	if payload.budget is not None:
		dossier.budget = payload.budget
	if payload.timeline is not None:
		dossier.timeline = payload.timeline

	await dossier.save()
	refreshed = await get_dossier_or_404(dossier.id)
	return await serialize_dossier_detail(refreshed)


@router.delete("/dossiers/{dossier_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dossier(
	dossier_id: int,
	current_user: CurrentUser,
	settings: AppSettings,
) -> None:
	"""Supprime un dossier (auteur en phase opening ou Super Admin hors closure)."""
	dossier = await get_dossier_or_404(dossier_id)
	await assert_campaign_not_in_closure(dossier.campaign)

	if current_user.role != UserRole.SUPER_ADMIN:
		if dossier.author_id != current_user.id:
			raise HTTPException(
				status_code=status.HTTP_403_FORBIDDEN,
				detail="Insufficient permissions to delete this dossier",
			)
		if dossier.status != DossierStatus.PENDING:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail="Only pending dossiers can be deleted",
			)
		await assert_campaign_accepts_submissions(dossier.campaign)

	storage_keys = [att.storage_key for att in dossier.attachments]
	await dossier.delete()

	upload_root = Path(settings.upload_dir)
	for key in storage_keys:
		file_path = upload_root / key
		if file_path.exists():
			file_path.unlink()


@router.post("/dossiers/{dossier_id}/decision", response_model=DossierDetail)
async def submit_decision(
	dossier_id: int,
	payload: DecisionCreate,
	current_user: CommissionUser,
) -> DossierDetail:
	"""Statue sur un dossier Pending en phase review (budget négatif autorisé en preview)."""
	dossier = await get_dossier_or_404(dossier_id)
	await assert_campaign_allows_review(dossier.campaign)

	if dossier.status != DossierStatus.PENDING:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Dossier has already been decided",
		)

	async with in_transaction():
		await CommissionDecision.create(
			dossier=dossier,
			reviewer=current_user,
			decision=payload.decision,
			comment=payload.comment,
		)
		dossier.status = payload.decision
		await dossier.save()

	refreshed = await get_dossier_or_404(dossier.id)
	await asyncio.to_thread(
		send_dossier_status_email,
		refreshed.author.email,
		refreshed.author.name,
		refreshed.title,
		payload.decision.value,
		payload.comment,
	)
	return await serialize_dossier_detail(refreshed)


@router.get("/dossiers/{dossier_id}/comments", response_model=list[DecisionRead])
async def list_comments(dossier_id: int, current_user: CurrentUser) -> list[DecisionRead]:
	"""Liste les commentaires et décisions commission associés à un dossier."""
	dossier = await get_dossier_or_404(dossier_id)
	assert_dossier_read_access(dossier, current_user)
	return [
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


@router.post("/dossiers/{dossier_id}/comments", response_model=DecisionRead, status_code=201)
async def add_comment(
	dossier_id: int,
	payload: CommentCreate,
	current_user: CommissionUser,
) -> DecisionRead:
	"""Ajoute un commentaire commission en phase review sans statuer définitivement."""
	dossier = await get_dossier_or_404(dossier_id)
	await assert_campaign_allows_review(dossier.campaign)

	decision = await CommissionDecision.create(
		dossier=dossier,
		reviewer=current_user,
		decision=None,
		comment=payload.comment,
	)
	return DecisionRead(
		id=decision.id,
		reviewer_id=current_user.id,
		reviewer_name=current_user.name,
		decision=decision.decision,
		comment=decision.comment,
		created_at=decision.created_at,
	)


@router.post(
	"/dossiers/{dossier_id}/attachments",
	response_model=list[AttachmentRead],
	status_code=status.HTTP_201_CREATED,
)
async def upload_attachments(
	dossier_id: int,
	files: Annotated[list[UploadFile], File(...)],
	current_user: CurrentUser,
	settings: AppSettings,
) -> list[AttachmentRead]:
	"""Téléverse des pièces jointes (.pdf, .docx, .xlsx <= 10 Mo) avec nom UUID sur disque."""
	dossier = await get_dossier_or_404(dossier_id)
	await assert_campaign_not_in_closure(dossier.campaign)

	if current_user.role != UserRole.SUPER_ADMIN:
		if dossier.author_id != current_user.id:
			raise HTTPException(
				status_code=status.HTTP_403_FORBIDDEN,
				detail="Only the author can upload attachments",
			)
		if dossier.status != DossierStatus.PENDING:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail="Attachments cannot be added after a decision",
			)
		await assert_campaign_accepts_submissions(dossier.campaign)

	upload_root = Path(settings.upload_dir)
	upload_root.mkdir(parents=True, exist_ok=True)

	saved_records: list[AttachmentRead] = []
	for upload in files:
		safe_name = Path(upload.filename or "file").name
		ext = Path(safe_name).suffix.lower()
		if ext not in ALLOWED_EXTENSIONS:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail=f"Unsupported file type: {ext or 'unknown'}. Allowed: .pdf, .docx, .xlsx",
			)

		content = await upload.read()
		if len(content) > settings.max_upload_bytes:
			raise HTTPException(
				status_code=status.HTTP_413_CONTENT_TOO_LARGE,
				detail=f"File {safe_name} exceeds maximum size of 10 MB",
			)

		storage_key = f"{uuid4().hex}{ext}"
		target_path = upload_root / storage_key
		target_path.write_bytes(content)

		attachment = await Attachment.create(
			dossier=dossier,
			filename=safe_name,
			storage_key=storage_key,
			content_type=upload.content_type or "application/octet-stream",
			size_bytes=len(content),
		)
		saved_records.append(
			AttachmentRead(
				id=attachment.id,
				filename=attachment.filename,
				content_type=attachment.content_type,
				size_bytes=attachment.size_bytes,
				download_url=f"/api/attachments/{attachment.id}/download",
			)
		)

	return saved_records


@router.get("/attachments/{attachment_id}/download")
async def download_attachment(
	attachment_id: int,
	current_user: CurrentUser,
	settings: AppSettings,
) -> FileResponse:
	"""Télécharge une pièce jointe en binaire après contrôle RBAC."""
	attachment = await (
		Attachment.filter(id=attachment_id)
		.select_related("dossier__author", "dossier__campaign")
		.first()
	)
	if attachment is None:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=f"Attachment {attachment_id} not found",
		)

	assert_dossier_read_access(attachment.dossier, current_user)

	file_path = Path(settings.upload_dir) / attachment.storage_key
	if not file_path.exists():
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Attachment file missing from storage",
		)

	return FileResponse(
		path=file_path,
		media_type=attachment.content_type,
		filename=attachment.filename,
	)


@router.delete("/attachments/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_attachment(
	attachment_id: int,
	current_user: CurrentUser,
	settings: AppSettings,
) -> None:
	"""Supprime une pièce jointe (auteur en phase opening ou Super Admin hors closure)."""
	attachment = await (
		Attachment.filter(id=attachment_id)
		.select_related("dossier__author", "dossier__campaign")
		.first()
	)
	if attachment is None:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=f"Attachment {attachment_id} not found",
		)

	await assert_campaign_not_in_closure(attachment.dossier.campaign)
	if current_user.role != UserRole.SUPER_ADMIN:
		if attachment.dossier.author_id != current_user.id:
			raise HTTPException(
				status_code=status.HTTP_403_FORBIDDEN,
				detail="Insufficient permissions to delete this attachment",
			)
		if attachment.dossier.status != DossierStatus.PENDING:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail="Cannot delete attachment after a decision",
			)
		await assert_campaign_accepts_submissions(attachment.dossier.campaign)

	file_path = Path(settings.upload_dir) / attachment.storage_key
	await attachment.delete()
	if file_path.exists():
		file_path.unlink()
