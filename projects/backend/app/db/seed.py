"""Script de peuplement initial idempotent (avec option --reset) pour Delphes."""

import argparse
import asyncio
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

from tortoise import Tortoise

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.database import TORTOISE_ORM
from app.models.attachment import Attachment
from app.models.campaign import Campaign, CampaignPhase
from app.models.decision import CommissionDecision
from app.models.dossier import Dossier
from app.models.enums import CampaignStatus, DossierStatus, PhaseStatus, PhaseType, UserRole
from app.models.user import User
from app.services.dossiers import compute_initials

DEFAULT_PASSWORD = "delphes-dev-password"

# PDF minimal valide (RFC / PDF 1.4) généré pour la pièce jointe de démonstration
_SEED_PDF_BYTES = (
	b"%PDF-1.4\n"
	b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
	b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
	b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
	b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
	b"4 0 obj\n<< /Length 74 >>\nstream\n"
	b"BT /F1 14 Tf 50 760 Td (Delphes - Dossier Technique Cloud Migration Phase 2) Tj ET\n"
	b"endstream\nendobj\n"
	b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
	b"xref\n0 6\n"
	b"0000000000 65535 f \n"
	b"0000000009 00000 n \n"
	b"0000000058 00000 n \n"
	b"0000000115 00000 n \n"
	b"0000000241 00000 n \n"
	b"0000000365 00000 n \n"
	b"trailer\n<< /Size 6 /Root 1 0 R >>\n"
	b"startxref\n435\n%%EOF\n"
)


def _utc_noon(day: date) -> datetime:
	"""Retourne un datetime UTC à 10h00 pour la date donnée."""
	return datetime.combine(day, time(10, 0), tzinfo=UTC)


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
	submitted_at: datetime,
) -> Dossier:
	dossier = await Dossier.get_or_none(campaign=campaign, title=title)
	if dossier is not None:
		return dossier
	dossier = await Dossier.create(
		campaign=campaign,
		author=author,
		title=title,
		description=description,
		objectives=objectives,
		budget=budget,
		timeline=timeline,
		status=status,
	)
	await Dossier.filter(id=dossier.id).update(submitted_at=submitted_at)
	dossier.submitted_at = submitted_at
	return dossier


async def _ensure_decision(
	dossier: Dossier,
	reviewer: User,
	decision: DossierStatus | None,
	comment: str,
	created_at: datetime,
) -> CommissionDecision:
	existing = await CommissionDecision.get_or_none(
		dossier=dossier,
		reviewer=reviewer,
		decision=decision,
		comment=comment,
	)
	if existing is not None:
		return existing
	record = await CommissionDecision.create(
		dossier=dossier,
		reviewer=reviewer,
		decision=decision,
		comment=comment,
	)
	await CommissionDecision.filter(id=record.id).update(created_at=created_at)
	record.created_at = created_at
	return record


async def _ensure_pdf_attachment(
	dossier: Dossier,
	filename: str,
	storage_key: str,
	upload_root: Path,
) -> Attachment:
	upload_root.mkdir(parents=True, exist_ok=True)
	target_path = upload_root / storage_key
	if not target_path.exists():
		target_path.write_bytes(_SEED_PDF_BYTES)

	existing = await Attachment.get_or_none(storage_key=storage_key)
	if existing is not None:
		return existing
	return await Attachment.create(
		dossier=dossier,
		filename=filename,
		storage_key=storage_key,
		content_type="application/pdf",
		size_bytes=len(_SEED_PDF_BYTES),
	)


async def _purge_database(upload_root: Path) -> None:
	"""Purge toutes les tables applicatives dans l'ordre des clés étrangères."""
	for att in await Attachment.all():
		file_path = upload_root / att.storage_key
		if file_path.exists():
			file_path.unlink()

	await Attachment.all().delete()
	await CommissionDecision.all().delete()
	await Dossier.all().delete()
	await CampaignPhase.all().delete()
	await Campaign.all().delete()
	await User.all().update(manager_id=None)
	await User.all().delete()


async def seed_database(
	*,
	reset: bool = False,
	upload_dir: Path | str | None = None,
) -> None:
	"""Peuple la base (mode idempotent par défaut, ou purge complète si reset=True)."""
	upload_root = Path(upload_dir) if upload_dir is not None else Path(get_settings().upload_dir)
	if reset:
		await _purge_database(upload_root)

	today = date.today()

	await _ensure_user(
		email="admin@delphes.fr",
		name="Jean-François Morea",
		role=UserRole.SUPER_ADMIN,
		department="Administration",
	)
	commission = await _ensure_user(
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
	camille = await _ensure_user(
		email="camille.laurent@company.com",
		name="Camille Laurent",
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

	# 4 campagnes ancrées dynamiquement sur la date courante (fin 2026 -> 2027)
	digital_open_start = today - timedelta(days=20)
	digital_open_end = today + timedelta(days=45)
	c_digital = await _ensure_campaign(
		name="Digital Transformation 2027",
		closes_at=digital_open_end,
		status=CampaignStatus.OPEN,
		total_budget=500000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.ACTIVE,
				digital_open_start,
				digital_open_end,
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.UPCOMING,
				digital_open_end + timedelta(days=1),
				digital_open_end + timedelta(days=20),
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.UPCOMING,
				digital_open_end + timedelta(days=21),
				digital_open_end + timedelta(days=35),
			),
		],
	)

	innov_open_start = today - timedelta(days=15)
	innov_open_end = today + timedelta(days=60)
	c_innovation = await _ensure_campaign(
		name="Innovation Fund Q1 2027",
		closes_at=innov_open_end,
		status=CampaignStatus.OPEN,
		total_budget=400000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.ACTIVE,
				innov_open_start,
				innov_open_end,
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.UPCOMING,
				innov_open_end + timedelta(days=1),
				innov_open_end + timedelta(days=20),
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.UPCOMING,
				innov_open_end + timedelta(days=21),
				innov_open_end + timedelta(days=35),
			),
		],
	)

	green_open_start = today - timedelta(days=75)
	green_open_end = today - timedelta(days=15)
	green_review_start = today - timedelta(days=14)
	green_review_end = today + timedelta(days=15)
	c_green = await _ensure_campaign(
		name="Green Initiative 2026",
		closes_at=green_open_end,
		status=CampaignStatus.CLOSED,
		total_budget=300000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.COMPLETED,
				green_open_start,
				green_open_end,
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.ACTIVE,
				green_review_start,
				green_review_end,
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.UPCOMING,
				green_review_end + timedelta(days=1),
				green_review_end + timedelta(days=15),
			),
		],
	)

	hr_open_start = today - timedelta(days=120)
	hr_open_end = today - timedelta(days=60)
	hr_review_start = today - timedelta(days=59)
	hr_review_end = today - timedelta(days=30)
	c_hr = await _ensure_campaign(
		name="HR Tech Modernization 2026",
		closes_at=hr_open_end,
		status=CampaignStatus.DONE,
		total_budget=200000,
		phases_config=[
			(
				PhaseType.OPENING,
				"Opening phase",
				PhaseStatus.COMPLETED,
				hr_open_start,
				hr_open_end,
			),
			(
				PhaseType.REVIEW,
				"Review phase",
				PhaseStatus.COMPLETED,
				hr_review_start,
				hr_review_end,
			),
			(
				PhaseType.CLOSURE,
				"Closure phase",
				PhaseStatus.ACTIVE,
				hr_review_end + timedelta(days=1),
				today - timedelta(days=5),
			),
		],
	)

	# Dossiers en phase Opening (uniquement Pending, dates dans la fenêtre d'ouverture)
	d_cloud = await _ensure_dossier(
		campaign=c_digital,
		author=sophie,
		title="Cloud Migration Phase 2",
		description=(
			"Migration des applicatifs critiques vers une infrastructure conteneurisée "
			"multi-noeuds afin de réduire les coûts et fiabiliser les mises en production."
		),
		objectives=[
			"Réduire les coûts d'infrastructure de 30 %",
			"Garantir une disponibilité SLA de 99,9 %",
			"Industrialiser la chaîne CI/CD avec rollback automatique",
		],
		budget=45000,
		timeline="Q2 2027",
		status=DossierStatus.PENDING,
		submitted_at=_utc_noon(digital_open_start + timedelta(days=5)),
	)
	await _ensure_pdf_attachment(
		dossier=d_cloud,
		filename="architecture-cloud-phase2.pdf",
		storage_key="seed-architecture-cloud-phase2.pdf",
		upload_root=upload_root,
	)

	await _ensure_dossier(
		campaign=c_digital,
		author=manager,
		title="Zero-Trust Network Rollout",
		description=(
			"Déploiement d'une segmentation réseau zero-trust avec authentification mutuelle "
			"et journalisation centralisée des accès inter-services."
		),
		objectives=[
			"Supprimer les accès VPN plats sur l'ensemble des environnements",
			"Généraliser le MFA matériel et TOTP pour les administrateurs",
		],
		budget=60000,
		timeline="Q2 2027",
		status=DossierStatus.PENDING,
		submitted_at=_utc_noon(digital_open_start + timedelta(days=8)),
	)

	await _ensure_dossier(
		campaign=c_innovation,
		author=thomas,
		title="AI Analytics Dashboard",
		description=(
			"Conception d'un tableau de bord décisionnel temps réel couplé à des modèles "
			"de détection d'anomalies budgétaires et de prévision d'activité trimestrielle."
		),
		objectives=[
			"Unifier 12 sources KPI métiers dans un entrepôt analytique unique",
			"Détecter les dérives budgétaires avec 30 jours d'avance",
			"Réduire le temps de préparation des comités de direction de 60 %",
		],
		budget=28000,
		timeline="Q2 2027",
		status=DossierStatus.PENDING,
		submitted_at=_utc_noon(innov_open_start + timedelta(days=4)),
	)

	await _ensure_dossier(
		campaign=c_innovation,
		author=jean,
		title="ERP System Upgrade",
		description=(
			"Montée de version majeure des modules finance et logistique de l'ERP "
			"pour unifier le suivi des commandes fournisseurs sur nos quatre sites."
		),
		objectives=[
			"Consolider le reporting financier sur 4 sites européens",
			"Automatiser le rapprochement des factures fournisseurs",
		],
		budget=85000,
		timeline="Q3 2027",
		status=DossierStatus.PENDING,
		submitted_at=_utc_noon(innov_open_start + timedelta(days=10)),
	)

	# Dossiers en phase Review (Green Initiative 2026) : 1 Rejected, 1 Approved, 1 Pending à statuer
	d_solar = await _ensure_dossier(
		campaign=c_green,
		author=camille,
		title="Solar Panel Installation",
		description=(
			"Installation de panneaux photovoltaïques sur les toitures des bâtiments "
			"tertiaires et entrepôts afin de réduire la facture électrique et l'empreinte carbone."
		),
		objectives=[
			"Réduire les dépenses énergétiques des sites de 40 %",
			"Couvrir 35 % de la consommation diurne par autoconsommation",
		],
		budget=120000,
		timeline="Q3 2027",
		status=DossierStatus.REJECTED,
		submitted_at=_utc_noon(green_open_start + timedelta(days=12)),
	)
	await _ensure_decision(
		dossier=d_solar,
		reviewer=commission,
		decision=DossierStatus.REJECTED,
		comment=(
			"Investissement initial trop élevé sur l'enveloppe 2026 ; la commission recommande "
			"de représenter un lot pilote limité au siège social lors de la prochaine campagne."
		),
		created_at=_utc_noon(green_review_start + timedelta(days=3)),
	)

	d_heat = await _ensure_dossier(
		campaign=c_green,
		author=sophie,
		title="Datacenter Heat Recovery",
		description=(
			"Mise en place d'un échangeur thermique sur la salle serveurs pour préchauffer "
			"le circuit d'eau chaude sanitaire du bâtiment principal."
		),
		objectives=[
			"Valoriser 65 % de la chaleur fatale issue des baies de calcul",
			"Abaisser le PUE du datacenter interne de 1,65 à 1,35",
		],
		budget=90000,
		timeline="Q1 2027",
		status=DossierStatus.APPROVED,
		submitted_at=_utc_noon(green_open_start + timedelta(days=18)),
	)
	await _ensure_decision(
		dossier=d_heat,
		reviewer=commission,
		decision=DossierStatus.APPROVED,
		comment="ROI estimé à 22 mois et impact environnemental mesurable : dossier validé.",
		created_at=_utc_noon(green_review_start + timedelta(days=5)),
	)

	d_portal = await _ensure_dossier(
		campaign=c_green,
		author=pierre,
		title="Customer Portal Eco-Redesign",
		description=(
			"Refonte écoconçue du portail client libre-service avec réduction du poids des pages, "
			"accessibilité RGAA et hébergement optimisé basse consommation."
		),
		objectives=[
			"Diviser par 3 le poids moyen des pages servies aux clients",
			"Atteindre la conformité RGAA niveau AA et réduire les tickets support de 25 %",
		],
		budget=55000,
		timeline="Q2 2027",
		status=DossierStatus.PENDING,
		submitted_at=_utc_noon(green_open_start + timedelta(days=25)),
	)
	await _ensure_decision(
		dossier=d_portal,
		reviewer=commission,
		decision=None,
		comment="Dossier solide ; merci de confirmer le devis d'audit RGAA avant vote final.",
		created_at=_utc_noon(green_review_start + timedelta(days=6)),
	)

	# Dossier en phase Closure (HR Tech Modernization 2026) : validé dans l'enveloppe
	d_hr = await _ensure_dossier(
		campaign=c_hr,
		author=claire,
		title="Remote Work & Onboarding Portal",
		description=(
			"Plateforme unifiée d'intégration des nouveaux collaborateurs, gestion des demandes "
			"de télétravail et provisioning automatisé des postes informatiques."
		),
		objectives=[
			"Réduire de moitié le délai de mise à disposition des postes IT",
			"Digitaliser 100 % des parcours d'onboarding multi-équipes",
		],
		budget=65000,
		timeline="Q1 2027",
		status=DossierStatus.APPROVED,
		submitted_at=_utc_noon(hr_open_start + timedelta(days=15)),
	)
	await _ensure_decision(
		dossier=d_hr,
		reviewer=commission,
		decision=DossierStatus.APPROVED,
		comment="Projet validé à l'unanimité et clôturé dans l'enveloppe budgétaire allouée.",
		created_at=_utc_noon(hr_review_start + timedelta(days=10)),
	)


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description="Peuple la base de données Delphes avec des données de démonstration.",
	)
	parser.add_argument(
		"--reset",
		action="store_true",
		help="Purge intégralement les données applicatives avant de re-seeder.",
	)
	return parser.parse_args(argv)


async def main(*, reset: bool = False) -> None:
	"""Point d'entrée CLI pour initialiser le schéma (safe) et exécuter le seed."""
	await Tortoise.init(config=TORTOISE_ORM)
	try:
		await Tortoise.generate_schemas(safe=True)
		await seed_database(reset=reset)
	finally:
		await Tortoise.close_connections()


if __name__ == "__main__":
	args = _parse_args()
	asyncio.run(main(reset=bool(args.reset)))
