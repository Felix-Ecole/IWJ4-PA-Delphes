import { describe, it, expect } from 'vitest';
import { getRoleLabel, mapCampaign, mapDossierDetail, mapUser } from '@/api/mappers';

describe('API mappers', () => {
	it('maps API user DTO to view model with localized role label', () => {
		const mapped = mapUser({
			id: 1,
			email: 'admin@delphes.fr',
			name: 'Jean-François Morea',
			initials: 'JM',
			role: 'Super Admin',
			department: 'Administration',
			manager_id: null,
			totp_enabled: true,
			is_active: true,
			created_at: '2025-01-01T00:00:00Z'
		});

		expect(mapped.roleLabel).toBe('Super Administrateur');
		expect(mapped.totpEnabled).toBe(true);
		expect(mapped.avatarBg).toBe('#235CB1');
		expect(getRoleLabel('Manager')).toBe('Manager');
	});

	it('maps API campaign and phases cleanly', () => {
		const mapped = mapCampaign({
			id: 10,
			name: 'Digital Transformation 2025',
			closes_at: '2025-03-31',
			status: 'Open',
			total_budget: 500000,
			allocated_budget: 45000,
			remaining_budget: 455000,
			submissions_count: 2,
			phases: [
				{
					id: 1,
					campaign_id: 10,
					type: 'opening',
					name: 'Opening phase',
					status: 'Active',
					start_date: '2025-01-01',
					end_date: '2025-03-31'
				}
			]
		});

		expect(mapped.title).toBe('Digital Transformation 2025');
		expect(mapped.remainingBudget).toBe(455000);
		expect(mapped.phases).toHaveLength(1);
		expect(mapped.phases[0].startDate).toBe('2025-01-01');
	});

	it('maps dossier detail including attachments and commission decisions', () => {
		const mapped = mapDossierDetail({
			id: 42,
			title: 'Cloud Migration',
			description: 'Move workloads to cloud',
			objectives: ['Save 30%'],
			budget: 45000,
			timeline: 'Q2 2027',
			status: 'Pending',
			submitted_at: '2026-12-15',
			campaign_status: 'Open',
			campaign_active_phase: 'opening',
			author: { id: 2, name: 'Sophie Martin', initials: 'SM', department: 'Technology' },
			campaign: {
				id: 10,
				name: 'Digital Transformation 2025',
				total_budget: 500000,
				remaining_budget: 455000
			},
			attachments: [
				{
					id: 7,
					filename: 'budget.xlsx',
					content_type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
					size_bytes: 2048,
					download_url: '/api/attachments/7/download'
				}
			],
			decisions: [
				{
					id: 3,
					reviewer_id: 5,
					reviewer_name: 'Marie Leclerc',
					decision: null,
					comment: 'Looks promising',
					created_at: '2025-01-20T10:00:00Z'
				}
			]
		});

		expect(mapped.projectTitle).toBe('Cloud Migration');
		expect(mapped.attachments[0].downloadUrl).toBe('/api/attachments/7/download');
		expect(mapped.decisions[0].reviewerName).toBe('Marie Leclerc');
	});
});
