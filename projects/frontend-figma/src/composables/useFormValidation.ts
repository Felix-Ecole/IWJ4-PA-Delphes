import { reactive, watch } from 'vue';

export type ValidationRule<T = any> = (val: T) => string | null;

export function useFormValidation<T extends Record<string, any>>(initialValues: T) {
	const form = reactive<T>({ ...initialValues }) as T;
	const errors = reactive<Record<string, string>>({});
	const touched = reactive<Record<string, boolean>>({});

	const rules: Record<string, ValidationRule[]> = {};

	// Revalide automatiquement un champ déjà en erreur dès que l'utilisateur corrige sa saisie
	watch(
		() => ({ ...form }),
		() => {
			for (const field of Object.keys(errors)) {
				if (errors[field] && rules[field]) {
					validateField(field);
				}
			}
		},
		{ deep: true }
	);

	const setRules = (fieldRules: Record<string, ValidationRule[]>) => {
		Object.assign(rules, fieldRules);
	};

	const validateField = (field: string): boolean => {
		touched[field] = true;
		const fieldRules = rules[field];
		if (!fieldRules || fieldRules.length === 0) {
			delete errors[field];
			return true;
		}

		const value = form[field];
		for (const rule of fieldRules) {
			const errorMsg = rule(value);
			if (errorMsg) {
				errors[field] = errorMsg;
				return false;
			}
		}

		delete errors[field];
		return true;
	};

	const validateAll = (): boolean => {
		let isValid = true;
		for (const field of Object.keys(rules)) {
			const fieldValid = validateField(field);
			if (!fieldValid) {
				isValid = false;
			}
		}
		return isValid;
	};

	const reset = (newValues?: Partial<T>) => {
		Object.assign(form, initialValues, newValues || {});
		for (const k of Object.keys(errors)) delete errors[k];
		for (const k of Object.keys(touched)) delete touched[k];
	};

	return {
		form,
		errors,
		touched,
		setRules,
		validateField,
		validateAll,
		reset
	};
}

// Règles communes réutilisables
export const required = (message = 'Ce champ est obligatoire'): ValidationRule => {
	return (val: any) => {
		if (val === null || val === undefined || val === '') return message;
		if (Array.isArray(val) && val.length === 0) return message;
		return null;
	};
};

export const isEmail = (message = 'Veuillez saisir une adresse email valide'): ValidationRule => {
	return (val: string) => {
		if (!val) return null;
		const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
		return emailRegex.test(val) ? null : message;
	};
};

export const minNumber = (min: number, message?: string): ValidationRule => {
	return (val: number | string) => {
		const num = Number(val);
		if (isNaN(num) || num < min) {
			return message || `La valeur doit être au moins égale à ${min}`;
		}
		return null;
	};
};
