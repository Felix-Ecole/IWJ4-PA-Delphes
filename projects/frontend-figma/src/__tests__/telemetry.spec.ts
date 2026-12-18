import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { App } from 'vue';
import type { Router } from 'vue-router';
import * as Sentry from '@sentry/vue';
import { initGlitchtip, initUmami } from '@/utils/telemetry';

vi.mock('@sentry/vue', () => ({
	init: vi.fn(),
	browserTracingIntegration: vi.fn(() => ({ name: 'BrowserTracing' }))
}));

describe('telemetry (frontend-figma)', () => {
	beforeEach(() => {
		vi.clearAllMocks();
		document.head.innerHTML = '';
		delete window.__DELPHES_CONFIG__;
	});

	it('does not initialize GlitchTip when VITE_GLITCHTIP_DSN is empty', () => {
		const res = initGlitchtip({} as App, {} as Router, { VITE_GLITCHTIP_DSN: '' });
		expect(res).toBe(false);
		expect(Sentry.init).not.toHaveBeenCalled();
	});

	it('initializes GlitchTip when VITE_GLITCHTIP_DSN is set', () => {
		const app = {} as App;
		const router = {} as Router;
		const res = initGlitchtip(app, router, {
			VITE_GLITCHTIP_DSN: 'https://key@glitchtip.example.com/2',
			VITE_GLITCHTIP_TRACES_SAMPLE_RATE: '0.1',
			MODE: 'production'
		});

		expect(res).toBe(true);
		expect(Sentry.init).toHaveBeenCalledWith(
			expect.objectContaining({
				app,
				dsn: 'https://key@glitchtip.example.com/2',
				tunnel: '/api/r',
				environment: 'production',
				tracesSampleRate: 0.1,
				sendDefaultPii: false
			})
		);
	});

	it('injects Umami script once only when both variables are provided', () => {
		expect(initUmami({ VITE_UMAMI_SCRIPT_URL: '', VITE_UMAMI_WEBSITE_ID: '' }, document)).toBe(false);
		expect(document.head.querySelectorAll('script').length).toBe(0);

		expect(
			initUmami(
				{
					VITE_UMAMI_SCRIPT_URL: 'https://analytics.example.com/script.js',
					VITE_UMAMI_WEBSITE_ID: 'figma-site-id'
				},
				document
			)
		).toBe(true);

		const scripts = document.head.querySelectorAll('script[data-delphes-umami="true"]');
		expect(scripts.length).toBe(1);
		expect(scripts[0].getAttribute('src')).toBe('https://analytics.example.com/script.js');

		expect(
			initUmami(
				{
					VITE_UMAMI_SCRIPT_URL: 'https://analytics.example.com/script.js',
					VITE_UMAMI_WEBSITE_ID: 'figma-site-id'
				},
				document
			)
		).toBe(false);
		expect(document.head.querySelectorAll('script[data-delphes-umami="true"]').length).toBe(1);
	});

	it('prefers window.__DELPHES_CONFIG__ runtime values over build-time env', () => {
		window.__DELPHES_CONFIG__ = {
			VITE_GLITCHTIP_DSN: 'https://runtime@glitchtip.home.svdv.fr/2',
			VITE_UMAMI_SCRIPT_URL: 'https://umami.home.svdv.fr/script.js',
			VITE_UMAMI_WEBSITE_ID: 'runtime-figma-site'
		};
		expect(initGlitchtip({} as App, {} as Router, { VITE_GLITCHTIP_DSN: '' })).toBe(true);
		expect(initUmami({ VITE_UMAMI_SCRIPT_URL: '', VITE_UMAMI_WEBSITE_ID: '' }, document)).toBe(true);
	});

	it('sets data-host-url when VITE_UMAMI_SCRIPT_URL uses a same-origin path prefix', () => {
		expect(
			initUmami(
				{
					VITE_UMAMI_SCRIPT_URL: '/_p/lib.js',
					VITE_UMAMI_WEBSITE_ID: 'figma-proxy-site'
				},
				document
			)
		).toBe(true);

		const script = document.head.querySelector('script[data-delphes-umami="true"]');
		expect(script?.getAttribute('src')).toBe('/_p/lib.js');
		expect(script?.getAttribute('data-host-url')).toBe(`${window.location.origin}/_p`);
	});
});
