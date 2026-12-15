# Guide de déploiement et d'exploitation (`projects/proxy`)

Ce guide décrit la procédure complète d'installation, de déploiement CI/CD par tag Git (`v*`) et d'accès aux services en production sur Docker Swarm.

---

## 1. Prérequis CI/CD (secrets du dépôt)

Dans *Settings -> Secrets and variables -> Actions*, configurer les 4 secrets suivants :

| Secret | Rôle |
| --- | --- |
| `SSH_HOST` | Nom de domaine ou adresse IPv4 du serveur Docker Swarm |
| `SSH_PORT` | Port SSH du serveur |
| `SSH_USER` | Utilisateur SSH autorisé à exécuter `docker stack deploy` (ex. `workflow`) |
| `SSH_PRIVATE_KEY` | Clé privée SSH correspondante (jamais stockée dans le dépôt) |

Les images publiées sur GHCR (`backend`, `frontend`, `frontend-figma`) étant publiques, aucun token de pull supplémentaire n'est nécessaire sur le serveur.

---

## 2. Préparation initiale du serveur (une seule fois)

### 2.1 Pare-feu, DNS et Docker Swarm

- Faire pointer les 4 sous-domaines vers le serveur : `delphes.home.svdv.fr`, `figma.home.svdv.fr`, `umami.home.svdv.fr`, `glitchtip.home.svdv.fr`.
- Ouvrir uniquement `80/tcp`, `443/tcp` et `443/udp` (Caddy gère HTTP/3 et ACME automatiquement ; tout autre domaine est ignoré). Ne pas exposer `8025` (Mailpit) ni `5432` (PostgreSQL).
- Activer Docker Swarm :

```sh
docker info --format '{{.Swarm.LocalNodeState}}'
# Si "inactive" :
docker swarm init
```

### 2.2 Créer les 4 Docker Secrets externes

Le backend utilise un mot de passe PostgreSQL et **3 clés cryptographiques distinctes de 32 octets** (64 caractères hexadécimaux) :

```sh
openssl rand -hex 24 | tr -d '\n' | docker secret create delphes_db_password_v1 -
openssl rand -hex 32 | tr -d '\n' | docker secret create delphes_password_pepper_key_v1 -
openssl rand -hex 32 | tr -d '\n' | docker secret create delphes_totp_encryption_key_v1 -
openssl rand -hex 32 | tr -d '\n' | docker secret create delphes_cwt_signing_key_v1 -
docker secret ls
```

### 2.3 Préparer `~/delphes/.env`

```sh
mkdir -p ~/delphes
```

Copier `projects/proxy/example.prod.env` vers `~/delphes/.env` et remplacer les valeurs `CHANGE_ME_*` (`GLITCHTIP_DB_PASSWORD`, `GLITCHTIP_SECRET_KEY`, `UMAMI_DB_PASSWORD`, `UMAMI_APP_SECRET`).

- Conserver les guillemets simples autour de `CORS_ORIGINS='["https://delphes.home.svdv.fr","https://figma.home.svdv.fr"]'` (nécessaire pour le sourcing POSIX `sh`).
- Laisser vides les DSN GlitchTip et IDs Umami lors du premier déploiement : les sondes restent inactives tant que ces variables sont vides.
- Le workflow `release.yml` ne modifie jamais `~/delphes/.env` : il le charge puis surcharge `BACKEND_IMAGE`, `FRONTEND_IMAGE` et `FIGMA_IMAGE` avec le tag Git exact (`vX.Y.Z`).

---

## 3. Déploiement et initialisation des données

### 3.1 Déclencher une release

Le workflow `release.yml` build les images multi-arch (`amd64` + `arm64`), publie les manifests GHCR, crée automatiquement l'unique commit de merge `release: vX.Y.Z (run #...)` dans `main`, puis déploie la stack Swarm :

```sh
git tag -a v1.1.0 -m "Release v1.1.0"
git push origin v1.1.0
```

Sur un premier déploiement vierge, les tables PostgreSQL Delphes (`GENERATE_SCHEMAS=true`) ainsi que les rôles et bases dédiés `glitchtip` et `umami` (`init-observability-dbs.sh`) sont créés automatiquement au démarrage.

### 3.2 Peupler les comptes et campagnes de démonstration

```sh
docker exec $(docker ps -q -f name=delphes_backend | head -n1) python -m app.db.seed
```

*(Opération idempotente : relançable sans doublon.)*

---

## 4. Accès aux services et identifiants par défaut

| Service | URL / Accès | Identifiants par défaut |
| --- | --- | --- |
| **Delphes (Officiel)** | `https://delphes.home.svdv.fr` | Voir tableau des comptes seedés ci-dessous |
| **Delphes (Figma POC)** | `https://figma.home.svdv.fr` | Mêmes comptes (backend unique partagé) |
| **Umami (Analytics)** | `https://umami.home.svdv.fr` | Utilisateur : `admin` / Mot de passe : `umami` *(à changer dès la 1re connexion)* |
| **GlitchTip (Erreurs)** | `https://glitchtip.home.svdv.fr` | Créer le 1er compte administrateur via `/register` à la 1re ouverture *(ou `createsuperuser` dans `delphes_glitchtip`)* |
| **Mailpit (SMTP)** | Tunnel SSH : `ssh -p <PORT> -L 8025:127.0.0.1:8025 <USER>@<HOST>` puis `http://localhost:8025` | Aucun (port `8025` fermé sur le pare-feu externe) |

### Comptes Delphes seedés (`app/db/seed.py`)

Mot de passe commun : `delphes-dev-password`

| Rôle | Email | Périmètre |
| --- | --- | --- |
| `Super Admin` | `admin@delphes.fr` | Dashboard global, campagnes, phases, dossiers, CRUD `/admin/users` |
| `Commission Member` | `commission@delphes.fr` | File d'instruction, commentaires et votes |
| `Manager` | `manager@delphes.fr` | Ses dossiers et ceux des membres de son équipe |
| `Employee` | `sophie.martin@company.com` | Soumission de dossiers, pièces jointes et suivi personnel |

---

## 5. Exploitation et rollback

- **État des services :** `docker stack services delphes`
- **Redis (`delphes_redis`) :** broker/cache interne dédié à GlitchTip et `delphes_glitchtip-worker`.
- **Rollback Swarm :** les services `backend`, `frontend` et `frontend-figma` tournent en 2 réplicas avec `order: start-first` et `failure_action: rollback`. Un redéploiement d'un tag existant sans rebuild est disponible via l'action manuelle `workflow_dispatch` de `release.yml`.
