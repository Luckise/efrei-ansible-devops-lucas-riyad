# TP DevOps - Ansible: Flask Hello World Application

Projet de déploiement automatisé d'une application **Flask Hello World** utilisant **Ansible**, **Molecule**, et **Vagrant + VirtualBox** dans un contexte DevOps.

## Auteurs

- **Lucas et Riyad**

## Application déployée

**Flask Hello World** - Une simple application web Flask qui :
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

Avant de commencer, assurez-vous d'avoir installé les outils suivants :

| Outil | Version | Commande de vérification |
|-------|---------|--------------------------|
| Python | 3.12+ | `python3 --version` |
| VirtualBox | 7.0+ | `vboxmanage --version` |
| Vagrant | 2.4+ | `vagrant --version` |

### Installation sur Ubuntu/Debian

```bash
# Python 3 et pip
sudo apt-get install python3 python3-pip python3-venv git curl wget

# VirtualBox
sudo apt-get install virtualbox virtualbox-ext-pack

# Vagrant
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install vagrant
```

## Mise en place de l'environnement local

Ce projet utilise un environnement virtuel Python pour isoler les dépendances. Pour l'initialiser :

```bash
# Activer l'environnement virtuel
source venv.sh

# Fonctions disponibles dans le terminal :
# - download_galaxy     : Télécharge les rôles Galaxy
# - rebuild_env         : Recrée l'environnement virtuel
# - deactivate          : Quitte l'environnement virtuel

# Télécharger les rôles Ansible Galaxy
download_galaxy
```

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

## Développement et tests avec Molecule

[Molecule](https://molecule.readthedocs.io/) automatise les tests d'infrastructure en créant une VM Vagrant + VirtualBox éphémère.

### Commandes principales

```bash
# Créer la VM VirtualBox et configuration réseau
molecule create

# Appliquer les playbooks sur la VM (crée la VM si elle n'existe pas)
molecule converge

# Vérifier les tests (Testinfra) sur la VM
molecule verify

# Login SSH dans la VM pour déboguer
molecule login

# Détruire la VM après les tests
molecule destroy

# TOUT EN UNE : create → converge → idempotence → verify → destroy
molecule test
```

### Workflow de développement recommandé

```bash
# 1. Activation
source venv.sh && download_galaxy

# 2. Développement itératif
molecule converge       # Rapide : crée VM + applique playbook une fois

# 3. Tests manuels dans la VM
molecule login
curl http://localhost/              # Doit afficher "Hello World from Flask!"
curl http://localhost:5000/health  # Doit retourner {"status": "ok"}
curl http://localhost:5432/        # PostgreSQL listening
sudo systemctl status flask_app      # Service OK?
exit

# 4. Tests automatisés
molecule verify                     # Lance test_app.py

# 5. Vérifier idempotence complète
molecule test                       # Tout : create → converge → verify → destroy

# 6. Linting avant commit
ansible-lint -c .ansible-lint.yml
flake8 -v
```

## Gestion des secrets avec Ansible Vault

**Ansible Vault** chiffre les données sensibles (mots de passe, clés API, etc.) pour éviter de les commiter en clair.

### Fichiers chiffrés

- `group_vars/devops_dev/vault.yml` — Mot de passe PostgreSQL chiffré

### Mot de passe Vault

Le mot de passe du vault est stocké dans `.vault_pass.txt` (⚠️ **JAMAIS commiter ce fichier**).

Pour ce TP : mot de passe = `password`

### Commandes Vault

```bash
# Créer un nouveau secret
ansible-vault create group_vars/devops_dev/vault.yml

# Éditer un secret existant
ansible-vault edit group_vars/devops_dev/vault.yml

# Consulter un secret (sans l'éditer)
ansible-vault view group_vars/devops_dev/vault.yml

# Rechiffrer avec un nouveau mot de passe
ansible-vault rekey group_vars/devops_dev/vault.yml
```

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

## Qualité du code : Linting

Deux outils vérifient la qualité du code :

```bash
# Linter Ansible playbooks et rôles
ansible-lint -c .ansible-lint.yml

# Linter le code Python (tests Testinfra)
flake8 -v

# Corriger les erreurs flake8 automatiquement (optionnel)
autopep8 --in-place molecule/default/tests/test_app.py
```

**Avant un commit**, assurez-vous :
- ❌ **Aucune erreur ansible-lint** (ou justification `# noqa: RULE_ID`)
- ❌ **Aucune erreur flake8** (ou justification `# noqa: E501` pour longues lignes)

## Déploiement complet

### 1. Setup initial

```bash
# Cloner le repository
git clone https://github.com/your-username/efrei-ansible-devops.git
cd efrei-ansible-devops

# Créer et activer virtualenv
source venv.sh

# Télécharger les rôles Galaxy
download_galaxy
```

### 2. Tests avec Molecule

```bash
# Test rapide (sans destroy)
molecule converge

# Test complet
molecule test
```

### 3. Déploiement sur une vraie VM (optionnel)

```bash
# Sur une machine existante (Ubuntu 24.04)
ansible-playbook -i hosts/hosts_dev -u devops playbook_install.yml
```

## Bonus implémentés

### ✅ Ansible Vault
- Chiffrement des secrets (mot de passe PostgreSQL)
- Fichier : `group_vars/devops_dev/vault.yml`
- Intégration Molecule avec `ANSIBLE_VAULT_PASSWORD_FILE`
- Tests validant l'accès BDD avec credentials du vault

### 🔄 Préparation Multi-environnements
- Structure `group_vars/devops_dev/` prête pour staging/production
- Variables séparation par environnement possible

### ⏳ À implémenter (optionnel)
- Certbot/Let's Encrypt (HTTPS)
- Maildev (SMTP dev)
- Postfix (SMTP production)
- Backup automatisé (pg_dump + tar cron)

## Idempotence

Ce projet respecte le **principe d'idempotence Ansible** :
- Relancer le playbook 10 fois doit avoir le même résultat
- Aucun side effect ni ressource inutilement modifiée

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

## Troubleshooting

### Molecule : VirtualBox/Vagrant erreur

```bash
# Vérifier les outils
vboxmanage --version
vagrant --version

# Recréer la VM
molecule destroy
molecule create

# Sur WSL2 : activer le plugin
vagrant plugin install virtualbox_WSL2
```

### Tests échouent

```bash
# Voir logs détaillés
molecule converge -v

# Se connecter pour déboguer
molecule login
journalctl -xe  # Logs systemd
tail -f /var/www/flask_app/logs/*  # Logs Flask

# Vérifier service
sudo systemctl status flask_app
sudo systemctl status nginx
sudo systemctl status postgresql
```

### Vault : "Decryption failed"

```bash
# Vérifier le fichier de mot de passe
cat .vault_pass.txt
# Doit afficher : password

# Rechiffrer si nécessaire
ansible-vault edit group_vars/devops_dev/vault.yml
# Entrez le mot de passe : password
```

### Flask app ne démarre pas

```bash
# Se connecter à la VM
molecule login

# Vérifier les logs
journalctl -u flask_app -n 50
cat /var/www/flask_app/logs/*.log

# Tester manuellement
cd /var/www/flask_app
source venv/bin/activate
python3 app.py

# Vérifier les permissions
ls -la /var/www/flask_app
sudo chown -R flask_app:flask_app /var/www/flask_app
```

## Commandes utiles

```bash
# Activation
source venv.sh

# Download Galaxy roles
download_galaxy

# Build et test Molecule
molecule converge      # Rapide
molecule verify        # Tests
molecule test          # Complet
molecule login         # Debug
molecule destroy       # Cleanup

# Linting
ansible-lint -c .ansible-lint.yml
flake8

# Vault
ansible-vault create group_vars/devops_dev/vault.yml
ansible-vault edit group_vars/devops_dev/vault.yml
ansible-vault view group_vars/devops_dev/vault.yml

# Git
git add .
git commit -m "TP: Flask deployment with Ansible"
git push origin main
```

## Références

- [Ansible Official Docs](https://docs.ansible.com/)
- [Ansible Best Practices](https://docs.ansible.com/ansible/latest/user_guide/playbooks_best_practices.html)
- [Molecule Testing Framework](https://molecule.readthedocs.io/)
- [Geerlingguy Nginx Role](https://github.com/geerlingguy/ansible-role-nginx)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Gunicorn Application Server](https://gunicorn.org/)
- [PostgreSQL Official Docs](https://www.postgresql.org/docs/)
- [Testinfra Documentation](https://testinfra.readthedocs.io/)

## License

MIT
