# ⚙️ Backend Delphes (`projects/backend`)

API REST **FastAPI** (Python 3.12 via `uv`) avec **Tortoise ORM**, **PostgreSQL 18** en développement/production, **SQLite en mémoire** pour les tests, contrôle de types statique **basedpyright** et runtime **beartype**, instrumentation **GlitchTip** (`sentry-sdk`) optionnelle avec tunnel anti-SSRF `POST /api/r`, sécurité **pycryptodome** (Argon2id OWASP + poivre, AEGIS-256 AEAD pour les secrets TOTP, TOTP RFC 6238) et jetons **CWT** (RFC 8392, COSE HS256).

## 📑 Sommaire

- [Prérequis](#prérequis)
- [Commandes courantes](#commandes-courantes)
- [Comptes de démonstration](#comptes-de-démonstration)
- [Règles métier, sécurité et observabilité](#règles-métier-sécurité-et-observabilité)

---

## Prérequis

- **Python 3.12** et **uv**

---

## Commandes courantes

```bash
uv sync --group dev
uv run uvicorn app.main:app --reload --port 8000
uv run python -m app.db.seed      # Peuple la base avec les comptes et campagnes de démo
uv run ruff check .               # Linter Python
uv run ruff format --check .      # Vérification du formatage (tabulations)
uv run basedpyright               # Vérification statique stricte (0 erreur attendue)
uv run pytest --cov=app -v        # Suite de tests complète + couverture
```

---

## Comptes de démonstration

Mot de passe commun en développement (`app/db/seed.py`) : `delphes-dev-password`

| Rôle                | Email                       | Périmètre                                               |
| :------------------ | :-------------------------- | :------------------------------------------------------ |
| `Super Admin`       | `admin@delphes.fr`          | Stats globales, campagnes, phases, comptes `/api/users` |
| `Commission Member` | `commission@delphes.fr`     | Instruction des dossiers, commentaires et votes         |
| `Manager`           | `manager@delphes.fr`        | Ses dossiers et ceux des membres de son équipe          |
| `Employee`          | `sophie.martin@company.com` | Dépôt et suivi de ses propres dossiers                  |

---

## Règles métier, sécurité et observabilité

```mermaid
flowchart LR
	Front["Frontend\n(Sentry SDK)"] -->|"POST /api/r\n(enveloppe <= 256 Kio)"| Tunnel["Tunnel FastAPI\nValidation DSN & hôte"]
	Tunnel -->|"Relais asynchrone"| Glitch["GlitchTip\nhttp://glitchtip:8000"]
```

- **3 phases (`opening`, `review`, `closure`) :** dépôt et pièces jointes (`.pdf`, `.docx`, `.xlsx`, <= 10 Mo) uniquement en `opening` ; commentaires et décisions uniquement en `review` ; clôture bloquée (`400`) si `remaining_budget < 0`.
- **Docker Secrets :** `app/core/config.py` lit `DB_PASSWORD_FILE`, `DATABASE_URL_FILE`, `PASSWORD_PEPPER_KEY_FILE`, `TOTP_ENCRYPTION_KEY_FILE` et `CWT_SIGNING_KEY_FILE` (3 clés distinctes de 32 octets, ex. `/run/secrets/*`). Les champs sensibles portent `Field(repr=False)` pour éviter toute fuite dans les stacktraces.
- **Observabilité GlitchTip :** `app/core/observability.py` n'active `sentry-sdk` que lorsque `GLITCHTIP_DSN` est renseigné. Le endpoint `POST /api/r` relaie les enveloppes frontend vers `GLITCHTIP_INTERNAL_URL` après validation stricte anti-SSRF et renvoie `204` en cas de fermeture client (`ClientDisconnect`).
- **Typage :** `basedpyright` valide le code statiquement et `beartype` vérifie les contrats de types runtime sur `app.core` et `app.services`.
- **Image Docker :** build multi-stage basé sur `ghcr.io/astral-sh/uv:alpine` et runtime `alpine:latest` non-root.
