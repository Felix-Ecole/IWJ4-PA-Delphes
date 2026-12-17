# Frontend Figma Delphes (`projects/frontend-figma`)

Interface alternative issue des maquettes Figma initiales, réintégrée en **Vue 3 TypeScript**, **Tailwind CSS 4** (`@tailwindcss/vite`) et **DaisyUI 5**, servie par **Caddy** (`file_server` SPA) sur le même backend FastAPI afin de démontrer le découplage front/back.

## Prérequis

- **Node.js** `>= 22`

## Installation et commandes

```bash
npm ci
npm run dev       # Serveur Vite (port 5174, proxy /api -> http://localhost:8000)
npm test          # Tests unitaires Vitest
npm run lint      # Oxlint + ESLint (TypeScript + Vue)
npm run build     # Contrôle vue-tsc --noEmit + bundle Vite dans dist/
```

## Architecture applicative

- `src/composables/useApi.ts` : client `fetch` centralisé (Bearer CWT, `FormData` multipart, téléchargement binaire `blob`).
- `src/api/mappers.ts` : traduction stricte entre les contrats JSON du backend et les modèles d'interface.
- `src/stores/` : stores Pinia (`auth`, `campaigns`, `dossiers`, `notifications`) connectés à `/api/*`.
- `src/components/auth/TotpEnrollModal.vue` : enrôlement 2FA par QR code généré localement depuis `otpauth_uri`.
- `src/utils/telemetry.ts` : instrumentation GlitchTip (`@sentry/vue`) et script Umami conditionnels via variables `VITE_*`.
- `src/directives/index.ts` : directives personnalisées (`v-permission`, `v-currency`, `v-status-badge`, `v-click-outside`, `v-focus`).
