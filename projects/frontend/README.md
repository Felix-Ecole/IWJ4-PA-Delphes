# ⚡ Frontend Officiel Delphes (`projects/frontend`)

Interface web officielle en **Vue 3** (Composition API JS), **Pinia**, **Vue Router** avec guards RBAC, **Tailwind CSS 4** (`@tailwindcss/vite`), **DaisyUI 5** (`light --default`), tests **Vitest** et serveur **Nginx** (`nginx:alpine`) en production.

## 📑 Sommaire

- [Prérequis](#prérequis)
- [Installation et commandes](#installation-et-commandes)
- [Fonctionnalités et observabilité](#fonctionnalités-et-observabilité)

---

## Prérequis

- **Node.js** `>= 22`

---

## Installation et commandes

```bash
npm ci
npm run dev      # Serveur Vite (port 5173, proxy /api -> http://localhost:8000)
npm test         # Tests unitaires Vitest
npm run lint     # Oxlint + ESLint
npm run build    # Bundle de production dans dist/
```

---

## Fonctionnalités et observabilité

- **100 % API `/api/*`, zéro mock :** authentification **CWT** + **2FA TOTP** (enrôlement, vérification et désactivation via modale téléportée sur `body`).
- **Espace collaborateur & manager :** tableau de bord campagnes, soumission de dossier avec pièces jointes, suivi de ses demandes (et de l'équipe pour les managers).
- **Espace commission :** file de revue, liste complète, détail dossier, commentaires (`/api/dossiers/{id}/comments`), validation et rejet (actifs uniquement en phase `review`).
- **Espace administration :** statistiques globales (`/api/admin/stats`), gestion des phases (`/api/campaigns/{id}/phases`), gestion CRUD des comptes (`/admin/users` -> `/api/users`, blocage d'auto-désactivation).
- **Config runtime & cache :** `docker-entrypoint.sh` génère `env-config.js` au démarrage du conteneur ; Nginx active `gzip` et le fallback SPA.
- **Observabilité optionnelle (`src/utils/telemetry.js`) :** `@sentry/vue` (GlitchTip via le tunnel same-origin `/api/r`) et injection conditionnelle d'Umami (`/_p/lib.js` avec `data-host-url`), pilotés par `VITE_GLITCHTIP_DSN`, `VITE_UMAMI_SCRIPT_URL` et `VITE_UMAMI_WEBSITE_ID`.
