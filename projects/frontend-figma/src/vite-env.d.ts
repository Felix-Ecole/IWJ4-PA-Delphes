/// <reference types="vite/client" />

interface DelphesRuntimeConfig {
	VITE_GLITCHTIP_DSN?: string;
	VITE_GLITCHTIP_TRACES_SAMPLE_RATE?: string;
	VITE_UMAMI_SCRIPT_URL?: string;
	VITE_UMAMI_WEBSITE_ID?: string;
}

interface Window {
	__DELPHES_CONFIG__?: DelphesRuntimeConfig;
}

interface ImportMetaEnv {
	readonly VITE_API_BASE_URL?: string;
	readonly VITE_GLITCHTIP_DSN?: string;
	readonly VITE_GLITCHTIP_TRACES_SAMPLE_RATE?: string;
	readonly VITE_UMAMI_SCRIPT_URL?: string;
	readonly VITE_UMAMI_WEBSITE_ID?: string;
}

interface ImportMeta {
	readonly env: ImportMetaEnv;
}
