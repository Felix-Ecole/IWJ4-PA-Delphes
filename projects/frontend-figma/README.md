# 🎨 Frontend Figma Delphes (`projects/frontend-figma`)

Interface alternative issue des maquettes Figma initiales, réintégrée en **Vue 3 TypeScript**, **Tailwind CSS 4** (`@tailwindcss/vite`) et **DaisyUI 5**, servie par **Caddy** (`caddy:alpine`, `file_server` SPA) sur le même backend FastAPI afin de démontrer le découplage front/back.

## 📑 Sommaire

- [Prérequis](#prérequis)
- [Installation et commandes](#installation-et-commandes)
- [Architecture applicative](#architecture-applicative)

---

## Prérequis

- **Node.js** `>= 22`

---

## Installation et commandes

```bash
npm ci
npm run dev       # Serveur Vite (port 5174, proxy /api -> http://localhost:8000)
npm test          # Tests unitaires Vitest
npm run lint      # Oxlint + ESLint (TypeScript + Vue)
npm run build     # Contrôle vue-tsc --noEmit + bundle Vite dans dist/
```

---

## Architecture applicative

- **100 % API `/api/*`, zéro mock :** authentification **CWT** + **2FA TOTP** par QR code (`qrcode`) et désactivation par mot de passe.
- `src/composables/useApi.ts` : client `fetch` centralisé (Bearer CWT, `FormData` multipart, téléchargement binaire `blob`).
- `src/api/mappers.ts` : traduction stricte entre les contrats JSON du backend et les modèles d'interface en français (dont `translateApiError`).
- `src/stores/` : stores Pinia (`auth`, `campaigns`, `dossiers`, `notifications`) connectés à `/api/*`.
- `src/components/auth/TotpEnrollModal.vue` : enrôlement 2FA par QR code généré localement depuis `otpauth_uri` + désactivation.
- `src/utils/telemetry.ts` : instrumentation GlitchTip (`@sentry/vue` via le tunnel same-origin `/api/r`, `sendDefaultPii: false`) et script Umami (`/_p/lib.js` avec `data-host-url`), pilotés par `VITE_*` via `env-config.js` runtime.
- `src/directives/index.ts` : directives personnalisées (`v-permission`, `v-currency`, `v-status-badge`, `v-click-outside`, `v-focus`).
- **Route `/design-system` :** protégée par `meta: { requiresAuth: true }`.
