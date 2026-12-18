from tortoise import migrations
from tortoise.migrations import operations as ops
import functools
from app.models.enums import CampaignStatus, DossierStatus, PhaseStatus, PhaseType, UserRole
from json import dumps, loads
from tortoise.fields.base import OnDelete
from tortoise import fields

class Migration(migrations.Migration):
    initial = True

    operations = [
        ops.CreateModel(
            name='Campaign',
            fields=[
                ('id', fields.IntField(generated=True, primary_key=True, unique=True, db_index=True)),
                ('name', fields.CharField(max_length=200)),
                ('closes_at', fields.DateField()),
                ('status', fields.CharEnumField(default=CampaignStatus.OPEN, description='OPEN: Open\nCLOSED: Closed\nDONE: Done', enum_type=CampaignStatus, max_length=16)),
                ('total_budget', fields.IntField()),
                ('created_at', fields.DatetimeField(auto_now=False, auto_now_add=True)),
            ],
            options={'table': 'campaigns', 'app': 'models', 'pk_attr': 'id', 'table_description': 'Campagne de soumission de projets avec enveloppe budgétaire dédiée.'},
            bases=['Model'],
        ),
        ops.CreateModel(
            name='CampaignPhase',
            fields=[
                ('id', fields.IntField(generated=True, primary_key=True, unique=True, db_index=True)),
                ('campaign', fields.ForeignKeyField('models.Campaign', source_field='campaign_id', db_constraint=True, to_field='id', related_name='phases', on_delete=OnDelete.CASCADE)),
                ('type', fields.CharEnumField(description='OPENING: opening\nREVIEW: review\nCLOSURE: closure', enum_type=PhaseType, max_length=16)),
                ('name', fields.CharField(max_length=80)),
                ('status', fields.CharEnumField(default=PhaseStatus.UPCOMING, description='ACTIVE: Active\nUPCOMING: Upcoming\nCOMPLETED: Completed', enum_type=PhaseStatus, max_length=16)),
                ('start_date', fields.DateField(null=True)),
                ('end_date', fields.DateField(null=True)),
            ],
            options={'table': 'campaign_phases', 'app': 'models', 'unique_together': (('campaign', 'type'),), 'pk_attr': 'id', 'table_description': "Phase individuelle d'une campagne (ouverture, examen ou clôture)."},
            bases=['Model'],
        ),
        ops.CreateModel(
            name='User',
            fields=[
                ('id', fields.IntField(generated=True, primary_key=True, unique=True, db_index=True)),
                ('email', fields.CharField(unique=True, max_length=255)),
                ('name', fields.CharField(max_length=150)),
                ('initials', fields.CharField(max_length=4)),
                ('password_hash', fields.CharField(max_length=255)),
                ('role', fields.CharEnumField(default=UserRole.EMPLOYEE, description='EMPLOYEE: Employee\nMANAGER: Manager\nCOMMISSION_MEMBER: Commission Member\nSUPER_ADMIN: Super Admin', enum_type=UserRole, max_length=32)),
                ('department', fields.CharField(default='General', max_length=120)),
                ('manager', fields.ForeignKeyField('models.User', source_field='manager_id', null=True, db_constraint=True, to_field='id', related_name='subordinates', on_delete=OnDelete.SET_NULL)),
                ('totp_secret', fields.CharField(null=True, max_length=255)),
                ('totp_enabled', fields.BooleanField(default=False)),
                ('is_active', fields.BooleanField(default=True)),
                ('created_at', fields.DatetimeField(auto_now=False, auto_now_add=True)),
            ],
            options={'table': 'users', 'app': 'models', 'pk_attr': 'id', 'table_description': 'Compte utilisateur avec rôle RBAC, rattachement manager et secret TOTP.'},
            bases=['Model'],
        ),
        ops.CreateModel(
            name='Dossier',
            fields=[
                ('id', fields.IntField(generated=True, primary_key=True, unique=True, db_index=True)),
                ('campaign', fields.ForeignKeyField('models.Campaign', source_field='campaign_id', db_constraint=True, to_field='id', related_name='dossiers', on_delete=OnDelete.RESTRICT)),
                ('author', fields.ForeignKeyField('models.User', source_field='author_id', db_constraint=True, to_field='id', related_name='dossiers', on_delete=OnDelete.CASCADE)),
                ('title', fields.CharField(max_length=200)),
                ('description', fields.TextField(unique=False)),
                ('objectives', fields.JSONField(default=list, encoder=functools.partial(dumps, separators=(',', ':')), decoder=loads)),
                ('budget', fields.IntField()),
                ('timeline', fields.CharField(null=True, max_length=80)),
                ('status', fields.CharEnumField(default=DossierStatus.PENDING, description='PENDING: Pending\nAPPROVED: Approved\nREJECTED: Rejected', enum_type=DossierStatus, max_length=16)),
                ('submitted_at', fields.DatetimeField(auto_now=False, auto_now_add=True)),
                ('updated_at', fields.DatetimeField(auto_now=True, auto_now_add=False)),
            ],
            options={'table': 'dossiers', 'app': 'models', 'pk_attr': 'id', 'table_description': 'Demande de projet soumise par un employé ou un manager dans une campagne.'},
            bases=['Model'],
        ),
        ops.CreateModel(
            name='Attachment',
            fields=[
                ('id', fields.IntField(generated=True, primary_key=True, unique=True, db_index=True)),
                ('dossier', fields.ForeignKeyField('models.Dossier', source_field='dossier_id', db_constraint=True, to_field='id', related_name='attachments', on_delete=OnDelete.CASCADE)),
                ('filename', fields.CharField(max_length=255)),
                ('storage_key', fields.CharField(unique=True, max_length=255)),
                ('content_type', fields.CharField(max_length=120)),
                ('size_bytes', fields.IntField()),
                ('uploaded_at', fields.DatetimeField(auto_now=False, auto_now_add=True)),
            ],
            options={'table': 'attachments', 'app': 'models', 'pk_attr': 'id', 'table_description': "Métadonnées d'une pièce jointe stockée sur le volume persistant."},
            bases=['Model'],
        ),
        ops.CreateModel(
            name='CommissionDecision',
            fields=[
                ('id', fields.IntField(generated=True, primary_key=True, unique=True, db_index=True)),
                ('dossier', fields.ForeignKeyField('models.Dossier', source_field='dossier_id', db_constraint=True, to_field='id', related_name='decisions', on_delete=OnDelete.CASCADE)),
                ('reviewer', fields.ForeignKeyField('models.User', source_field='reviewer_id', db_constraint=True, to_field='id', related_name='decisions', on_delete=OnDelete.CASCADE)),
                ('decision', fields.CharEnumField(null=True, description='PENDING: Pending\nAPPROVED: Approved\nREJECTED: Rejected', enum_type=DossierStatus, max_length=16)),
                ('comment', fields.TextField(default='', unique=False)),
                ('created_at', fields.DatetimeField(auto_now=False, auto_now_add=True)),
            ],
            options={'table': 'commission_decisions', 'app': 'models', 'pk_attr': 'id', 'table_description': 'Décision ou commentaire déposé par un membre de la commission.'},
            bases=['Model'],
        ),
    ]
