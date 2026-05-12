# TP DevOps - Ansible: Flask Hello World Application

## Auteurs

- **Lucas et Riyad**

## Application déployée

**Flask Hello World** - Une application web Flask qui :
- Affiche "Hello World from Flask!" à la racine (`/`)
- Expose un endpoint de santé (`/health`) retournant `{"status": "ok"}`
- Écoute sur le port `5000` (proxié via Nginx sur le port `80`)

### Architecture de la stack

```
┌─────────────────────────────────────────┐
│         Client Browser                  │
│         (curl, browser)                 │
└──────────────────┬──────────────────────┘
                   │ http://localhost:80
                   ▼
┌─────────────────────────────────────────┐
│      Nginx Reverse Proxy                │
│      (Port 80 + 8080 status)            │
└──────────────────┬──────────────────────┘
                   │ proxy_pass :5000
                   ▼
┌─────────────────────────────────────────┐
│   Flask App (Gunicorn)                  │
│   (Port 5000, 4 workers)                │
└──────────────────┬──────────────────────┘
                   │ SQL queries
                   ▼
┌─────────────────────────────────────────┐
│   PostgreSQL Database                   │
│   (Port 5432, Database: flask_db)       │
└─────────────────────────────────────────┘
```

## Prérequis

| Outil | Version | Commande de vérification |
|-------|---------|--------------------------|
| Python | 3.12+ | `python3 --version` |
| VirtualBox | 7.0+ | `vboxmanage --version` |
| Vagrant | 2.4+ | `vagrant --version` |

## Architecture et Structure du projet

### Rôles Ansible créés

| Rôle | Description | Tâches principales |
|------|-------------|-------------------|
| **runtime** | Installation Python 3 | Apt update, Python packages, pip upgrade |
| **app** | Déploiement Flask | User créé, venv, Gunicorn, systemd service |
| **database** | PostgreSQL setup | Install, create database, create user, permissions |
| **geerlingguy.nginx** | Reverse Proxy Nginx | Nginx conf, vhosts, proxy vers Flask:5000 |

### Arborescence du projet

```
efrei-ansible-devops/
├── ansible.cfg                          # Configuration Ansible globale
├── playbook_install.yml                 # Playbook principal (point d'entrée)
├── requirements.txt                     # Dépendances Python (Ansible, Molecule, etc.)
├── requirements.update.txt              # Versions à jour des dépendances
├── .vault_pass.txt                      # ⚠️ Mot de passe Vault (IGNORE in .gitignore)
│
├── hosts/
│   └── hosts_dev                        # Inventaire Molecule (groupes: api, database, nginx)
│
├── group_vars/
│   ├── all.yml                          # Variables globales (Nginx, proxies, etc.)
│   ├── api.yml                          # Variables groupe API (Flask port, workers, etc.)
│   ├── database.yml                     # Variables groupe database (PostgreSQL config)
│   └── devops_dev/
│       ├── vault.yml                    # ⚠️ Secrets chiffrés (mot de passe BDD)
│       └── vars.yml                     # Variables d'environnement development
│
├── collections/
│   └── requirements.yml                 # Collections Ansible Galaxy (community.postgresql)
│
├── roles/
│   ├── runtime/
│   │   ├── defaults/main.yml            # Variables par défaut
│   │   ├── tasks/main.yml               # Tâches d'installation
│   │   └── meta/main.yml                # Métadonnées du rôle
│   │
│   ├── app/
│   │   ├── defaults/main.yml            # Variables Flask par défaut
│   │   ├── tasks/main.yml               # Tâches de déploiement Flask
│   │   ├── handlers/main.yml            # Handlers (restart service)
│   │   ├── templates/flask_app.service.j2  # Template systemd service
│   │   └── meta/main.yml                # Métadonnées
│   │
│   ├── database/
│   │   ├── defaults/main.yml            # Variables PostgreSQL
│   │   ├── tasks/main.yml               # Tâches installation/config BDD
│   │   └── meta/main.yml                # Métadonnées
│   │
│   ├── geerlingguy.nginx/               # Rôle Galaxy (Nginx)
│   │
│   └── requirements.yml                 # Définition des rôles Galaxy
│
├── molecule/
│   └── default/
│       ├── molecule.yml                 # Configuration du scénario Molecule
│       ├── converge.yml                 # Playbook de test (-> playbook_install.yml)
│       └── tests/
│           └── test_app.py              # Tests Testinfra (validation infra)
│
└── venv.sh                              # Script init virtualenv
```



# Tests manuels dans la VM
molecule login
curl http://localhost/              # Doit afficher "Hello World from Flask!"
curl http://localhost:5000/health  # Doit retourner {"status": "ok"}
curl http://localhost:5432/        # PostgreSQL listening
sudo systemctl status flask_app      # Service OK?
exit
```

## Gestion des secrets avec Ansible Vault

**Ansible Vault** chiffre les données sensibles (mots de passe, clés API, etc.) pour éviter de les commiter en clair.

### Fichiers chiffrés

- `group_vars/devops_dev/vault.yml` — Mot de passe PostgreSQL chiffré

### Mot de passe Vault

Le mot de passe du vault est stocké dans `.vault_pass.txt`

Pour ce TP : mot de passe = `password`

### Intégration Molecule

Molecule charge automatiquement le fichier de mot de passe via :
```yaml
env:
  ANSIBLE_VAULT_PASSWORD_FILE: ../../.vault_pass.txt
```

Défini dans `molecule.yml`.

## Variables et configuration

### Variables globales (`group_vars/all.yml`)

```yaml
# Nginx configuration
nginx_remove_default_vhost: true
nginx_worker_processes: "auto"
nginx_vhosts_base:
  - listen: "8080"
    server_name: "localhost"
    # Status page

nginx_flask_vhost:
  listen: "80"
  server_name: "localhost"
  extra_parameters: |
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        ...
    }
```

### Variables d'application (`group_vars/api.yml`)

```yaml
app_name: flask_hello_world
app_user: flask_app
app_home: /var/www/flask_app
app_port: 5000
app_workers: 4
flask_env: production
```

### Variables de base de données (`group_vars/database.yml`)

```yaml
postgres_version: "15"
postgres_port: 5432
db_name: flask_db
db_user: flask_user
db_password: "{{ vault_db_password }}"  # Provient du vault
```

### Variables d'environnement (`group_vars/devops_dev/vars.yml`)

```yaml
environment: development
flask_env: development
flask_debug: false
app_workers: 2
```

## Tests Molecule (Testinfra)

Le fichier `molecule/default/tests/test_app.py` valide automatiquement :

### ✅ Nginx
- Package installé
- Service actif et activé
- Ports 80 et 8080 écoutant
- Configuration valide (`nginx -t`)

### ✅ Python Runtime
- `python3` installé
- Version 3.10+
- `pip` disponible

### ✅ Flask Application
- Utilisateur système `flask_app` créé
- Répertoire `/var/www/flask_app` présent
- Virtual environment Python configuré
- Dépendances Flask/Gunicorn installées
- Service systemd créé et actif
- Écoute sur port 5000
- Répond à `GET /` avec "Hello World"
- Répond à `GET /health` avec `{"status": "ok"}`

### ✅ PostgreSQL
- Package installé
- Service actif et activé
- Port 5432 écoutant
- Base de données `flask_db` créée
- Utilisateur `flask_user` créé avec permissions

### ✅ Intégration complète
- Nginx proxy correctement vers Flask
- Stack entière fonctionnelle (`curl http://localhost/`)


## Bonus implémentés

### ✅ Ansible Vault
- Chiffrement des secrets (mot de passe PostgreSQL)
- Fichier : `group_vars/devops_dev/vault.yml`
- Intégration Molecule avec `ANSIBLE_VAULT_PASSWORD_FILE`
- Tests validant l'accès BDD avec credentials du vault

### 🔄 Préparation Multi-environnements
- Structure `group_vars/devops_dev/` prête pour staging/production
- Variables séparation par environnement possible

## Idempotence
Techniques utilisées :
- `ansible.builtin.apt` avec `state: present` (idempotent)
- `ansible.builtin.file` pour répertoires (idempotent)
- `ansible.builtin.copy` pour fichiers (idempotent)
- `community.postgresql.*` pour BDD (idempotent)
- Tags `:changed_when: false` pour tâches de vérification

**Vérification :**
```bash
molecule test  # Relance converge → idempotence check → destroy
```

