import type { App } from 'vue';
import type { Router } from 'vue-router';
import * as Sentry from '@sentry/vue';

export interface TelemetryEnv {
	MODE?: string;
	VITE_GLITCHTIP_DSN?: string;
	VITE_GLITCHTIP_TRACES_SAMPLE_RATE?: string;
	VITE_UMAMI_SCRIPT_URL?: string;
	VITE_UMAMI_WEBSITE_ID?: string;
}

function getRuntimeEnv(env: TelemetryEnv): TelemetryEnv {
	const runtime = typeof window !== 'undefined' ? window.__DELPHES_CONFIG__ || {} : {};
	return { ...env, ...runtime };
}

export function initGlitchtip(app: App, router?: Router, env: TelemetryEnv = import.meta.env): boolean {
	const cfg = getRuntimeEnv(env);
	const dsn = (cfg.VITE_GLITCHTIP_DSN || '').trim();
	if (!dsn) {
		return false;
	}

	const tracesSampleRate = Number(cfg.VITE_GLITCHTIP_TRACES_SAMPLE_RATE || 0);
	// sendDefaultPii est transmis explicitement à false pour garantir l'absence de PII
	const sentryOptions: Parameters<typeof Sentry.init>[0] & { sendDefaultPii: boolean } = {
		app,
		dsn,
		tunnel: '/api/r',
		environment: cfg.MODE || 'production',
		integrations: router ? [Sentry.browserTracingIntegration({ router })] : [],
		tracesSampleRate: Number.isFinite(tracesSampleRate) ? tracesSampleRate : 0,
		sendDefaultPii: false
	};
	Sentry.init(sentryOptions);
	return true;
}

export function initUmami(env: TelemetryEnv = import.meta.env, doc: Document = document): boolean {
	const cfg = getRuntimeEnv(env);
	const scriptUrl = (cfg.VITE_UMAMI_SCRIPT_URL || '').trim();
	const websiteId = (cfg.VITE_UMAMI_WEBSITE_ID || '').trim();
	if (!scriptUrl || !websiteId || !doc.head) {
		return false;
	}

	if (doc.querySelector('script[data-delphes-umami="true"]')) {
		return false;
	}

	const script = doc.createElement('script');
	script.defer = true;
	script.src = scriptUrl;
	script.dataset.websiteId = websiteId;
	script.dataset.delphesUmami = 'true';

	// Compatibilité proxy same-origin : préfixe parent sur data-host-url (ex. /_p/lib.js -> origin/_p)
	try {
		const baseOrigin =
			typeof window !== 'undefined' && window.location?.origin
				? window.location.origin
				: 'http://localhost';
		const url = new URL(scriptUrl, baseOrigin);
		const prefix = url.pathname.replace(/\/[^/]+$/, '');
		if (prefix) {
			script.setAttribute('data-host-url', `${url.origin}${prefix}`);
		}
	} catch {
		// Ignore les URLs malformées sans bloquer l'injection du script
	}

	doc.head.appendChild(script);
	return true;
}
