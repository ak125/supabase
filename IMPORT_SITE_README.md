# 🚀 Import du Site Automecanik

## 📋 À propos de cette branche

Cette branche `import-site-automecanik` est dédiée à l'importation et la migration du code du site Automecanik depuis le VPS vers ce dépôt GitHub.

## 📁 Structure du projet

```
automecanik-site/
├── frontend/          # Code frontend du site
│   ├── assets/        # CSS, JS, images statiques
│   ├── components/    # Composants réutilisables
│   ├── pages/         # Pages du site
│   └── config/        # Configuration frontend
├── backend/           # Code backend/API
│   ├── api/           # Endpoints API
│   ├── models/        # Modèles de données
│   ├── controllers/   # Contrôleurs
│   └── config/        # Configuration backend
├── database/          # Scripts et migrations DB
│   ├── migrations/    # Migrations Supabase
│   ├── seeds/         # Données de test
│   └── schemas/       # Schémas de tables
└── docs/              # Documentation du projet
```

## 🔄 Étapes d'import

### 1. Connexion au VPS et exploration

```bash
# Se connecter au VPS
./connect-sftp.sh

# Ou explorer la structure
bash explore-structure.sh
```

### 2. Identifier les fichiers du site

```bash
# Lister les fichiers PHP/HTML sur le VPS
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "find /var/www/html/ -name '*.php' -o -name '*.html' | head -50"
```

### 3. Télécharger le code source

```bash
# Télécharger les fichiers du site (à adapter selon la structure)
rsync -avz --progress -e "ssh -i ~/.ssh/automecanik_key" \
  --exclude 'rack/' \
  massdocuser@195.154.82.222:/var/www/html/ \
  ./automecanik-site/
```

### 4. Organiser le code

- Séparer frontend et backend
- Créer la structure de dossiers appropriée
- Configurer les connexions à Supabase

## 🛠️ Technologies actuelles (à identifier)

- [ ] Backend: PHP / Node.js / Python ?
- [ ] Frontend: HTML/CSS/JS / React / Vue ?
- [ ] Base de données: MySQL / PostgreSQL
- [ ] Serveur: Apache / Nginx

## 🎯 Objectifs de migration

1. **Extraction**: Récupérer tout le code source du VPS
2. **Analyse**: Comprendre l'architecture actuelle
3. **Restructuration**: Organiser selon les meilleures pratiques
4. **Migration Supabase**: Adapter les connexions DB vers Supabase
5. **Modernisation**: Optionnel - mise à jour du stack technique

## 📝 Checklist

- [ ] Connexion VPS établie
- [ ] Structure du site explorée
- [ ] Code source téléchargé
- [ ] Frontend isolé
- [ ] Backend isolé
- [ ] Configuration Supabase mise à jour
- [ ] Tests de fonctionnement
- [ ] Documentation créée

## 🔗 Liens utiles

- **VPS IP**: 195.154.82.222
- **Chemin site**: /var/www/html/
- **Chemin images**: /var/www/html/rack/ (déjà migré vers Supabase)
- **Supabase Project**: Utilisez les credentials du fichier `.env`

## 🚦 Prochaines étapes

1. Explorer la structure actuelle du site sur le VPS
2. Identifier les fichiers principaux (index.php, config, etc.)
3. Télécharger le code source
4. Créer la structure de dossiers appropriée
5. Commencer l'organisation du code

## 💡 Commandes rapides

```bash
# Explorer le site sur le VPS
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "ls -la /var/www/html/"

# Trouver les fichiers PHP
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "find /var/www/html/ -name '*.php' -type f"

# Télécharger un fichier spécifique
./download-from-vps.sh /var/www/html/index.php ./

# Télécharger tout le site (sans les images)
rsync -avz --exclude 'rack/' \
  -e "ssh -i ~/.ssh/automecanik_key" \
  massdocuser@195.154.82.222:/var/www/html/ \
  ./automecanik-site/
```

---

**Date de création**: $(date +"%d/%m/%Y")
**Branche**: import-site-automecanik
**Auteur**: ak125
