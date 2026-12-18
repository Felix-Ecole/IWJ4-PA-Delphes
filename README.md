# 🏛️ Delphes (`IWJ4-PA-Delphes`)

Plateforme de gestion d'appels à projets par campagnes, phases et enveloppes budgétaires. Le dépôt adopte une architecture **umbrella repo** avec 4 sous-projets isolés (`backend`, `frontend`, `frontend-figma`, `proxy`) démontrant le découplage complet entre un backend FastAPI unique et deux interfaces Vue 3 indépendantes.

> [!NOTE]
> **Dernière release consolidée :** `v2.1.2` · **Authentification :** jetons **CWT** (COSE HS256) + **2FA TOTP** · **Observabilité :** GlitchTip (tunnel `/api/r`) & Umami (`/_p/*`).

## 📑 Sommaire

- [Architecture et découplage](#architecture-et-découplage)
- [Sous-projets](#sous-projets)
- [Démarrage rapide avec Docker Compose](#démarrage-rapide-avec-docker-compose)
- [Variables d'environnement principales](#variables-denvironnement-principales)
- [Comptes de démonstration](#comptes-de-démonstration)
- [Stratégie de branches et CI](#stratégie-de-branches-et-ci)

---

## Architecture et découplage

```mermaid
flowchart LR
	Client["🌐 Navigateur / Client"]
	Caddy["🛡️ Caddy (:443)\nProxy frontal & TLS"]
	Front1["⚡ Frontend Officiel\nNginx · Vue 3 JS · TW4 / DaisyUI 5"]
	Front2["🎨 Frontend Figma\nCaddy · Vue 3 TS · TW4 / DaisyUI 5"]
	Back["⚙️ API FastAPI + Uvicorn\nbackend:8000"]
	DB[("🗄️ PostgreSQL 18")]
	Glitch["🐞 GlitchTip\n(via tunnel /api/r)"]
	Umami["📊 Umami\n(via /_p/*)"]

	Client -->|"https://delphes.localhost"| Caddy
	Client -->|"https://figma.localhost"| Caddy
	Caddy -->|"/api/* & POST /api/r"| Back
	Caddy -->|"/_p/*"| Umami
	Caddy -->|"/*"| Front1
	Caddy -->|"/*"| Front2
	Back --> DB
	Back -->|"Relais interne"| Glitch
```

Les deux interfaces consomment exactement les mêmes endpoints REST `/api/*`, le même RBAC (`Employee`, `Manager`, `Commission Member`, `Super Admin`), les mêmes règles métier en 3 phases (`opening`, `review`, `closure`) et la même authentification **CWT HS256 + 2FA TOTP**.

---

## Sous-projets

- [⚙️ Backend FastAPI + Tortoise ORM](./projects/backend/README.md)
- [⚡ Frontend officiel Vue 3 JS + Tailwind CSS 4 + DaisyUI 5 + Nginx](./projects/frontend/README.md)
- [🎨 Frontend alternatif Figma Vue 3 TS + Tailwind CSS 4 + DaisyUI 5 + Caddy](./projects/frontend-figma/README.md)
- [🛡️ Proxy Caddy, Docker Compose / Swarm & Observabilité](./projects/proxy/README.md)

---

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

---

## Variables d'environnement principales

| Variable                                                          | Rôle                                                                                                                                                  | Exemple local                                             |
| :---------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------- |
| `APP_DOMAIN`                                                      | Domaine du frontend officiel (Nginx)                                                                                                                  | `delphes.localhost`                                       |
| `FIGMA_DOMAIN`                                                    | Domaine du frontend alternatif Figma (Caddy)                                                                                                          | `figma.localhost`                                         |
| `TLS_CONFIG`                                                      | Configuration TLS Caddy (`tls internal` en dev, vide pour ACME en prod)                                                                               | `tls internal`                                            |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD`             | Accès PostgreSQL 18                                                                                                                                   | `delphes` / `delphes` / `delphes_dev_password`            |
| `PASSWORD_PEPPER_KEY` / `TOTP_ENCRYPTION_KEY` / `CWT_SIGNING_KEY` | 3 clés distinctes de 32 octets (64 chars hex ou `*_FILE` en Swarm) : poivre Argon2id OWASP, chiffrement AEGIS-256 du secret TOTP, signature CWT HS256 | _(64 chars hex)_                                          |
| `CORS_ORIGINS`                                                    | Origines autorisées côté FastAPI (JSON) et liste blanche du tunnel `/api/r`                                                                           | `["https://delphes.localhost","https://figma.localhost"]` |
| `GLITCHTIP_DSN` / `GLITCHTIP_INTERNAL_URL`                        | DSN GlitchTip backend et URL interne de relais pour `POST /api/r`                                                                                     | _(vide)_ / `http://glitchtip:8000`                        |
| `VITE_GLITCHTIP_DSN` / `VITE_FIGMA_GLITCHTIP_DSN`                 | DSN GlitchTip frontend (routés via `/api/r`, inactifs si vides)                                                                                       | _(vide)_                                                  |
| `VITE_UMAMI_SCRIPT_URL` / `VITE_UMAMI_WEBSITE_ID`                 | Analytique Umami same-origin (`/_p/lib.js`, inactive si vide)                                                                                         | _(vide)_                                                  |

---

## Comptes de démonstration

Mot de passe commun en développement (`app/db/seed.py`) : `delphes-dev-password`

| Rôle                | Email                       | Nom                 | Périmètre                                                   |
| :------------------ | :-------------------------- | :------------------ | :---------------------------------------------------------- |
| `Super Admin`       | `admin@delphes.fr`          | Jean-François Morea | Dashboard global, campagnes, phases, dossiers, CRUD comptes |
| `Commission Member` | `commission@delphes.fr`     | Marie Leclerc       | File de revue, commentaires et décisions sur dossiers       |
| `Manager`           | `manager@delphes.fr`        | Marc Lefèvre        | Ses demandes et celles des membres de son équipe            |
| `Employee`          | `sophie.martin@company.com` | Sophie Martin       | Soumission de dossiers, pièces jointes et suivi personnel   |

---

## Stratégie de branches et CI

```mermaid
flowchart LR
	B["backend"] --> M["main\n(consolidation octopus)"]
	F["frontend"] --> M
	FF["frontend-figma"] --> M
	P["proxy"] --> M
	M --> T["Tag signé GPG\nvX.Y.Z"]
	T --> R["Build multi-arch\n& Deploy Swarm"]
```

- `main` : branche d'intégration unique (aucune branche `master`, consolidée par `prepare-release.yml`).
- `backend`, `frontend`, `frontend-figma`, `proxy` : branches isolées par sous-projet, chacune contrôlée par son workflow CI dédié.
