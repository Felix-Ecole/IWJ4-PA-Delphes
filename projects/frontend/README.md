# Plateforme de gestion de demandes de projets internes

> ⚠️ **Work in Progress** — Il s'agit d'un prototype frontend. L'API backend n'est pas encore implémentée. Les données sont actuellement mockées.

## À propos

Application web permettant aux employés d'une entreprise de soumettre des demandes de projets internes via des formulaires dynamiques, dans des fenêtres de temps définies. Une commission interne examine les dossiers soumis et statue sur leur approbation ou refus. L'application gère des rôles distincts et intègre un cycle de vie en 3 phases (ouverture, fermeture, clôture).

## Rôles

- **Employé** — soumet des demandes de projets
- **Manager** — suit les demandes de son équipe
- **Membre commission** — examine et vote sur les dossiers
- **Super Admin** — gère les campagnes, les phases et les utilisateurs

## Stack technique

- Vue 3 (Composition API)
- Vue Router avec lazy loading
- Pinia (gestion d'état)
- TailwindCSS v4 + DaisyUI
- Vite

## Installation

```sh
npm install
```

### Développement

```sh
npm run dev
```

Ouvrir [http://localhost:5173](http://localhost:5173)

### Build

```sh
npm run build
```

### Lint

```sh
npm run lint
```

## Screenshots

### Login
![Login](Screenshots/Screenshot%20login.png)

### Dashboard employé
![Dashboard](Screenshots/Screenshot%20dashboard.png)

### Nouvelle demande
![New Request](Screenshots/Screenshot%20request.png)

### Dashboard admin
![Admin Dashboard](Screenshots/Screenshot%20admin.png)

### Examen d'un dossier (Commission)
![Commission](Screenshots/Screenshot%20commision.png)

## Pages

| Route | Description |
|-------|-------------|
| `/login` | Authentification |
| `/dashboard` | Dashboard employé avec les campagnes actives |
| `/new-request` | Formulaire de soumission multi-étapes (4 steps) |
| `/my-requests` | Mes demandes avec statuts |
| `/admin` | Vue d'ensemble admin avec statistiques |
| `/admin/dossiers` | Gestion de tous les dossiers |
| `/admin/phases` | Gestion des phases de campagne |
| `/commission` | File d'attente de révision commission |
| `/commission/dossiers` | Tous les dossiers (vue commission) |
| `/commission/dossiers/:id` | Détail d'un dossier avec approbation/refus |

## Structure du projet

src/
├── components/
│ ├── layout/ # AppSidebar, AppTopbar
│ └── ui/ # AppButton, AppBadge, AppInput, AppCard
├── composables/ # useAuth, useApi
├── stores/ # auth store (Pinia)
├── views/
│ ├── auth/ # Login
│ ├── employee/ # Dashboard, NewRequest, MyRequests, Confirmation
│ ├── admin/ # AdminDashboard, AllDossiers, PhaseManagement
│ └── commission/ # CommissionView, DossierDetail, ApprovedView
└── router/ # Vue Router with lazy loading


## Fonctionnalités Vue.js implémentées

- ✅ Composition API dans tous les composants
- ✅ 6 composants réutilisables (AppSidebar, AppTopbar, AppButton, AppBadge, AppInput, AppCard) — voir note ci-dessous
- ✅ Props + Emits (événement logout sur AppSidebar)
- ✅ defineModel (AppInput)
- ✅ Store Pinia (useAuthStore)
- ✅ Vue Router avec lazy loading et route dynamique (`/dossiers/:id`)
- ✅ Validation de formulaire avec messages d'erreur (Login, NewRequest)
- ✅ Computed properties (filteredDossiers, reviewData, initials)
- ✅ Composables personnalisés (useAuth, useApi)

> **Note sur les composants** : Le sujet demande 8 composants minimum. Nous en avons actuellement 6, volontairement limités à ce stade du projet. Chaque composant créé répond à un besoin fonctionnel précis et réel dans l'application — nous avons préféré éviter de créer des composants artificiels juste pour atteindre le quota. Les 2 composants manquants (AppModal avec slots nommés, AppTable réutilisable) seront ajoutés lors de l'intégration des fonctionnalités avancées prévues (gestion des utilisateurs, exports).

## Limites et améliorations prévues

- Backend API non encore implémenté (Python/Robyn) — en cours de développement
- Données actuellement mockées, à remplacer par de vrais appels API via le composable `useApi`
- Authentification réelle à implémenter côté serveur
- Upload de fichiers à connecter à l'API
- Déploiement Docker prévu
- Objectif 8 composants à atteindre lors des prochains sprints