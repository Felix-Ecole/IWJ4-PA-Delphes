# Backend Delphes (`projects/backend`)

API REST **FastAPI** (Python 3.12 via `uv`) avec **Tortoise ORM**, **PostgreSQL 18** en développement/production, **SQLite en mémoire** pour les tests, contrôle de types runtime **beartype**, instrumentation **GlitchTip** (`sentry-sdk`) optionnelle, sécurité **pycryptodome** (Argon2id OWASP + poivre, AEGIS-256 AEAD pour les secrets TOTP, TOTP RFC 6238 maison) et jetons **CWT** (RFC 8392, COSE HS256).

## Prérequis

- **Python 3.12** et **uv**

## Commandes courantes

```bash
uv sync --group dev
uv run uvicorn app.main:app --reload --port 8000
uv run python -m app.db.seed      # Peuple la base avec les comptes et campagnes de démo
uv run ruff check .               # Linter Python
uv run ruff format --check .      # Vérification du formatage (tabulations)
uv run pytest --cov=app -v        # Suite de tests complète + couverture
```

## Comptes de démonstration (`app/db/seed.py`)

Mot de passe commun en développement : `delphes-dev-password`

| Rôle | Email | Périmètre |
| --- | --- | --- |
| `Super Admin` | `admin@delphes.fr` | Stats globales, campagnes, phases, comptes `/api/users` |
| `Commission Member` | `commission@delphes.fr` | Instruction des dossiers, commentaires et votes |
| `Manager` | `manager@delphes.fr` | Ses dossiers et ceux des membres de son équipe |
| `Employee` | `sophie.martin@company.com` | Dépôt et suivi de ses propres dossiers |

## Règles métier, sécurité et observabilité

- **3 phases (`opening`, `review`, `closure`) :** dépôt et pièces jointes (`.pdf`, `.docx`, `.xlsx`, <= 10 Mo) uniquement en `opening` ; commentaires et décisions uniquement en `review` ; clôture bloquée (`400`) si `remaining_budget < 0`.
- **Docker Secrets :** `app/core/config.py` lit `DB_PASSWORD_FILE`, `DATABASE_URL_FILE`, `PASSWORD_PEPPER_KEY_FILE`, `TOTP_ENCRYPTION_KEY_FILE` et `CWT_SIGNING_KEY_FILE` (3 clés distinctes de 32 octets, ex. `/run/secrets/*`).
- **GlitchTip optionnel :** `app/core/observability.py` n'active `sentry-sdk` que lorsque `GLITCHTIP_DSN` est renseigné.
- **Typage runtime :** `beartype` vérifie automatiquement les contrats de types des couches `app.core` et `app.services`.
- **Image Docker :** build multi-stage basé sur `ghcr.io/astral-sh/uv:alpine` et runtime `alpine:latest` non-root.
