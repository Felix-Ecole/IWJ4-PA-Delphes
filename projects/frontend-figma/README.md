# Frontend Figma Delphes (`projects/frontend-figma`)

Interface alternative issue des maquettes Figma initiales, conservée et réintégrée pour démontrer le découplage complet entre le backend FastAPI unique et plusieurs clients front indépendants.

## Stack technique

- **Vue 3** (Composition API + TypeScript)
- **Pinia** & **Vue Router** (lazy loading et guards RBAC)
- **Tailwind CSS 4** (`@tailwindcss/vite`) & **DaisyUI 5**
- **@unhead/vue** (métadonnées SEO par route)
- **Caddy** (`caddy:alpine`, `file_server` SPA) en production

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

- `src/composables/useApi.ts` : client `fetch` centralisé (Bearer JWT, `FormData` multipart, téléchargement binaire `blob`).
- `src/api/mappers.ts` : traduction stricte entre les contrats JSON du backend et les modèles d'interface.
- `src/stores/` : stores Pinia (`auth`, `campaigns`, `dossiers`, `notifications`) connectés à `/api/*`.
- `src/components/auth/TotpEnrollModal.vue` : enrôlement 2FA par QR code généré localement depuis `otpauth_uri`.
- `src/directives/index.ts` : directives personnalisées (`v-permission`, `v-currency`, `v-status-badge`, `v-click-outside`, `v-focus`).
