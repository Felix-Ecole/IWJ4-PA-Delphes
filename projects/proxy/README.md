# Proxy & Infrastructure (`projects/proxy`)

Gestion du reverse-proxy frontal **Caddy**, des environnements **Dev** (`compose.yml`) et **Production Docker Swarm** (`compose.swarm.yml`), avec **PostgreSQL 18**, **2 services frontends indépendants** (`frontend` sur Nginx et `frontend-figma` sur Caddy) et profils d'observabilité optionnels (**GlitchTip** et **Umami**).

## Organisation

- `Caddyfile` : routage de deux sous-domaines (`{$APP_DOMAIN}` vers `{$FRONTEND_UPSTREAM}:80` et `{$FIGMA_DOMAIN}` vers `{$FIGMA_UPSTREAM}:80`), les deux redirigeant `/api/*` vers le backend unique `backend:8000` (avec `lb_policy cookie`).
- `compose.yml` : stack locale complète (`db` `postgres:18-alpine`, `backend`, `frontend`, `frontend-figma`, `proxy` `caddy:alpine`) et profils optionnels `glitchtip` et `umami`.
- `compose.swarm.yml` : stack **Docker Swarm** (`replicas: 2` sur `backend`, `frontend` et `frontend-figma`, Docker Secrets `*_FILE`, GlitchTip et Umami).
- `example.dev.env` / `example.prod.env` : modèles d'environnement prêts à l'emploi.

## Démarrage local

```bash
cp example.dev.env .env
docker compose up --build -d
docker compose exec backend python -m app.db.seed
```

## Accès aux services en développement

| Service | Adresse | Usage |
| --- | --- | --- |
| **Frontend officiel (Nginx via Caddy)** | `https://app.localhost` | Interface officielle Vue 3 JS + TW4 + DaisyUI 5 (`/api/*` -> `backend:8000`) |
| **Frontend Figma (Caddy via Caddy)** | `https://figma.localhost` | Interface alternative Figma Vue 3 TS + TW4 + DaisyUI 5 (`/api/*` -> `backend:8000`) |
| **GlitchTip (si profil `glitchtip`)** | `http://localhost:8001` | Suivi des erreurs frontend et backend |
| **Umami (si profil `umami`)** | `http://localhost:3001` | Analytique web respectueuse de la vie privée |
