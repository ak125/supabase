# 🚀 Connexion Rapide au VPS - Guide Simple

## ✅ Votre Situation
- ✅ Migration terminée : **2,582,207 fichiers images** migrés vers Supabase
- ✅ Connexion SSH fonctionnelle au VPS
- ✅ Accès en lecture aux fichiers du VPS

## 🔌 Se Connecter au VPS

### Informations de connexion
- **Serveur :** 195.154.82.222
- **Utilisateur :** massdocuser
- **Dossier :** /var/www/html/rack
- **Clé SSH :** ~/.ssh/automecanik_key
- **Mot de passe clé :** 07910554

### Méthode 1 : Connexion SFTP Interactive (Recommandé)

```bash
./connect-sftp.sh
```

Une fois connecté, utilisez :
- `cd /var/www/html/rack/` - Aller au dossier
- `ls` - Lister les fichiers
- `get fichier.jpg` - Télécharger un fichier
- `get -r dossier/` - Télécharger un dossier complet
- `bye` - Quitter

### Méthode 2 : Télécharger des fichiers spécifiques

```bash
# Télécharger un fichier
./download-from-vps.sh 10/image.jpg ./local/

# Télécharger un dossier complet
./download-from-vps.sh 10/ ./dossier10/

# Voir l'aide
./download-from-vps.sh
```

### Méthode 3 : Commandes directes

**Lister les dossiers :**
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "ls -la /var/www/html/rack/ | head -20"
```

**Compter les fichiers dans un dossier :**
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "find /var/www/html/rack/10/ -type f | wc -l"
```

**Télécharger avec rsync (pour backup) :**
```bash
rsync -avz -e "ssh -i ~/.ssh/automecanik_key" \
  massdocuser@195.154.82.222:/var/www/html/rack/10/ \
  ./backup_local/
```

## 🛠️ Scripts Disponibles

| Script | Description | Usage |
|--------|-------------|-------|
| `connect-sftp.sh` | Connexion SFTP interactive | `./connect-sftp.sh` |
| `download-from-vps.sh` | Télécharger fichiers/dossiers | `./download-from-vps.sh [source] [dest]` |
| `test-vps-connection.sh` | Tester la connexion | `./test-vps-connection.sh` |
| `explore-structure.sh` | Explorer la structure | `./explore-structure.sh` |

## 📊 Statistiques VPS

**Fichiers totaux :** 2,582,207 images
**Chemin principal :** /var/www/html/rack/
**Statut migration :** ✅ Terminée

## 💡 Cas d'Usage Courants

### Vérifier un fichier spécifique existe
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "ls -lh /var/www/html/rack/10/fichier.jpg"
```

### Comparer un fichier local avec celui du VPS
```bash
# Télécharger le fichier
./download-from-vps.sh 10/fichier.jpg ./temp/
# Comparer
diff ./temp/fichier.jpg ./local/fichier.jpg
```

### Créer un backup d'un dossier
```bash
rsync -avz --progress -e "ssh -i ~/.ssh/automecanik_key" \
  massdocuser@195.154.82.222:/var/www/html/rack/10/ \
  ./backup/dossier10/
```

## 🔐 Sécurité

- ✅ Connexion sécurisée via SSH/SFTP
- ✅ Clé SSH protégée par mot de passe
- ✅ Pas besoin d'upload (migration terminée)
- ✅ Accès en lecture recommandé

## ⚡ Commandes Rapides

```bash
# Test connexion
bash test-vps-connection.sh

# Connexion SFTP
./connect-sftp.sh

# Explorer structure
bash explore-structure.sh

# Télécharger un dossier
./download-from-vps.sh 10/ ./backup/
```

## 🆘 En cas de problème

**Clé SSH manquante :**
```bash
bash save-ssh-key.sh
```

**Tester la connexion :**
```bash
bash test-vps-connection.sh
```

**Vérifier les permissions :**
```bash
chmod 600 ~/.ssh/automecanik_key
```

---

**Note :** Vous êtes dans un Dev Container, donc pas d'interface graphique FileZilla. 
Les commandes en ligne de commande sont plus adaptées à votre environnement.
