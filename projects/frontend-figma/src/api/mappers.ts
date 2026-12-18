import type {
	ApiCampaign,
	ApiDossierDetail,
	ApiDossierListItem,
	ApiUser,
	Campaign,
	Dossier,
	PhaseType,
	User,
	UserRole
} from '@/types';

const ROLE_LABELS: Record<UserRole, string> = {
	Employee: 'Collaborateur',
	Manager: 'Manager',
	'Commission Member': 'Membre de la Commission',
	'Super Admin': 'Super Administrateur'
};

const PHASE_LABELS: Record<PhaseType, string> = {
	opening: 'Ouverture',
	review: 'Instruction',
	closure: 'Clôture'
};

export function getRoleLabel(role: UserRole): string {
	return ROLE_LABELS[role] || role;
}

export function getPhaseLabel(phase: PhaseType | null | undefined): string {
	if (!phase) return '';
	return PHASE_LABELS[phase] || phase;
}

/** Traduit les erreurs métier renvoyées en anglais par le backend en français clair. */
export function translateApiError(rawMessage: string): string {
	const msg = (rawMessage || '').trim();
	const lower = msg.toLowerCase();
	if (lower.includes('decisions and comments are only allowed during the review phase')) {
		return 'Les décisions et commentaires ne sont autorisés que pendant la phase d’instruction.';
	}
	if (lower.includes('campaign is archived') || lower.includes('closure phase')) {
		return 'Cette campagne est clôturée et archivée en lecture seule.';
	}
	if (lower.includes('only allowed during the opening phase') || lower.includes('not open for submissions')) {
		return 'Les dépôts et modifications ne sont autorisés que pendant la phase d’ouverture.';
	}
	if (lower.includes('only one campaign phase can be active')) {
		return 'Une seule phase de campagne peut être active à la fois.';
	}
	if (lower.includes('negative remaining budget')) {
		return 'Impossible de clôturer la campagne avec un solde budgétaire négatif.';
	}
	if (lower.includes('dossier has already been decided')) {
		return 'Une décision a déjà été enregistrée pour ce dossier.';
	}
	if (lower.includes('cannot deactivate your own') || lower.includes('own account')) {
		return 'Vous ne pouvez pas désactiver votre propre compte administrateur.';
	}
	return msg || 'Une erreur est survenue.';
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
		campaignStatus: dto.campaign_status ?? null,
		campaignActivePhase: dto.campaign_active_phase ?? null,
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
		campaignStatus: dto.campaign_status ?? dto.campaign.status ?? null,
		campaignActivePhase: dto.campaign_active_phase ?? dto.campaign.active_phase ?? null,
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
