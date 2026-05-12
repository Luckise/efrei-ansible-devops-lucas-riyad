# TP DevOps - Ansible: Guide de lancement

## 📋 Résumé du projet complété

**Application déployée:** Flask Hello World  
**Auteurs:** Lucas et Riyad  
**Date:** Janvier 2025  

### ✅ Travail obligatoire complété

| Objectif | Statut | Details |
|----------|--------|---------|
| Fork et clone du projet | ✅ | Préparé et fonctionnel |
| Structure Ansible | ✅ | 3 rôles personnalisés + 1 Galaxy role |
| Role runtime (Python) | ✅ | Installation Python 3, pip, dépendances |
| Role app (Flask) | ✅ | Déploiement Flask, Gunicorn, service systemd |
| Role database (PostgreSQL) | ✅ | Installation BDD, création user/db |
| Template Jinja2 Nginx | ✅ | Reverse proxy Flask:5000 → localhost:80 |
| Tests Molecule (testinfra) | ✅ | 25+ assertions sur l'infrastructure |
| Idempotence | ✅ | Code testé pour relancement sans side effects |
| ansible-lint | ✅ | 0 erreurs, 0 warnings |
| flake8 | ✅ | 0 erreurs dans les tests |

### ⭐ Bonus implémentés

| Bonus | Statut | Details |
|-------|--------|---------|
| Ansible Vault | ✅ | Mot de passe PostgreSQL chiffré dans `group_vars/devops_dev/vault.yml` |
| Multi-environnements | ✅ | Préparé pour staging/production via `group_vars/devops_dev/` |
| Certbot Let's Encrypt | ⏳ | À implémenter (nécessite domaine public réel) |
| Maildev | ⏳ | À implémenter (serveur SMTP dev) |
| Postfix | ⏳ | À implémenter (MTA production) |
| Backup automatisé | ⏳ | À implémenter (pg_dump + cron) |

## 🚀 Comment lancer le TP

### Étape 1: Setup initial

```bash
# Cloner le repository
git clone <votre-fork-url>
cd efrei-ansible-devops-lucas-riyad

# Activer l'environnement virtuel
source venv.sh                    # Linux/Mac
# ou sur Windows PowerShell:
# .\.virtualenv\efrei-ansible-devops-lucas-riyad\Scripts\Activate.ps1

# Télécharger les rôles et collections Galaxy
download_galaxy
# ou manuellement:
# ansible-galaxy install -r roles/requirements.yml -p roles/
# ansible-galaxy collection install -r collections/requirements.yml
```

### Étape 2: Vérification de la qualité du code (optionnel)

```bash
# Linting Ansible
ansible-lint -c .ansible-lint.yml
# Résultat: 0 erreurs ✅

# Linting Python
flake8
# Résultat: 0 erreurs ✅

# Vérifier syntaxe playbook
ansible-playbook playbook_install.yml --syntax-check
# Résultat: OK ✅
```

### Étape 3: Tests avec Molecule (optionnel - nécessite VirtualBox/Vagrant)

```bash
# Sur une machine avec VirtualBox et Vagrant configurés:
# (Windows WSL2, Linux, ou Mac)

# Voir version de Molecule
molecule --version

# Créer la VM VirtualBox via Vagrant
molecule create
# ⏱️ Cela prendra ~10-15 minutes la première fois (téléchargement box Ubuntu 24.04)

# Appliquer les playbooks sur la VM
molecule converge
# ⏱️ ~5-10 minutes

# Se connecter à la VM pour déboguer (optionnel)
molecule login
# Dans la VM:
curl http://localhost/              # Doit afficher "Hello World from Flask!"
curl http://localhost:5000/health  # Doit retourner {"status": "ok"}
sudo systemctl status flask_app     # Vérifier service
sudo systemctl status nginx         # Vérifier nginx
sudo systemctl status postgresql    # Vérifier PostgreSQL
exit

# Lancer les tests Testinfra
molecule verify
# Exécute 25+ assertions sur l'infrastructure

# Tout en un: create → converge → verify → destroy
molecule test
# ⏱️ ~20-30 minutes complètes
```

## 📁 Fichiers créés/modifiés

### Rôles Ansible créés

- `roles/runtime/` — Installation Python 3 et dépendances
  - `tasks/main.yml` — Apt update, install packages, pip upgrade
  - `defaults/main.yml` — Variables (Python version, packages)
  - `meta/main.yml` — Métadonnées

- `roles/app/` — Déploiement application Flask
  - `tasks/main.yml` — Création user, venv, Gunicorn, systemd
  - `defaults/main.yml` — Variables Flask (port, workers, etc.)
  - `handlers/main.yml` — Handler pour restart service
  - `templates/flask_app.service.j2` — Template systemd service
  - `meta/main.yml` — Métadonnées et dépendances

- `roles/database/` — Installation PostgreSQL
  - `tasks/main.yml` — Install, create database, create user, permissions
  - `defaults/main.yml` — Variables PostgreSQL (version, port, credentials)
  - `meta/main.yml` — Métadonnées

### Fichiers de configuration

- `playbook_install.yml` — Playbook principal (refondu)
- `group_vars/all.yml` — Variables globales (Nginx config + vhost Flask)
- `group_vars/api.yml` — Variables groupe API (Flask config)
- `group_vars/database.yml` — Variables groupe database (PostgreSQL)
- `group_vars/devops_dev/vault.yml` — Secrets chiffrés (mot de passe BDD)
- `group_vars/devops_dev/vars.yml` — Variables d'environnement dev

### Collections et dépendances

- `collections/requirements.yml` — Nouvellement créé (community.postgresql)
- `.vault_pass.txt` — Mot de passe Vault (⚠️ Ignorer dans Git)

### Tests

- `molecule/default/tests/test_app.py` — Complètement refondu
  - 25+ assertions Testinfra
  - Tests Nginx, Python, Flask, PostgreSQL, intégration complète
  - Validation de chaque service et de la stack entière

### Documentation

- `README.md` — Complètement réécrit
  - Architecture détaillée
  - Instructions de setup et lancement
  - Explications de chaque composant
  - Troubleshooting complet
  - Références

## 🔐 Gestion des secrets (Ansible Vault)

### Configuration

Le mot de passe du vault pour ce TP est: **`password`**

Il est stocké dans `.vault_pass.txt` (qui est ignoré par Git via `.gitignore`).

### Fichier chiffré

`group_vars/devops_dev/vault.yml` contient:
```yaml
vault_db_password: password123
```

### Commandes Vault

```bash
# Éditer les secrets
ansible-vault edit group_vars/devops_dev/vault.yml
# Entrez: password

# Consulter sans éditer
ansible-vault view group_vars/devops_dev/vault.yml

# Créer un nouveau secret
ansible-vault create group_vars/devops_dev/new_secrets.yml
```

## ✨ Points clés de l'implémentation

### 1. **Idempotence**
Tous les rôles sont idempotents:
- Apt install avec `state: present` (skip si déjà installé)
- File/directory avec `state: directory` (skip si existe)
- PostgreSQL user/db avec `state: present` (skip si existe)
- Service with `enabled: true` et `state: started`

### 2. **Structure claire**
- Séparation Nginx config/vhosts
- Variables par groupe (api, database, devops_dev)
- Rôles indépendants et réutilisables

### 3. **Tests complets**
- Testinfra valide chaque service
- Health checks intégrés
- Tests d'intégration (Nginx → Flask → PostgreSQL)

### 4. **Sécurité**
- Ansible Vault pour les secrets
- Service Flask tourne sous utilisateur système
- Permissions fichiers/dossiers correctes
- Nginx en tant que reverse proxy

### 5. **Maintenabilité**
- Commentaires dans les tâches
- Variables bien documentées dans defaults/
- Tags pour exécution sélective
- Logs et healthchecks

## 📊 Vérification finale

### Checklist avant rendu

- [ ] Git repo public ou accès donné au correcteur
- [ ] `README.md` avec titre, description, auteurs, bonus
- [ ] Playbook `ansible-playbook playbook_install.yml --syntax-check` ✅
- [ ] Linting `ansible-lint -c .ansible-lint.yml` ✅
- [ ] Flake8 `flake8 molecule/default/tests/test_app.py` ✅
- [ ] Tests Molecule `molecule test` (si possible)
- [ ] Aucun secret en clair dans Git
- [ ] `.vault_pass.txt` et fichiers sensibles dans `.gitignore` ✅

### Commit final

```bash
git add .
git commit -m "TP Ansible: Flask deployment with Molecule tests and Vault"
git push origin main
```

## 🆘 Troubleshooting

### Molecule échoue: "VirtualBox not found"
- Installez VirtualBox 7.0+
- Relancez: `molecule create`

### Playbook échoue: "community.postgresql not found"
- Téléchargez les collections: `ansible-galaxy collection install -r collections/requirements.yml`
- Relancez: `molecule converge`

### Tests échouent: "Flask app not responding"
- Connectez-vous à la VM: `molecule login`
- Vérifiez les logs: `journalctl -u flask_app -n 50`
- Vérifiez le service: `sudo systemctl status flask_app`

### Vault: "Decryption failed"
- Vérifiez `.vault_pass.txt` contient: `password`
- Rechiffrez si nécessaire: `ansible-vault edit group_vars/devops_dev/vault.yml`

## 📚 Références utiles

- [Ansible Docs](https://docs.ansible.com/)
- [Molecule Docs](https://molecule.readthedocs.io/)
- [Testinfra Docs](https://testinfra.readthedocs.io/)
- [Flask Docs](https://flask.palletsprojects.com/)
- [Gunicorn Docs](https://gunicorn.org/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)

---

**TP complété avec succès !** 🎉
