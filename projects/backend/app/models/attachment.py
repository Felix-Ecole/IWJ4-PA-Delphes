from tortoise import fields
from tortoise.models import Model

from app.models.dossier import Dossier


class Attachment(Model):
	"""Métadonnées d'une pièce jointe stockée sur le volume persistant."""

	id = fields.IntField(primary_key=True)
	dossier: fields.ForeignKeyRelation[Dossier] = fields.ForeignKeyField(
		"models.Dossier",
		related_name="attachments",
		on_delete=fields.CASCADE,
	)
	filename = fields.CharField(max_length=255)
	storage_key = fields.CharField(max_length=255, unique=True)
	content_type = fields.CharField(max_length=120)
	size_bytes = fields.IntField()
	uploaded_at = fields.DatetimeField(auto_now_add=True)

	dossier_id: int

	class Meta:
		table = "attachments"
