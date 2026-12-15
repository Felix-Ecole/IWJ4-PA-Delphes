"""Script de peuplement initial idempotent reprenant les données normalisées du front."""

import asyncio
from datetime import date

from tortoise import Tortoise

from app.core.security import hash_password
from app.db.database import TORTOISE_ORM
from app.models.campaign import Campaign, CampaignPhase
from app.models.dossier import Dossier
from app.models.enums import CampaignStatus, DossierStatus, PhaseStatus, PhaseType, UserRole
from app.models.user import User
from app.services.dossiers import compute_initials

DEFAULT_PASSWORD = "delphes-dev-password"


async def _ensure_user(
	email: str,
	name: str,
	role: UserRole,
	department: str,
	manager: User | None = None,
) -> User:
	user = await User.get_or_none(email=email)
	if user is not None:
		return user
	return await User.create(
		email=email,
		name=name,
		initials=compute_initials(name),
		password_hash=hash_password(DEFAULT_PASSWORD),
		role=role,
		department=department,
		manager=manager,
	)


async def _ensure_campaign(
	name: str,
	closes_at: date,
	status: CampaignStatus,
	total_budget: int,
	phases_config: list[tuple[PhaseType, str, PhaseStatus, date | None, date | None]],
) -> Campaign:
	campaign = await Campaign.get_or_none(name=name)
	if campaign is None:
		campaign = await Campaign.create(
			name=name,
			closes_at=closes_at,
			status=status,
			total_budget=total_budget,
		)
	for phase_type, phase_name, phase_status, start_date, end_date in phases_config:
		existing_phase = await CampaignPhase.get_or_none(campaign=campaign, type=phase_type)
		if existing_phase is None:
			await CampaignPhase.create(
				campaign=campaign,
				type=phase_type,
				name=phase_name,
				status=phase_status,
				start_date=start_date,
				end_date=end_date,
			)
	return campaign


async def _ensure_dossier(
	campaign: Campaign,
	author: User,
	title: str,
	description: str,
	objectives: list[str],
	budget: int,
	timeline: str,
	status: DossierStatus,
) -> Dossier:
	dossier = await Dossier.get_or_none(campaign=campaign, title=title)
	if dossier is not None:
		return dossier
	return await Dossier.create(
		campaign=campaign,
		author=author,
		title=title,
		description=description,
		objectives=objectives,
		budget=budget,
		timeline=timeline,
		status=status,
	)


async def seed_database() -> None:
	"""Peuple la base de manière idempotente (4 rôles, campagnes, phases, dossiers)."""
	await _ensure_user(
		email="admin@delphes.fr",
		name="Jean-François Morea",
		role=UserRole.SUPER_ADMIN,
		department="Administration",
	)
	await _ensure_user(
		email="commission@delphes.fr",
		name="Marie Leclerc",
		role=UserRole.COMMISSION_MEMBER,
		department="Commission",
	)
	manager = await _ensure_user(
		email="manager@delphes.fr",
		name="Marc Lefèvre",
		role=UserRole.MANAGER,
		department="Technology",
	)

	sophie = await _ensure_user(
		email="sophie.martin@company.com",
		name="Sophie Martin",
		role=UserRole.EMPLOYEE,
		department="Technology",
		manager=manager,
	)
	thomas = await _ensure_user(
		email="thomas.dupont@company.com",
		name="Thomas Dupont",
		role=UserRole.EMPLOYEE,
		department="Data & AI",
		manager=manager,
	)
	marie_facilities = await _ensure_user(
		email="marie.facilities@company.com",
		name="Marie Leclerc",
		role=UserRole.EMPLOYEE,
		department="Facilities",
	)
	jean = await _ensure_user(
		email="jean.moreau@company.com",
		name="Jean Moreau",
		role=UserRole.EMPLOYEE,
		department="Operations",
	)
	claire = await _ensure_user(
		email="claire.bernard@company.com",
		name="Claire Bernard",
		role=UserRole.EMPLOYEE,
		department="Human Resources",
	)
	pierre = await _ensure_user(
		email="pierre.dubois@company.com",
		name="Pierre Dubois",
		role=UserRole.EMPLOYEE,
		department="Marketing",
	)

	c_digital = await _ensure_campaign(
		name="Digital Transformation 2025",
		closes_at=date(2025, 3, 31),
		status=CampaignStatus.OPEN,
		total_budget=500000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.ACTIVE,
				date(2025, 1, 1),
				date(2025, 3, 31),
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.UPCOMING,
				date(2025, 4, 1),
				date(2025, 4, 15),
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.UPCOMING,
				date(2025, 4, 16),
				date(2025, 4, 30),
			),
		],
	)
	c_innovation = await _ensure_campaign(
		name="Innovation Fund Q1",
		closes_at=date(2025, 2, 28),
		status=CampaignStatus.OPEN,
		total_budget=500000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.ACTIVE,
				date(2025, 1, 1),
				date(2025, 2, 28),
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.UPCOMING,
				date(2025, 3, 1),
				date(2025, 3, 15),
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.UPCOMING,
				date(2025, 3, 16),
				date(2025, 3, 31),
			),
		],
	)
	c_green = await _ensure_campaign(
		name="Green Initiative",
		closes_at=date(2025, 1, 15),
		status=CampaignStatus.CLOSED,
		total_budget=300000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.COMPLETED,
				date(2024, 11, 1),
				date(2025, 1, 15),
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.ACTIVE,
				date(2025, 1, 16),
				date(2025, 1, 31),
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.UPCOMING,
				date(2025, 2, 1),
				date(2025, 2, 15),
			),
		],
	)
	await _ensure_campaign(
		name="HR Tech Modernization",
		closes_at=date(2024, 12, 31),
		status=CampaignStatus.DONE,
		total_budget=200000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.COMPLETED,
				date(2024, 10, 1),
				date(2024, 11, 30),
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.COMPLETED,
				date(2024, 12, 1),
				date(2024, 12, 15),
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.ACTIVE,
				date(2024, 12, 16),
				date(2024, 12, 31),
			),
		],
	)

	await _ensure_dossier(
		campaign=c_digital,
		author=sophie,
		title="Cloud Migration Phase 2",
		description=(
			"This project aims to migrate our legacy systems to a modern cloud "
			"infrastructure to reduce costs and improve reliability."
		),
		objectives=[
			"Reduce infrastructure costs by 30%",
			"Improve system uptime to 99.9% SLA",
			"Enable CI/CD deployment pipeline",
		],
		budget=45000,
		timeline="Q2 2025",
		status=DossierStatus.APPROVED,
	)
	await _ensure_dossier(
		campaign=c_innovation,
		author=thomas,
		title="AI Analytics Dashboard",
		description=(
			"This project aims to modernize the existing infrastructure by migrating "
			"legacy systems to a cloud-native architecture."
		),
		objectives=[
			"Reduce infrastructure costs by 30%",
			"Improve system uptime to 99.9% SLA",
			"Enable CI/CD deployment pipeline",
			"Support 3x current peak load capacity",
		],
		budget=28000,
		timeline="Q2 2025",
		status=DossierStatus.PENDING,
	)
	await _ensure_dossier(
		campaign=c_green,
		author=marie_facilities,
		title="Solar Panel Installation",
		description=(
			"Installation of solar panels across all company facilities to reduce "
			"energy costs and carbon footprint."
		),
		objectives=["Reduce energy costs by 40%", "Achieve carbon neutrality by 2026"],
		budget=120000,
		timeline="Q3 2025",
		status=DossierStatus.REJECTED,
	)
	await _ensure_dossier(
		campaign=c_digital,
		author=jean,
		title="ERP System Upgrade",
		description="Upgrade core ERP modules to unify finance and supply chain reporting.",
		objectives=["Consolidate reporting across 4 sites", "Automate invoice reconciliation"],
		budget=85000,
		timeline="Q3 2025",
		status=DossierStatus.PENDING,
	)
	await _ensure_dossier(
		campaign=c_innovation,
		author=claire,
		title="Remote Work Infrastructure",
		description="Deploy zero-trust VPN and collaboration tooling for hybrid teams.",
		objectives=[
			"Zero-trust access for 100% of employees",
			"Reduce onboarding IT delay by 50%",
		],
		budget=32000,
		timeline="Q2 2025",
		status=DossierStatus.APPROVED,
	)
	await _ensure_dossier(
		campaign=c_green,
		author=pierre,
		title="Customer Portal Redesign",
		description=(
			"Revamp customer self-service portal with accessibility and energy-efficient assets."
		),
		objectives=["Improve CSAT by 15 points", "Cut support ticket volume by 25%"],
		budget=55000,
		timeline="Q4 2025",
		status=DossierStatus.PENDING,
	)


async def main() -> None:
	"""Point d'entrée CLI pour initialiser le schéma (safe) et exécuter le seed."""
	await Tortoise.init(config=TORTOISE_ORM)
	try:
		await Tortoise.generate_schemas(safe=True)
		await seed_database()
	finally:
		await Tortoise.close_connections()


if __name__ == "__main__":
	asyncio.run(main())
