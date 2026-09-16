from enum import StrEnum


class UserRole(StrEnum):
	"""Rôles applicatifs autorisés sur la plateforme Delphes."""

	EMPLOYEE = "Employee"
	MANAGER = "Manager"
	COMMISSION_MEMBER = "Commission Member"
	SUPER_ADMIN = "Super Admin"


class CampaignStatus(StrEnum):
	"""Statuts globaux d'une campagne de projets."""

	OPEN = "Open"
	CLOSED = "Closed"
	DONE = "Done"


class PhaseType(StrEnum):
	"""Identifiants techniques des trois phases ordonnées d'une campagne."""

	OPENING = "opening"
	REVIEW = "review"
	CLOSURE = "closure"


class PhaseStatus(StrEnum):
	"""Statuts d'avancement d'une phase de campagne."""

	ACTIVE = "Active"
	UPCOMING = "Upcoming"
	COMPLETED = "Completed"


class DossierStatus(StrEnum):
	"""Statuts d'instruction d'une demande de projet."""

	PENDING = "Pending"
	APPROVED = "Approved"
	REJECTED = "Rejected"
