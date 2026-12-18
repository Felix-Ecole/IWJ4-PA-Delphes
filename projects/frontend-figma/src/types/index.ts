export type UserRole = 'Employee' | 'Manager' | 'Commission Member' | 'Super Admin';

export type CampaignStatus = 'Open' | 'Closed' | 'Done';
export type PhaseType = 'opening' | 'review' | 'closure';
export type PhaseStatus = 'Active' | 'Upcoming' | 'Completed';
export type DossierStatus = 'Pending' | 'Approved' | 'Rejected';

export interface ApiUser {
	id: number;
	email: string;
	name: string;
	initials: string;
	role: UserRole;
	department: string;
	manager_id: number | null;
	totp_enabled: boolean;
	is_active: boolean;
	created_at: string;
}

export interface ApiCampaignPhase {
	id: number;
	campaign_id: number;
	type: PhaseType;
	name: string;
	status: PhaseStatus;
	start_date: string | null;
	end_date: string | null;
}

export interface ApiCampaign {
	id: number;
	name: string;
	closes_at: string;
	status: CampaignStatus;
	total_budget: number;
	allocated_budget: number;
	remaining_budget: number;
	submissions_count: number;
	phases: ApiCampaignPhase[];
}

export interface ApiAttachment {
	id: number;
	filename: string;
	content_type: string;
	size_bytes: number;
	download_url: string;
}

export interface ApiDecision {
	id: number;
	reviewer_id: number;
	reviewer_name: string;
	decision: DossierStatus | null;
	comment: string;
	created_at: string;
}

export interface ApiAuthorSummary {
	id: number;
	name: string;
	initials: string;
	department: string;
}

export interface ApiDossierListItem {
	id: number;
	title: string;
	budget: number;
	timeline: string | null;
	status: DossierStatus;
	submitted_at: string;
	campaign_id: number;
	campaign_name: string;
	campaign_status?: CampaignStatus | null;
	campaign_active_phase?: PhaseType | null;
	author: ApiAuthorSummary;
}

export interface ApiDossierDetail {
	id: number;
	title: string;
	description: string;
	objectives: string[];
	budget: number;
	timeline: string | null;
	status: DossierStatus;
	submitted_at: string;
	campaign_status?: CampaignStatus | null;
	campaign_active_phase?: PhaseType | null;
	campaign: {
		id: number;
		name: string;
		total_budget: number;
		remaining_budget: number;
		status?: CampaignStatus | null;
		active_phase?: PhaseType | null;
	};
	author: ApiAuthorSummary;
	attachments: ApiAttachment[];
	decisions: ApiDecision[];
}

export interface ApiAdminStats {
	total_submissions: number;
	approved_count: number;
	rejected_count: number;
	pending_count: number;
	acceptance_rate: number;
	total_budget: number;
	campaigns: ApiCampaign[];
	pending_dossiers: ApiDossierListItem[];
}

export interface ApiLoginResponse {
	requires_totp: boolean;
	challenge_token?: string | null;
	access_token?: string | null;
	token_type?: string | null;
	user?: ApiUser | null;
}

export interface ApiTotpSetupResponse {
	secret: string;
	otpauth_uri: string;
}

export interface User {
	id: number;
	name: string;
	email: string;
	role: UserRole;
	roleLabel: string;
	department: string;
	initials: string;
	managerId: number | null;
	totpEnabled: boolean;
	isActive: boolean;
	avatarBg?: string;
}

export interface CampaignPhase {
	id: number;
	name: string;
	type: PhaseType;
	status: PhaseStatus;
	startDate: string;
	endDate: string;
}

export interface Campaign {
	id: number;
	title: string;
	budgetEnvelope: number;
	allocatedBudget: number;
	remainingBudget: number;
	closesAt: string;
	submissionsCount: number;
	status: CampaignStatus;
	phases: CampaignPhase[];
}

export interface AttachmentFile {
	id: string | number;
	name: string;
	size: number;
	type: string;
	downloadUrl?: string;
	rawFile?: File;
}

export interface DossierDecision {
	id: number;
	reviewerId: number;
	reviewerName: string;
	decision: DossierStatus | null;
	comment: string;
	createdAt: string;
}

export interface Dossier {
	id: number;
	campaignId: number;
	campaignTitle: string;
	campaignStatus?: CampaignStatus | null;
	campaignActivePhase?: PhaseType | null;
	campaignTotalBudget?: number;
	campaignRemainingBudget?: number;
	projectTitle: string;
	description: string;
	strategicObjectives: string[];
	estimatedBudget: number;
	timeline: string;
	attachments: AttachmentFile[];
	decisions: DossierDecision[];
	submittedBy: {
		id: number;
		name: string;
		department: string;
		initials: string;
	};
	submittedAt: string;
	status: DossierStatus;
}

export interface NotificationItem {
	id: string;
	title: string;
	message: string;
	date: string;
	read: boolean;
}
