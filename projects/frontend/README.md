# Frontend Officiel Delphes (`projects/frontend`)

Interface web officielle en **Vue 3** (Composition API JS), **Pinia**, **Vue Router** avec guards RBAC, **Tailwind CSS 4** (`@tailwindcss/vite`), **DaisyUI 5**, tests **Vitest** et serveur **Nginx** en production.

## Prérequis

- **Node.js** `>= 22`

## Installation et commandes

```bash
npm ci
npm run dev      # Serveur Vite (port 5173, proxy /api -> http://localhost:8000)
npm test         # Tests unitaires Vitest
npm run lint     # Oxlint + ESLint
npm run build    # Bundle de production dans dist/
```

## Fonctionnalités couvertes (100 % API `/api/*`, zéro mock)

- Authentification CWT + double authentification 2FA TOTP (enrôlement, vérification et désactivation).
- Espace collaborateur & manager : tableau de bord campagnes, soumission de dossier avec pièces jointes, suivi de ses demandes (et de l'équipe pour les managers).
- Espace commission : file de revue, liste complète, détail dossier, ajout et historique de commentaires (`/api/dossiers/{id}/comments`), validation et rejet.
- Espace administration : statistiques globales (`/api/admin/stats`), gestion des phases (`/api/campaigns/{id}/phases`), gestion CRUD des comptes (`/admin/users` -> `/api/users`).
- Observabilité optionnelle (`src/utils/telemetry.js`) : `@sentry/vue` (GlitchTip) et injection conditionnelle d'Umami pilotés par `VITE_GLITCHTIP_DSN`, `VITE_UMAMI_SCRIPT_URL` et `VITE_UMAMI_WEBSITE_ID`.
