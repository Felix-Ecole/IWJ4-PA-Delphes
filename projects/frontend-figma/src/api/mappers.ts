import type {
	ApiCampaign,
	ApiDossierDetail,
	ApiDossierListItem,
	ApiUser,
	Campaign,
	Dossier,
	User,
	UserRole
} from '@/types';

const ROLE_LABELS: Record<UserRole, string> = {
	Employee: 'Collaborateur',
	Manager: 'Manager',
	'Commission Member': 'Membre de la Commission',
	'Super Admin': 'Super Administrateur'
};

export function getRoleLabel(role: UserRole): string {
	return ROLE_LABELS[role] || role;
}

export function formatIsoDate(value: string | null | undefined): string {
	if (!value) return '—';
	const date = new Date(value);
	if (Number.isNaN(date.getTime())) return value;
	return new Intl.DateTimeFormat('fr-FR', {
		day: '2-digit',
		month: 'short',
		year: 'numeric'
	}).format(date);
}

export function mapUser(dto: ApiUser): User {
	return {
		id: dto.id,
		name: dto.name,
		email: dto.email,
		role: dto.role,
		roleLabel: getRoleLabel(dto.role),
		department: dto.department,
		initials: dto.initials,
		managerId: dto.manager_id,
		totpEnabled: dto.totp_enabled,
		isActive: dto.is_active,
		avatarBg: dto.role === 'Super Admin' ? '#235CB1' : '#6495ED'
	};
}

export function mapCampaign(dto: ApiCampaign): Campaign {
	return {
		id: dto.id,
		title: dto.name,
		budgetEnvelope: dto.total_budget,
		allocatedBudget: dto.allocated_budget,
		remainingBudget: dto.remaining_budget,
		closesAt: formatIsoDate(dto.closes_at),
		submissionsCount: dto.submissions_count,
		status: dto.status,
		phases: (dto.phases || []).map((p) => ({
			id: p.id,
			name: p.name,
			type: p.type,
			status: p.status,
			startDate: p.start_date || '',
			endDate: p.end_date || ''
		}))
	};
}

export function mapDossierListItem(dto: ApiDossierListItem): Dossier {
	return {
		id: dto.id,
		campaignId: dto.campaign_id,
		campaignTitle: dto.campaign_name,
		projectTitle: dto.title,
		description: '',
		strategicObjectives: [],
		estimatedBudget: dto.budget,
		timeline: dto.timeline || '—',
		attachments: [],
		decisions: [],
		submittedBy: {
			id: dto.author.id,
			name: dto.author.name,
			department: dto.author.department,
			initials: dto.author.initials
		},
		submittedAt: formatIsoDate(dto.submitted_at),
		status: dto.status
	};
}

export function mapDossierDetail(dto: ApiDossierDetail): Dossier {
	return {
		id: dto.id,
		campaignId: dto.campaign.id,
		campaignTitle: dto.campaign.name,
		campaignTotalBudget: dto.campaign.total_budget,
		campaignRemainingBudget: dto.campaign.remaining_budget,
		projectTitle: dto.title,
		description: dto.description,
		strategicObjectives: dto.objectives || [],
		estimatedBudget: dto.budget,
		timeline: dto.timeline || '—',
		attachments: (dto.attachments || []).map((att) => ({
			id: att.id,
			name: att.filename,
			size: att.size_bytes,
			type: att.filename.split('.').pop() || 'file',
			downloadUrl: att.download_url
		})),
		decisions: (dto.decisions || []).map((dec) => ({
			id: dec.id,
			reviewerId: dec.reviewer_id,
			reviewerName: dec.reviewer_name,
			decision: dec.decision,
			comment: dec.comment,
			createdAt: formatIsoDate(dec.created_at)
		})),
		submittedBy: {
			id: dto.author.id,
			name: dto.author.name,
			department: dto.author.department,
			initials: dto.author.initials
		},
		submittedAt: formatIsoDate(dto.submitted_at),
		status: dto.status
	};
}
