from tortoise import fields
from tortoise.models import Model

from app.models.enums import UserRole


class User(Model):
	"""Compte utilisateur avec rôle RBAC, rattachement manager et secret TOTP."""

	id = fields.IntField(primary_key=True)
	email = fields.CharField(max_length=255, unique=True)
	name = fields.CharField(max_length=150)
	initials = fields.CharField(max_length=4)
	password_hash = fields.CharField(max_length=255)
	role = fields.CharEnumField(UserRole, default=UserRole.EMPLOYEE, max_length=32)
	department = fields.CharField(max_length=120, default="General")
	manager: fields.ForeignKeyNullableRelation["User"] = fields.ForeignKeyField(
		"models.User",
		related_name="subordinates",
		on_delete=fields.SET_NULL,
		null=True,
	)
	totp_secret = fields.CharField(max_length=255, null=True)
	totp_enabled = fields.BooleanField(default=False)
	is_active = fields.BooleanField(default=True)
	created_at = fields.DatetimeField(auto_now_add=True)

	manager_id: int | None

	class Meta:
		table = "users"
