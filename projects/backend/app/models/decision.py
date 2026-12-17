from tortoise import fields
from tortoise.models import Model

from app.models.dossier import Dossier
from app.models.enums import DossierStatus
from app.models.user import User


class CommissionDecision(Model):
	"""Décision ou commentaire déposé par un membre de la commission."""

	id = fields.IntField(primary_key=True)
	dossier: fields.ForeignKeyRelation[Dossier] = fields.ForeignKeyField(
		"models.Dossier",
		related_name="decisions",
		on_delete=fields.CASCADE,
	)
	reviewer: fields.ForeignKeyRelation[User] = fields.ForeignKeyField(
		"models.User",
		related_name="decisions",
		on_delete=fields.CASCADE,
	)
	decision = fields.CharEnumField(DossierStatus, max_length=16, null=True)
	comment = fields.TextField(default="")
	created_at = fields.DatetimeField(auto_now_add=True)

	dossier_id: int
	reviewer_id: int

	class Meta:
		table = "commission_decisions"
