# Guide de déploiement et d'exploitation (`projects/proxy`)

Ce guide décrit l'installation initiale, la synchronisation des secrets Docker Swarm, le déploiement CI/CD signé GPG (Flux B) et l'exploitation en production sur Docker Swarm.

---

## 1. Prérequis CI/CD (Environnement GitHub `production`)

Dans *Settings -> Environments -> production*, configurer les secrets suivants :

| Secret | Obligatoire | Rôle |
| --- | :---: | --- |
| `SSH_HOST` | Oui | Nom de domaine ou adresse IPv4 du serveur Docker Swarm |
| `SSH_PORT` | Oui | Port SSH du serveur |
| `SSH_USER` | Oui | Utilisateur SSH autorisé à exécuter `docker stack deploy` (ex. `workflow`) |
| `SSH_PRIVATE_KEY` | Oui | Clé privée SSH correspondante (jamais stockée dans le dépôt) |
| `SWARM_DB_PASSWORD` | Optionnel* | Mot de passe PostgreSQL synchronisé en stdin vers `delphes_db_password_v1` |
| `SWARM_PASSWORD_PEPPER_KEY` | Optionnel* | Clé 32 octets (64 hex) synchronisée vers `delphes_password_pepper_key_v1` |
| `SWARM_TOTP_ENCRYPTION_KEY` | Optionnel* | Clé 32 octets (64 hex) synchronisée vers `delphes_totp_encryption_key_v1` |
| `SWARM_CWT_SIGNING_KEY` | Optionnel* | Clé 32 octets (64 hex) synchronisée vers `delphes_cwt_signing_key_v1` |

*\*Si un secret Swarm existe déjà sur le noeud manager, le workflow `release.yml` ne le recrée pas (synchronisation strictement idempotente via stdin SSH, jamais écrite sur disque).*

Les images publiées sur GHCR (`backend`, `frontend`, `frontend-figma`) étant publiques, aucun token de pull supplémentaire n'est nécessaire sur le serveur (`--with-registry-auth` est passé par défaut).

---

## 2. Préparation initiale du serveur (une seule fois)

### 2.1 Pare-feu, DNS, Mailpit et Docker Swarm

- Faire pointer les 4 sous-domaines vers le serveur : `delphes.home.svdv.fr`, `figma.home.svdv.fr`, `umami.home.svdv.fr`, `glitchtip.home.svdv.fr`.
- Ouvrir uniquement `80/tcp`, `443/tcp` et `443/udp` (Caddy gère HTTP/3 et ACME automatiquement ; tout autre domaine est ignoré). Ne jamais exposer `5432` (PostgreSQL) ni `8025` (Mailpit) sur Internet.
- **Durcissement Mailpit `8025/tcp` :** le service `mailpit` publie `8025` en `mode: host` afin de conserver l'accès par tunnel SSH (`ssh -L 8025:127.0.0.1:8025`). Ajouter la règle pare-feu `nftables` (ou `iptables` dans `DOCKER-USER`) bloquant `8025/tcp` hors loopback :

```sh
# Exemple nftables (adapter le nom de table/chaîne selon la configuration hôte)
nft add rule inet filter DOCKER-USER iifname != "lo" tcp dport 8025 drop
```

Preuve attendue depuis une machine externe (doit échouer en refus/timeout) :

```sh
curl --max-time 4 http://<IP_PUBLIQUE>:8025
```

- Activer Docker Swarm :

```sh
docker info --format '{{.Swarm.LocalNodeState}}'
# Si "inactive" :
docker swarm init
```

### 2.2 Créer manuellement les 4 Docker Secrets externes (si non synchronisés par CI)

Le backend utilise un mot de passe PostgreSQL et **3 clés cryptographiques distinctes de 32 octets** (64 caractères hexadécimaux) :

```sh
openssl rand -hex 24 | tr -d '\n' | docker secret create delphes_db_password_v1 -
openssl rand -hex 32 | tr -d '\n' | docker secret create delphes_password_pepper_key_v1 -
openssl rand -hex 32 | tr -d '\n' | docker secret create delphes_totp_encryption_key_v1 -
openssl rand -hex 32 | tr -d '\n' | docker secret create delphes_cwt_signing_key_v1 -
docker secret ls
```

### 2.3 Préparer `~/delphes/.env` et les sondes same-origin

```sh
mkdir -p ~/delphes
```

Copier `projects/proxy/example.prod.env` vers `~/delphes/.env` et remplacer les valeurs `CHANGE_ME_*` (`GLITCHTIP_DB_PASSWORD`, `GLITCHTIP_SECRET_KEY`, `UMAMI_DB_PASSWORD`, `UMAMI_APP_SECRET`).

- Conserver les guillemets simples autour de `CORS_ORIGINS='["https://delphes.home.svdv.fr","https://figma.home.svdv.fr"]'` (nécessaire pour le sourcing POSIX `sh`).
- **Sondes same-origin anti-bloqueurs de publicité :** `Caddyfile` expose `/_p/*` (Umami) et `/_e/*` (GlitchTip avec `header_up Host {$GLITCHTIP_DOMAIN}`) sur les deux domaines frontends. Configurer dans `~/delphes/.env` :
  - `VITE_UMAMI_SCRIPT_URL=/_p/lib.js`
  - `VITE_GLITCHTIP_DSN=https://<cle>@delphes.home.svdv.fr/_e/2`
  - `VITE_FIGMA_GLITCHTIP_DSN=https://<cle>@figma.home.svdv.fr/_e/3`
  - `GLITCHTIP_DSN=https://<cle>@glitchtip.home.svdv.fr/1` (flux serveur interne/externe backend)
- Laisser vides les DSN GlitchTip et IDs Umami lors d'un premier déploiement vierge : les sondes restent inactives tant que ces variables sont vides.
- Le workflow `release.yml` ne modifie jamais `~/delphes/.env` : il le charge puis surcharge `BACKEND_IMAGE`, `FRONTEND_IMAGE`, `FIGMA_IMAGE`, `CADDYFILE_VERSION` et `INIT_OBS_VERSION`.

---

## 3. Déploiement (Flux B signé GPG) et initialisation des données

### 3.1 Consolider `main` puis poser un tag signé GPG

1. Déclencher le workflow manuel **`Prepare Release`** (`prepare-release.yml`, `workflow_dispatch`) sur GitHub Actions pour effectuer l'octopus merge des 4 branches (`backend`, `frontend`, `frontend-figma`, `proxy`) dans `main`.
2. Poser localement le tag annoté signé GPG sur `origin/main` et le pousser (le workflow `release.yml` ne déplace ni n'écrase jamais le tag) :

```sh
git fetch origin
git tag -s v2.0.0 origin/main -m "Release v2.0.0"
git push origin v2.0.0
```

Le workflow `release.yml` construit les images multi-arch (`amd64` + `arm64`), publie les manifests GHCR `:<tag>` et `:latest`, crée la GitHub Release, synchronise les secrets Swarm manquants via stdin SSH, versionne automatiquement les configs Swarm (`CADDYFILE_VERSION`, `INIT_OBS_VERSION`) par empreinte SHA-256, puis déploie la stack Swarm.

### 3.2 Initialiser ou réinitialiser la base de données

En production (`compose.swarm.yml`), `GENERATE_SCHEMAS` est fixé à `"false"` afin d'éviter toute race condition entre les 2 réplicas `backend`. Sur une base vierge, le script `app.db.seed` exécute `Tortoise.generate_schemas(safe=True)` puis peuple les comptes, campagnes, phases, décisions et pièce jointe PDF :

```sh
# Initialisation / mise à jour idempotente
docker exec $(docker ps -q -f name=delphes_backend | head -n1) python -m app.db.seed

# Réinitialisation complète des données de démonstration (purge + re-seed)
docker exec $(docker ps -q -f name=delphes_backend | head -n1) python -m app.db.seed --reset
```

---

## 4. Accès aux services et identifiants par défaut

| Service | URL / Accès | Identifiants par défaut |
| --- | --- | --- |
| **Delphes (Officiel)** | `https://delphes.home.svdv.fr` | Voir tableau des comptes seedés ci-dessous |
| **Delphes (Figma POC)** | `https://figma.home.svdv.fr` | Mêmes comptes (backend unique partagé) |
| **Umami (Analytics)** | `https://umami.home.svdv.fr` | Utilisateur : `admin` / Mot de passe : `umami` *(à changer dès la 1re connexion)* |
| **GlitchTip (Erreurs)** | `https://glitchtip.home.svdv.fr` | Créer le 1er compte administrateur via `/register` à la 1re ouverture *(ou `createsuperuser` dans `delphes_glitchtip`)* |
| **Mailpit (SMTP)** | Tunnel SSH : `ssh -p <PORT> -L 8025:127.0.0.1:8025 <USER>@<HOST>` puis `http://localhost:8025` | Aucun (port `8025` bloqué depuis l'extérieur) |

### Comptes Delphes seedés (`app/db/seed.py`)

Mot de passe commun : `delphes-dev-password`

| Rôle | Email | Périmètre |
| --- | --- | --- |
| `Super Admin` | `admin@delphes.fr` | Dashboard global, campagnes, phases, dossiers, CRUD `/admin/users` |
| `Commission Member` | `commission@delphes.fr` | File d'instruction, commentaires et votes |
| `Manager` | `manager@delphes.fr` | Ses dossiers personnels et ceux des membres de son équipe |
| `Employee` | `sophie.martin@company.com` | Soumission de dossiers, pièces jointes et suivi personnel |

---

## 5. Exploitation, configs versionnées et rollback

- **État des services :** `docker stack services delphes`
- **Configs Swarm versionnées :** `CADDYFILE_VERSION` et `INIT_OBS_VERSION` sont calculés automatiquement par SHA-256 dans `release.yml`, ce qui permet de modifier `Caddyfile` ou `init-observability-dbs.sh` sans erreur d'immutabilité Swarm.
- **Redis (`delphes_redis`) & GlitchTip (`delphes_glitchtip`) :** Redis sert de broker/cache interne ; l'image officielle GlitchTip exécute désormais le serveur HTTP et le worker dans un seul conteneur.
- **Rolling update & Rollback Swarm :** `backend`, `frontend` et `frontend-figma` tournent en 2 réplicas avec `healthcheck`, `update_config` (`parallelism: 1`, `delay: 5s`, `monitor: 20s`, `order: start-first`, `failure_action: rollback`) et `rollback_config` (`parallelism: 1`, `delay: 5s`, `monitor: 15s`, `order: start-first`, `failure_action: pause`). Un redéploiement sans rebuild est aussi disponible via `workflow_dispatch` de `release.yml`.
