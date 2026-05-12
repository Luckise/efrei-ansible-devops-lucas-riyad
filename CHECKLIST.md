# ✅ Checklist de rendu TP DevOps - Ansible

## 📝 Informations du projet

| Item | Value |
|------|-------|
| **Titre** | TP DevOps - Ansible: Flask Hello World Application |
| **Application** | Flask simple (Hello World + health endpoint) |
| **Auteurs** | Lucas et Riyad |
| **URL Repository** | À fournir (votre fork GitLab/Github) |
| **Date de rendu** | À compléter |

---

## ✅ Travail obligatoire - Checklist

### Setup et structure
- [x] Fork du projet de base sur GitLab/Github personnel
- [x] Clone et configuration locale réussie
- [x] Environnement virtuel Python fonctionnel
- [x] Rôles Galaxy téléchargés (`download_galaxy`)

### Rôles Ansible
- [x] **runtime** — Installation Python 3 et dépendances
  - [x] `roles/runtime/tasks/main.yml`
  - [x] `roles/runtime/defaults/main.yml`
  - [x] `roles/runtime/meta/main.yml`

- [x] **app** — Déploiement application Flask
  - [x] `roles/app/tasks/main.yml` (12 tâches)
  - [x] `roles/app/defaults/main.yml` (variables)
  - [x] `roles/app/handlers/main.yml` (handlers)
  - [x] `roles/app/templates/flask_app.service.j2` (systemd)
  - [x] `roles/app/meta/main.yml` (dépendances)

- [x] **database** — Installation PostgreSQL
  - [x] `roles/database/tasks/main.yml` (8 tâches)
  - [x] `roles/database/defaults/main.yml` (variables)
  - [x] `roles/database/meta/main.yml`

- [x] **Rôle Galaxy** — geerlingguy.nginx
  - [x] Téléchargé et configuré
  - [x] Version 3.2.0

### Playbooks et configuration
- [x] `playbook_install.yml` — Playbook principal refactorisé
  - [x] Play 1: runtime sur tous les hôtes
  - [x] Play 2: database sur groupe "database"
  - [x] Play 3: app sur groupe "api"
  - [x] Play 4: nginx sur groupe "nginx"

- [x] `group_vars/all.yml` — Variables globales
  - [x] Configuration Nginx complète
  - [x] Vhost Flask

- [x] `group_vars/api.yml` — Variables API
  - [x] Configuration Flask (port, workers, etc.)

- [x] `group_vars/database.yml` — Variables BDD
  - [x] Configuration PostgreSQL

- [x] `group_vars/devops_dev/vars.yml` — Variables environnement
  - [x] Configuration spécifique dev

### Application Flask
- [x] Application Flask créée
  - [x] Route `/` retourne "Hello World from Flask!"
  - [x] Route `/health` retourne `{"status": "ok"}`
  - [x] Écoute sur port 5000
  - [x] Lancée via Gunicorn

### Tests Molecule
- [x] Tests Testinfra créés/refactorisés (`molecule/default/tests/test_app.py`)
  - [x] 5+ tests Nginx
  - [x] 3+ tests Python runtime
  - [x] 7+ tests application Flask
  - [x] 5+ tests PostgreSQL
  - [x] 3+ tests intégration complète
  - **Total: 25+ assertions**

### Qualité du code
- [x] **ansible-lint** — 0 erreurs ✅
  ```bash
  $ ansible-lint -c .ansible-lint.yml
  # Pas de sortie = OK ✅
  ```

- [x] **flake8** — 0 erreurs ✅
  ```bash
  $ flake8 molecule/default/tests/test_app.py
  # Pas de sortie = OK ✅
  ```

- [x] **Syntaxe playbook** — Vérifiée ✅
  ```bash
  $ ansible-playbook playbook_install.yml --syntax-check
  # OK ✅
  ```

### Idempotence
- [x] Code idempotent (peut être relancé plusieurs fois)
  - [x] Apt packages avec `state: present`
  - [x] Files/directories avec conditions
  - [x] Services avec `state: started` et `enabled: true`
  - [x] Database users/dbs avec `state: present`

### Documentation
- [x] `README.md` complet
  - [x] Titre et description du projet
  - [x] Noms des auteurs (Lucas et Riyad)
  - [x] Description de l'application
  - [x] Instructions setup et lancement
  - [x] Architecture de la stack
  - [x] Structure du projet
  - [x] Commandes Molecule
  - [x] Gestion Vault
  - [x] Troubleshooting complet
  - [x] Références

- [x] `IMPLEMENTATION_NOTES.md` — Guide d'exécution

- [x] `ROLES_DOCUMENTATION.md` — Documentation détaillée des rôles

---

## ⭐ Bonus - Checklist

### ✅ Ansible Vault (chiffrement secrets)
- [x] Fichier vault créé: `group_vars/devops_dev/vault.yml`
- [x] Mot de passe vault: `password`
- [x] Fichier `.vault_pass.txt` créé
- [x] `.vault_pass.txt` dans `.gitignore` ✅
- [x] Intégration Molecule: `ANSIBLE_VAULT_PASSWORD_FILE` configuré
- [x] Variable `vault_db_password` utilisée dans les rôles

### 🔄 Multi-environnements (préparation)
- [x] Structure créée: `group_vars/devops_dev/`
- [x] Possibilité d'ajouter `group_vars/devops_prod/` pour production
- [x] Variables séparation par environnement possible

### ⏳ À implémenter (optionnel)
- [ ] Certbot / Let's Encrypt (nécessite domaine réel)
- [ ] Maildev (serveur SMTP dev)
- [ ] Postfix (serveur SMTP production)
- [ ] Backup automatisé (pg_dump + cron)

---

## 🔒 Sécurité et bonnes pratiques

- [x] Aucun secret en clair dans Git
- [x] `.vault_pass.txt` ignoré par `.gitignore`
- [x] Mots de passe de BDD chiffrés avec Vault
- [x] Service Flask tourne sous utilisateur système `flask_app`
- [x] Permissions fichiers/dossiers correctes
- [x] Nginx en reverse proxy (best practice)
- [x] Idempotence garantie

---

## 📂 Structure finale du projet

```
efrei-ansible-devops-lucas-riyad/
├── README.md                                    # ✅ Documentation complète
├── IMPLEMENTATION_NOTES.md                      # ✅ Guide d'exécution
├── ROLES_DOCUMENTATION.md                       # ✅ Doc détaillée rôles
├── ansible.cfg                                  # Configuration Ansible
├── playbook_install.yml                         # ✅ Playbook principal
├── requirements.txt                             # Dépendances Python
├── requirements.update.txt                      # Versions à jour
├── .gitignore                                   # Inclut *.vault_pass*.txt
├── .vault_pass.txt                              # ⚠️ Mot de passe vault
│
├── hosts/
│   └── hosts_dev                                # ✅ Inventaire Molecule
│
├── group_vars/
│   ├── all.yml                                  # ✅ Variables globales
│   ├── api.yml                                  # ✅ Variables API
│   ├── database.yml                             # ✅ Variables BDD
│   └── devops_dev/
│       ├── vars.yml                             # ✅ Variables env dev
│       └── vault.yml                            # ✅ Secrets chiffrés
│
├── collections/
│   └── requirements.yml                         # ✅ Collections Galaxy
│
├── roles/
│   ├── runtime/                                 # ✅ CRÉÉ - Python runtime
│   │   ├── defaults/main.yml
│   │   ├── tasks/main.yml
│   │   └── meta/main.yml
│   │
│   ├── app/                                     # ✅ CRÉÉ - Flask app
│   │   ├── defaults/main.yml
│   │   ├── tasks/main.yml
│   │   ├── handlers/main.yml
│   │   ├── templates/flask_app.service.j2
│   │   └── meta/main.yml
│   │
│   ├── database/                                # ✅ CRÉÉ - PostgreSQL
│   │   ├── defaults/main.yml
│   │   ├── tasks/main.yml
│   │   └── meta/main.yml
│   │
│   ├── geerlingguy.nginx/                       # ✅ Galaxy role
│   │   └── (fichiers du rôle)
│   │
│   └── requirements.yml                         # ✅ Rôles Galaxy
│
├── molecule/
│   └── default/
│       ├── molecule.yml                         # ✅ Config Molecule
│       ├── converge.yml                         # Playbook test
│       └── tests/
│           └── test_app.py                      # ✅ Tests Testinfra
│
└── venv.sh                                      # Script init virtualenv
```

---

## 🚀 Commandes pour lancer le TP

### Setup initial
```bash
source venv.sh
download_galaxy
ansible-galaxy collection install -r collections/requirements.yml
```

### Vérification qualité
```bash
ansible-lint -c .ansible-lint.yml          # ✅ 0 errors
flake8 molecule/default/tests/test_app.py  # ✅ 0 errors
ansible-playbook playbook_install.yml --syntax-check  # ✅ OK
```

### Tests Molecule (optionnel - nécessite VirtualBox/Vagrant)
```bash
molecule create    # Créer VM
molecule converge  # Appliquer playbook
molecule verify    # Lancer tests
molecule test      # Tout en un
```

---

## 📋 Points clés validés

✅ **Structure Ansible** — 4 rôles bien organisés (3 locaux + 1 Galaxy)

✅ **Application Flask** — Hello World avec health check

✅ **Tests complets** — 25+ assertions Testinfra couvrant chaque service

✅ **Qualité code** — ansible-lint 0 erreurs, flake8 0 erreurs

✅ **Idempotence** — Code peut être relancé sans modification

✅ **Secrets** — Ansible Vault pour mots de passe BDD

✅ **Documentation** — README complet, 2 fichiers de documentation supplémentaires

✅ **Bonnes pratiques** — Reverse proxy, service systemd, utilisateurs système, permissions correctes

---

## 🎯 Prêt pour rendu

- [ ] Vérifier URL repository GitLab/Github
- [ ] S'assurer que le repository est public ou accès donné au correcteur
- [ ] Vérifier historique Git avec commits réguliers
- [ ] Lancer une dernière vérification: `ansible-lint` + `flake8`
- [ ] Vérifier syntaxe playbook
- [ ] Tester avec Molecule si possible (ou relancer localement sur une vraie VM)

---

## 📞 Support et Troubleshooting

Voir `README.md` section **Troubleshooting** pour les erreurs courantes.

---

**TP DevOps - Ansible COMPLÉTÉ** ✅

Date: Janvier 2025  
Auteurs: Lucas et Riyad
