# 🛡️ Proxy & Infrastructure (`projects/proxy`)

Gestion du reverse-proxy frontal **Caddy**, des environnements **Dev** (`compose.yml`) et **Production Docker Swarm** (`compose.swarm.yml`), avec **PostgreSQL 18**, **2 services frontends indépendants** (`frontend` sur Nginx et `frontend-figma` sur Caddy), **Mailpit** SMTP et la pile d'observabilité (**GlitchTip**, **Redis** et **Umami**). GlitchTip exécute le serveur HTTP et le worker dans un seul conteneur.

## 📑 Sommaire

- [Architecture réseau](#architecture-réseau)
- [Organisation](#organisation)
- [Démarrage local](#démarrage-local)
- [Accès aux services en développement](#accès-aux-services-en-développement)

---

## Architecture réseau

```mermaid
flowchart TB
	Caddy["🛡️ Caddy Frontal (:80 / :443)"]
	Front1["⚡ frontend\n(Nginx · dynamic a + lb_policy cookie)"]
	Front2["🎨 frontend-figma\n(Caddy · dynamic a + lb_policy cookie)"]
	Back["⚙️ backend:8000\n(FastAPI · VIP Swarm)"]
	Umami["📊 umami:3000"]
	Glitch["🐞 glitchtip:8000"]
	DB[("🗄️ PostgreSQL 18")]
	Redis[("⚡ Redis")]
	Mail["✉️ Mailpit\n(127.0.0.1:8025 / tunnel SSH)"]

	Caddy -->|"/* (DELPHES_DOMAIN)"| Front1
	Caddy -->|"/* (FIGMA_DOMAIN)"| Front2
	Caddy -->|"/api/* & POST /api/r"| Back
	Caddy -->|"/_p/*"| Umami
	Caddy -->|"UMAMI_DOMAIN"| Umami
	Caddy -->|"GLITCHTIP_DOMAIN"| Glitch
	Back --> DB
	Back -->|"POST /api/r"| Glitch
	Back --> Mail
	Umami --> DB
	Glitch --> DB
	Glitch --> Redis
```

---

## Organisation

- `Caddyfile` : routage des 4 sous-domaines (`{$APP_DOMAIN}`, `{$FIGMA_DOMAIN}`, `{$UMAMI_DOMAIN}`, `{$GLITCHTIP_DOMAIN}`) avec `:80 { abort }` sur tout hôte inconnu. Les 2 frontends utilisent `dynamic a` + `lb_policy cookie` (affinité de session pour les chunks Vite en rolling update), `/api/*` pointe sur `backend:8000` (VIP Swarm), `/_p/*` relaie Umami en same-origin, et la télémétrie GlitchTip frontend passe par le tunnel anti-SSRF `POST /api/r` du backend (pour contourner les bloqueurs de publicité sur `/envelope/?sentry_key=`).
- `compose.yml` : stack de développement local (`db` `postgres:18-alpine` avec `init-observability-dbs.sh`, `backend`, `frontend`, `frontend-figma`, `proxy` `caddy:alpine`, `mailpit` limité à `127.0.0.1:8025`) et profils optionnels `glitchtip` (incluant `redis`) et `umami`.
- `compose.swarm.yml` : stack **Docker Swarm** (9 services avec `restart_policy: condition: any`, `replicas: 2` sur l'applicatif, `healthcheck`, `update_config` + `rollback_config`, `GENERATE_SCHEMAS=false`, Docker Secrets `*_FILE`, configs Swarm versionnées `caddyfile` et `init_obs_dbs`, observabilité complète et Mailpit accessible par tunnel SSH).
- `init-observability-dbs.sh` : initialise idempotemment les rôles et bases PostgreSQL `glitchtip` et `umami` sur un volume vierge (échappement SQL des mots de passe).
- `example.dev.env` / `example.prod.env` : modèles d'environnement sans secret réel.
- Guide détaillé de mise en production : [Guide de déploiement](./DEPLOY.md).

---

## Démarrage local

```bash
cp example.dev.env .env
docker compose up --build -d
docker compose exec backend python -m app.db.seed
```

Pour activer l'observabilité en local, renseigner `COMPOSE_PROFILES=glitchtip,umami` dans `.env` avant de lancer `docker compose up -d`.

---

## Accès aux services en développement

| Service                                 | Adresse locale                | Usage                                                                                   |
| :-------------------------------------- | :---------------------------- | :-------------------------------------------------------------------------------------- |
| **Frontend officiel (Nginx via Caddy)** | `https://delphes.localhost`   | Interface officielle Vue 3 JS + TW4 + DaisyUI 5 (`/api/*` -> `backend:8000`)            |
| **Frontend Figma (Caddy via Caddy)**    | `https://figma.localhost`     | Interface alternative Figma Vue 3 TS + TW4 + DaisyUI 5 (`/api/*` -> `backend:8000`)     |
| **GlitchTip (profil `glitchtip`)**      | `https://glitchtip.localhost` | Suivi des erreurs frontend et backend                                                   |
| **Umami (profil `umami`)**              | `https://umami.localhost`     | Analytique web respectueuse de la vie privée                                            |
| **Mailpit (SMTP)**                      | `http://127.0.0.1:8025`       | Interface de capture des emails (bind localhost uniquement ; en production, tunnel SSH) |
