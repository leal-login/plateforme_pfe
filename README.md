# Plateforme Projets Étudiants — Université de Douala

Application web Django de gestion des projets de fin d'études (PFE).

## Stack technique
- **Backend** : Django 4.x + SQLite
- **Frontend** : Django Templates + Bootstrap 5 + Bootstrap Icons
- **Auth** : Django auth (sessions) + rôles custom
- **Tests** : Django TestCase (17 tests)

## Installation

```bash
# 1. Cloner / extraire le projet
cd plateforme_pfe

# 2. Environnement virtuel
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Dépendances
pip install -r requirements.txt

# 4. Variables d'environnement
cp .env.example .env            # puis éditer si besoin

# 5. Base de données
python manage.py migrate

# 6. Données de test
python manage.py seed_data

# 7. Lancer le serveur
python manage.py runserver
```

Ouvrir : http://127.0.0.1:8000

## Comptes de test

| Rôle       | Identifiant  | Mot de passe |
|------------|-------------|--------------|
| Enseignant | `teacher`   | `password123`|
| Étudiant   | `student1`  | `password123`|
| Admin      | `admin_pfe` | `admin123`   |

## Fonctionnalités implémentées

### Authentification & Rôles (20%)
- Inscription avec choix du rôle (étudiant / enseignant)
- Connexion / Déconnexion sécurisée (sessions Django)
- 3 rôles : Étudiant, Enseignant, Admin
- Décorateurs `@teacher_required` / `@student_required`
- Middleware autorisation par rôle sur toutes les vues sensibles

### Gestion des Projets (40%)
- CRUD complet des projets (enseignants uniquement)
- Liste publique des projets ouverts
- Recherche par titre/description + filtrage par domaine
- Pagination (10 projets/page)
- Page de détail avec statistiques

### Candidatures (30%)
- Postuler à un projet avec lettre de motivation (validée ≥ 50 caractères)
- Prévention des doublons (1 candidature par étudiant/projet)
- Vérification capacité max avant candidature
- Accepter / Refuser les candidatures (enseignant)
- Notification simulée via messages flash Django
- Fermeture automatique du projet si complet

### Dashboard (10%)
- Vue enseignant : liste projets + candidatures en attente + stats
- Vue étudiant : liste candidatures + statuts + stats
- Interface responsive Bootstrap 5

## Architecture

```
plateforme_pfe/
├── config/           # Settings, URLs, WSGI
├── projets/          # App principale
│   ├── models.py     # User, Project, Application
│   ├── views.py      # Toutes les vues
│   ├── forms.py      # Formulaires validés
│   ├── decorators.py # Middleware rôles
│   ├── admin.py      # Interface admin Django
│   ├── urls.py       # Routes
│   ├── templates/    # Templates HTML
│   └── management/commands/seed_data.py
├── tests/            # 17 tests unitaires + intégration
├── static/           # CSS, JS
├── .env              # Variables d'environnement
├── requirements.txt
└── README.md
```

## Lancer les tests

```bash
python manage.py test tests --verbosity=2
```

## API Endpoints principaux

| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/` | Accueil public |
| GET/POST | `/auth/inscription/` | Inscription |
| GET/POST | `/auth/login/` | Connexion |
| GET | `/auth/logout/` | Déconnexion |
| GET | `/dashboard/` | Tableau de bord (auth) |
| GET | `/projets/` | Liste projets (+ recherche) |
| GET | `/projets/<id>/` | Détail projet |
| GET/POST | `/projets/nouveau/` | Créer projet (teacher) |
| GET/POST | `/projets/<id>/modifier/` | Modifier (teacher) |
| POST | `/projets/<id>/supprimer/` | Supprimer (teacher) |
| GET/POST | `/projets/<id>/postuler/` | Postuler (student) |
| GET | `/candidatures/<id>/<accept\|reject>/` | Gérer candidature (teacher) |
