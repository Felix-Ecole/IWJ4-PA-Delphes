# Delphes (`IWJ4-PA-Delphes`)

Plateforme interne de gestion d'appels à projets par campagnes, phases et enveloppes budgétaires. Ce dépôt adopte une architecture **umbrella repo** avec 4 sous-projets scopés (`backend`, `frontend`, `frontend-figma`, `proxy`) démontrant le découplage complet entre un backend FastAPI unique et deux interfaces Vue 3 indépendantes.

## Sommaire des projets

- [Backend FastAPI + Tortoise ORM (`projects/backend/README.md`)](./projects/backend/README.md)
- [Frontend officiel Vue 3 JS + Tailwind CSS 4 + DaisyUI 5 + Nginx (`projects/frontend/README.md`)](./projects/frontend/README.md)
- [Frontend alternatif Figma Vue 3 TS + Tailwind CSS 4 + DaisyUI 5 + Caddy (`projects/frontend-figma/README.md`)](./projects/frontend-figma/README.md)
- [Proxy Caddy, Docker Compose / Swarm & Observabilité (`projects/proxy/README.md`)](./projects/proxy/README.md)

## Architecture et découplage front/back

```text
Navigateur / Client
   │
   ├── https://app.localhost   ──▶ Caddy (:443)
   │                                  ├── /api/*  ──▶ FastAPI + Uvicorn (backend:8000) ──▶ PostgreSQL 18
   │                                  └── /*      ──▶ Nginx (frontend:80, Vue 3 JS + TW4 + DaisyUI 5)
   │
   └── https://figma.localhost ──▶ Caddy (:443)
                                      ├── /api/*  ──▶ FastAPI + Uvicorn (backend:8000) ──▶ PostgreSQL 18
                                      └── /*      ──▶ Caddy file_server (frontend-figma:80, Vue 3 TS + TW4 + DaisyUI 5)
```

Les deux clients consomment exactement les mêmes endpoints REST `/api/*`, le même RBAC (`Employee`, `Manager`, `Commission Member`, `Super Admin`), les mêmes règles métier 3 phases (`opening`, `review`, `closure`) et la même authentification JWT HS256 + 2FA TOTP.

## Démarrage rapide avec Docker Compose

```bash
cd projects/proxy
cp example.dev.env .env
docker compose up --build -d
```

Peuplement initial (idempotent) des comptes, campagnes et dossiers de démonstration :

```bash
docker compose exec backend python -m app.db.seed
```

Pour activer l'observabilité optionnelle (GlitchTip et/ou Umami), renseigner `COMPOSE_PROFILES=glitchtip,umami` dans `projects/proxy/.env` :

```bash
docker compose --profile glitchtip --profile umami up --build -d
```

## Variables d'environnement principales

| Variable | Rôle | Exemple local |
| --- | --- | --- |
| `APP_DOMAIN` | Domaine du frontend officiel (Nginx) | `app.localhost` |
| `FIGMA_DOMAIN` | Domaine du frontend alternatif Figma (Caddy) | `figma.localhost` |
| `TLS_CONFIG` | Configuration TLS Caddy (`tls internal` en dev, vide pour ACME en prod) | `tls internal` |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | Accès PostgreSQL 18 | `delphes` / `delphes` / `delphes_dev_password` |
| `PASSWORD_PEPPER_KEY` / `TOTP_ENCRYPTION_KEY` / `CWT_SIGNING_KEY` | 3 clés distinctes de 32 octets (64 chars hex ou `*_FILE` en Swarm) : poivre Argon2id OWASP, chiffrement AEGIS-256 du secret TOTP, signature CWT HS256 | *(64 chars hex)* |
| `CORS_ORIGINS` | Origines autorisées côté FastAPI (JSON) | `["https://app.localhost","https://figma.localhost"]` |
| `GLITCHTIP_DSN` | DSN GlitchTip backend (inactif si vide) | *(vide)* |
| `VITE_GLITCHTIP_DSN` / `VITE_FIGMA_GLITCHTIP_DSN` | DSN GlitchTip frontend (inactif si vide) | *(vide)* |
| `VITE_UMAMI_SCRIPT_URL` / `VITE_UMAMI_WEBSITE_ID` | Analytique Umami conditionnelle (inactive si vide) | *(vide)* |

## Comptes de démonstration seedés (`app/db/seed.py`)

Mot de passe commun en développement : `delphes-dev-password`

| Rôle | Email | Nom | Périmètre |
| --- | --- | --- | --- |
| `Super Admin` | `admin@delphes.fr` | Jean-François Morea | Dashboard global, campagnes, phases, dossiers, CRUD `/admin/users` |
| `Commission Member` | `commission@delphes.fr` | Marie Leclerc | File de revue, commentaires et décisions sur dossiers |
| `Manager` | `manager@delphes.fr` | Marc Lefèvre | Ses demandes et celles des membres de son équipe |
| `Employee` | `sophie.martin@company.com` | Sophie Martin | Soumission de dossiers, pièces jointes et suivi personnel |

## Stratégie de branches et CI

- `main` : branche d'intégration unique (aucune branche `master`).
- `backend`, `frontend`, `frontend-figma`, `proxy` : branches scopées par sous-projet, chacune protégée par son workflow CI dédié sous `.github/workflows/`.
