from tortoise import fields
from tortoise.models import Model

from app.models.enums import CampaignStatus, PhaseStatus, PhaseType


class Campaign(Model):
	"""Campagne de soumission de projets avec enveloppe budgétaire dédiée."""

	id = fields.IntField(primary_key=True)
	name = fields.CharField(max_length=200)
	closes_at = fields.DateField()
	status = fields.CharEnumField(CampaignStatus, default=CampaignStatus.OPEN, max_length=16)
	total_budget = fields.IntField()
	created_at = fields.DatetimeField(auto_now_add=True)

	phases: fields.ReverseRelation["CampaignPhase"]

	class Meta:
		table = "campaigns"


class CampaignPhase(Model):
	"""Phase individuelle d'une campagne (ouverture, examen ou clôture)."""

	id = fields.IntField(primary_key=True)
	campaign: fields.ForeignKeyRelation[Campaign] = fields.ForeignKeyField(
		"models.Campaign",
		related_name="phases",
		on_delete=fields.CASCADE,
	)
	type = fields.CharEnumField(PhaseType, max_length=16)
	name = fields.CharField(max_length=80)
	status = fields.CharEnumField(PhaseStatus, default=PhaseStatus.UPCOMING, max_length=16)
	start_date = fields.DateField(null=True)
	end_date = fields.DateField(null=True)

	campaign_id: int

	class Meta:
		table = "campaign_phases"
		unique_together = (("campaign", "type"),)
