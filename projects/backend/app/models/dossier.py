from typing import TYPE_CHECKING

from tortoise import fields
from tortoise.models import Model

from app.models.campaign import Campaign
from app.models.enums import DossierStatus
from app.models.user import User

if TYPE_CHECKING:
	from app.models.attachment import Attachment
	from app.models.decision import CommissionDecision


class Dossier(Model):
	"""Demande de projet soumise par un employé ou un manager dans une campagne."""

	id = fields.IntField(primary_key=True)
	campaign: fields.ForeignKeyRelation[Campaign] = fields.ForeignKeyField(
		"models.Campaign",
		related_name="dossiers",
		on_delete=fields.RESTRICT,
	)
	author: fields.ForeignKeyRelation[User] = fields.ForeignKeyField(
		"models.User",
		related_name="dossiers",
		on_delete=fields.CASCADE,
	)
	title = fields.CharField(max_length=200)
	description = fields.TextField()
	objectives = fields.JSONField(default=list)
	budget = fields.IntField()
	timeline = fields.CharField(max_length=80, null=True)
	status = fields.CharEnumField(DossierStatus, default=DossierStatus.PENDING, max_length=16)
	submitted_at = fields.DatetimeField(auto_now_add=True)
	updated_at = fields.DatetimeField(auto_now=True)

	campaign_id: int
	author_id: int
	attachments: fields.ReverseRelation["Attachment"]
	decisions: fields.ReverseRelation["CommissionDecision"]

	class Meta:
		table = "dossiers"
