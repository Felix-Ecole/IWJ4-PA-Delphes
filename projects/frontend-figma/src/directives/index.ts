import type { App, DirectiveBinding } from 'vue';
import { useAuthStore } from '@/stores/auth';
import type { UserRole } from '@/types';

export const statusBadgeDirective = {
	mounted(el: HTMLElement, binding: DirectiveBinding<string>) {
		applyStatusClass(el, binding.value);
	},
	updated(el: HTMLElement, binding: DirectiveBinding<string>) {
		applyStatusClass(el, binding.value);
	}
};

function applyStatusClass(el: HTMLElement, status: string) {
	const norm = (status || '').toLowerCase().trim();
	el.classList.remove(
		'badge-open',
		'badge-approved',
		'badge-active',
		'badge-closed',
		'badge-pending',
		'badge-warning',
		'badge-done',
		'badge-info',
		'badge-upcoming',
		'badge-rejected',
		'badge-error'
	);
	el.classList.add('badge-status');

	if (['open', 'approved', 'active'].includes(norm)) {
		el.classList.add('badge-open');
	} else if (['closed', 'pending', 'warning'].includes(norm)) {
		el.classList.add('badge-closed');
	} else if (['rejected', 'error'].includes(norm)) {
		el.classList.add('badge-rejected');
	} else {
		el.classList.add('badge-done');
	}
}

export const currencyDirective = {
	mounted(el: HTMLElement, binding: DirectiveBinding<number | string>) {
		formatCurrency(el, binding.value);
	},
	updated(el: HTMLElement, binding: DirectiveBinding<number | string>) {
		formatCurrency(el, binding.value);
	}
};

function formatCurrency(el: HTMLElement, val: number | string) {
	const num = typeof val === 'string' ? parseFloat(val) || 0 : val || 0;
	el.textContent = new Intl.NumberFormat('fr-FR', {
		style: 'currency',
		currency: 'EUR',
		maximumFractionDigits: 0
	}).format(num);
}

interface ClickOutsideElement extends HTMLElement {
	__clickOutsideHandler__?: (event: MouseEvent) => void;
	__clickOutsideTimer__?: ReturnType<typeof setTimeout>;
}

export const clickOutsideDirective = {
	mounted(el: ClickOutsideElement, binding: DirectiveBinding) {
		el.__clickOutsideHandler__ = (event: MouseEvent) => {
			if (!(el === event.target || el.contains(event.target as Node))) {
				binding.value(event);
			}
		};
		// Diffère l'attachement pour éviter que le clic d'ouverture ne referme immédiatement le menu
		el.__clickOutsideTimer__ = setTimeout(() => {
			if (el.__clickOutsideHandler__) {
				document.addEventListener('click', el.__clickOutsideHandler__);
			}
		}, 0);
	},
	unmounted(el: ClickOutsideElement) {
		if (el.__clickOutsideTimer__ !== undefined) {
			clearTimeout(el.__clickOutsideTimer__);
		}
		if (el.__clickOutsideHandler__) {
			document.removeEventListener('click', el.__clickOutsideHandler__);
		}
	}
};

export const focusDirective = {
	mounted(el: HTMLElement) {
		el.focus();
	}
};

function checkPermission(el: HTMLElement, roles: UserRole | UserRole[]) {
	const authStore = useAuthStore();
	const allowed = Array.isArray(roles) ? roles : [roles];
	const userRole = authStore.currentUser?.role;
	if (!userRole || !allowed.includes(userRole)) {
		el.style.display = 'none';
	} else {
		el.style.display = '';
	}
}

export const permissionDirective = {
	mounted(el: HTMLElement, binding: DirectiveBinding<UserRole | UserRole[]>) {
		checkPermission(el, binding.value);
	},
	updated(el: HTMLElement, binding: DirectiveBinding<UserRole | UserRole[]>) {
		checkPermission(el, binding.value);
	}
};

export function registerDirectives(app: App) {
	app.directive('status-badge', statusBadgeDirective);
	app.directive('currency', currencyDirective);
	app.directive('click-outside', clickOutsideDirective);
	app.directive('focus', focusDirective);
	app.directive('permission', permissionDirective);
}
