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
	Sentry.init({
		app,
		dsn,
		environment: cfg.MODE || 'production',
		integrations: router ? [Sentry.browserTracingIntegration({ router })] : [],
		tracesSampleRate: Number.isFinite(tracesSampleRate) ? tracesSampleRate : 0
	});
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
	doc.head.appendChild(script);
	return true;
}
