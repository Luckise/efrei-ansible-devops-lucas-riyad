# 📋 Structure des rôles Ansible

## Vue d'ensemble

Ce projet contient **4 rôles Ansible** :

| Rôle | Type | Source | Description |
|------|------|--------|-------------|
| **runtime** | Local | `roles/runtime/` | Installation Python 3 |
| **app** | Local | `roles/app/` | Déploiement Flask + Gunicorn |
| **database** | Local | `roles/database/` | PostgreSQL setup |
| **geerlingguy.nginx** | Galaxy | Galaxy | Reverse Proxy Nginx |

---

## 1. Rôle: runtime

**Objectif:** Installer le runtime Python et les dépendances système.

**Dépendances:** Aucune

**Groupes cibles:** `all` (voir playbook_install.yml)

### Fichiers

```
roles/runtime/
├── defaults/
│   └── main.yml             # Variables par défaut
├── tasks/
│   └── main.yml             # Tâches d'installation
└── meta/
    └── main.yml             # Métadonnées et info
```

### Variables disponibles (`defaults/main.yml`)

```yaml
python_version: "3.12"        # Version Python à installer
python_packages:              # Packages à installer
  - python3
  - python3-pip
  - python3-venv
  - git
  - curl
  - wget
  - build-essential            # Pour compiler les packages C
  - libssl-dev
  - libffi-dev
```

### Tâches exécutées

1. **apt update** — Met à jour le cache des packages
2. **install python packages** — Installe Python 3, pip, venv, etc.
3. **verify python installation** — Vérifie que Python fonctionne
4. **install pip packages** — Upgrade pip, setuptools, wheel
5. **display python version** — Affiche la version installée

### Sortie attendue

```
TASK [runtime : Update apt cache] ***
ok: [devops-dev-1]

TASK [runtime : Install Python and dependencies] ***
changed: [devops-dev-1]

TASK [runtime : Verify Python installation] ***
ok: [devops-dev-1]

TASK [runtime : Display Python version] ***
ok: [devops-dev-1] => {"msg": "Python installed: Python 3.12.0"}
```

---

## 2. Rôle: app

**Objectif:** Déployer l'application Flask avec Gunicorn.

**Dépendances:** `runtime` (défini dans `meta/main.yml`)

**Groupes cibles:** `api`

### Fichiers

```
roles/app/
├── defaults/
│   └── main.yml             # Variables Flask (port, workers, etc.)
├── tasks/
│   └── main.yml             # Tâches de déploiement
├── handlers/
│   └── main.yml             # Handlers (restart service)
├── templates/
│   └── flask_app.service.j2 # Template systemd service
└── meta/
    └── main.yml             # Dépendances (runtime)
```

### Variables disponibles (`defaults/main.yml`)

```yaml
# Application settings
app_name: flask_hello_world           # Nom de l'app
app_user: flask_app                   # User système pour l'app
app_group: flask_app                  # Group système
app_home: /var/www/flask_app          # Répertoire app
app_port: 5000                        # Port Flask
app_workers: 4                        # Nombre workers Gunicorn

# Flask settings
flask_env: production                 # Mode Flask (production/development)
flask_debug: false                    # Debug mode

# Dependencies
app_dependencies:                     # Python packages à installer
  - flask==3.0.0
  - gunicorn==21.2.0
  - python-dotenv==1.0.0
```

### Tâches exécutées

1. **Create Flask application user** — Crée l'utilisateur système `flask_app`
2. **Create application directory** — `/var/www/flask_app`
3. **Create Flask application structure** — venv/, logs/, config/
4. **Create Flask application file** — `app.py` (hello world)
5. **Create requirements.txt** — Liste des dépendances Python
6. **Create Python virtual environment** — `venv/`
7. **Install Python dependencies in virtual environment** — pip install via venv
8. **Create systemd service file for Flask application** — Service unit file
9. **Daemon reload for systemd** — Recharge config systemd
10. **Start and enable Flask application service** — Démarre et active le service
11. **Wait for Flask application to start** — Attend port 5000
12. **Verify Flask application is responding** — Health check `/health`

### Templates utilisés

**`templates/flask_app.service.j2`** — Template systemd service unit

Variables utilisées:
- `{{ app_user }}` → flask_app
- `{{ app_group }}` → flask_app
- `{{ app_home }}` → /var/www/flask_app
- `{{ app_port }}` → 5000
- `{{ app_workers }}` → 4
- `{{ flask_env }}` → production

### Handlers

**`handlers/main.yml`** — Handler pour redémarrer le service

```yaml
- name: restart flask app
  ansible.builtin.systemd_service:
    name: flask_app
    state: restarted
```

Déclenché par la tâche **Create systemd service file**.

### Application Flask créée

**`/var/www/flask_app/app.py`**

```python
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello World from Flask!'

@app.route('/health')
def health():
    return {'status': 'ok'}, 200
```

Démarrée via Gunicorn:
```bash
/var/www/flask_app/venv/bin/gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

### Sortie attendue

```
TASK [app : Create Flask application user] ***
changed: [devops-dev-1] => {"name": "flask_app", "state": "present", ...}

TASK [app : Create Flask application file] ***
changed: [devops-dev-1] => {"dest": "/var/www/flask_app/app.py", ...}

TASK [app : Create Python virtual environment] ***
changed: [devops-dev-1]

TASK [app : Install Python dependencies in virtual environment] ***
changed: [devops-dev-1]

TASK [app : Create systemd service file for Flask application] ***
changed: [devops-dev-1] => {"dest": "/etc/systemd/system/flask_app.service", ...}

TASK [app : Start and enable Flask application service] ***
changed: [devops-dev-1]

TASK [app : Wait for Flask application to start] ***
ok: [devops-dev-1]

TASK [app : Verify Flask application is responding] ***
ok: [devops-dev-1] => {"status": 200}
```

---

## 3. Rôle: database

**Objectif:** Installer et configurer PostgreSQL.

**Dépendances:** Aucune

**Groupes cibles:** `database`

### Fichiers

```
roles/database/
├── defaults/
│   └── main.yml             # Variables PostgreSQL
├── tasks/
│   └── main.yml             # Installation et configuration
└── meta/
    └── main.yml             # Métadonnées
```

### Variables disponibles (`defaults/main.yml`)

```yaml
# PostgreSQL configuration
postgres_version: "15"                # Version PostgreSQL
postgres_port: 5432                   # Port
postgres_user: postgres               # User système PostgreSQL

# Database configuration
db_name: flask_db                     # Nom BDD
db_user: flask_user                   # User BDD
db_password: "{{ vault_db_password | default('defaultpassword123') }}"
```

**Note:** `vault_db_password` provient de `group_vars/devops_dev/vault.yml` (chiffré par Ansible Vault)

### Tâches exécutées

1. **Update apt cache** — Met à jour les packages
2. **Install PostgreSQL and dependencies** — Install postgres, contrib, psycopg2
3. **Start and enable PostgreSQL service** — Démarre et active le service
4. **Wait for PostgreSQL to be ready** — Attend le port 5432
5. **Create PostgreSQL database** — Crée la BDD `flask_db`
6. **Create PostgreSQL user** — Crée l'utilisateur `flask_user`
7. **Grant privileges on database to user** — Donne tous les droits à l'utilisateur
8. **Verify PostgreSQL is running** — Vérifie que le service fonctionne

### Sortie attendue

```
TASK [database : Update apt cache] ***
ok: [devops-dev-1]

TASK [database : Install PostgreSQL and dependencies] ***
changed: [devops-dev-1]

TASK [database : Start and enable PostgreSQL service] ***
changed: [devops-dev-1]

TASK [database : Create PostgreSQL database] ***
changed: [devops-dev-1] => {"db": "flask_db", "state": "present"}

TASK [database : Create PostgreSQL user] ***
changed: [devops-dev-1] => {"name": "flask_user", "state": "present"}

TASK [database : Grant privileges on database to user] ***
changed: [devops-dev-1] => {"privs": "ALL", "state": "present"}
```

---

## 4. Rôle Galaxy: geerlingguy.nginx

**Objectif:** Configurer Nginx en tant que reverse proxy.

**Source:** [GitHub - geerlingguy/ansible-role-nginx](https://github.com/geerlingguy/ansible-role-nginx)

**Version:** 3.2.0

**Groupes cibles:** `nginx`

**Dépendances:** Aucune

### Configuration

Téléchargé par le playbook via:
```bash
ansible-galaxy install -r roles/requirements.yml -p roles/
```

Défini dans `roles/requirements.yml`:
```yaml
- src: geerlingguy.nginx
  version: 3.2.0
```

### Variables utilisées

Les variables de configuration du rôle geerlingguy.nginx sont définies dans `group_vars/all.yml`:

```yaml
nginx_remove_default_vhost: true      # Supprimer vhost par défaut
nginx_worker_processes: "auto"        # Nombre de workers
nginx_worker_connections: 2048        # Max connections par worker
nginx_sendfile: "on"                  # Optimisations
nginx_tcp_nopush: "on"
nginx_tcp_nodelay: "on"
nginx_keepalive_timeout: 5

nginx_vhosts_base:                    # Vhosts de base
  - listen: "8080"
    server_name: "localhost"
    # Status page /nginx_status

nginx_flask_vhost:                    # Vhost pour Flask
  listen: "80"
  server_name: "localhost"
  extra_parameters: |                 # Proxy vers Flask:5000
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        ...
    }

nginx_vhosts: "{{ nginx_vhosts_base + [nginx_flask_vhost] }}"
```

### Tâches du rôle (résumé)

- Install Nginx package
- Configure Nginx (main config)
- Create vhosts
- Enable/start Nginx service

### Configuration résultante

Fichier: `/etc/nginx/sites-available/localhost.conf`

```nginx
server {
    listen 80;
    server_name localhost;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /health {
        proxy_pass http://127.0.0.1:5000/health;
    }
}
```

---

## Ordre d'exécution (dans playbook_install.yml)

```
1. [all] runtime
   └─ Installe Python 3

2. [database] database
   └─ Installe PostgreSQL (dépendance: aucune, mais runtime avant)

3. [api] app
   └─ Déploie Flask (dépendance: runtime)

4. [nginx] geerlingguy.nginx (+ post_tasks)
   └─ Configure Nginx comme reverse proxy
```

**Important:** Le playbook utilise `become: true` sur tous les plays pour les privilèges root.

---

## Dépendances entre rôles

```
    runtime (Python)
    /       \
   /         \
  app       database
  |
  nginx (reverse proxy)
```

- **runtime** → Base, utilisé par `app`
- **app** → Flask application (dépend de runtime)
- **database** → PostgreSQL (indépendant)
- **nginx** → Reverse proxy (indépendant, proxifie `app`)

---

## Tags disponibles

Vous pouvez exécuter des rôles partiellement avec les tags:

```bash
# Exécuter seulement le runtime
ansible-playbook playbook_install.yml --tags "runtime"

# Exécuter app et nginx
ansible-playbook playbook_install.yml --tags "app,nginx"

# Exécuter tout SAUF database
ansible-playbook playbook_install.yml --skip-tags "database"
```

Tags définis:
- `runtime` → role: runtime
- `app` → role: app
- `database` → role: database
- `nginx` → role: geerlingguy.nginx
- `packages` → Installation packages
- `users` → Création utilisateurs
- `service` → Services systemd
- `healthcheck` → Vérifications santé
- `verify` → Vérifications

---

## Idempotence garantie

Tous les rôles respectent l'idempotence:

- ✅ `apt` avec `state: present` → skip si déjà installé
- ✅ `file` avec `state: directory` → skip si existe
- ✅ `user` avec `state: present` → skip si existe
- ✅ `postgresql_db` avec `state: present` → skip si existe
- ✅ `copy` → skip si fichier identique
- ✅ `template` → skip si template identique

**Vérification:**
```bash
# Relancer 2x, la 2e exécution ne change rien
ansible-playbook playbook_install.yml
ansible-playbook playbook_install.yml  # Tout "ok: [...]" pas "changed:"
```

---

Fin de la documentation des rôles.
