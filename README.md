# Delphes (`IWJ4-PA-Delphes`)

Umbrella repository de la plateforme interne **Delphes** (gestion d'appels à projets par campagnes, phases et enveloppes budgétaires).

## Structure cible

- `projects/backend` : API FastAPI + Tortoise ORM + PostgreSQL 18
- `projects/frontend` : interface officielle Vue 3 + Tailwind CSS 4 + DaisyUI 5 (Nginx)
- `projects/frontend-figma` : interface alternative issue des maquettes Figma en Vue 3 TypeScript + Tailwind CSS 4 + DaisyUI 5 (Caddy)
- `projects/proxy` : reverse proxy Caddy, Docker Compose / Swarm et observabilité optionnelle (GlitchTip, Umami)
