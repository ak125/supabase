# 🔌 Guide de Connexion FileZilla au VPS

## 📋 Informations de Connexion

| Paramètre | Valeur |
|-----------|--------|
| **Protocole** | SFTP (SSH File Transfer Protocol) |
| **Hôte/IP** | 195.154.82.222 |
| **Port** | 22 |
| **Utilisateur** | massdocuser |
| **Mot de passe** | (Utiliser la clé SSH) |
| **Clé SSH** | ~/.ssh/automecanik_key |
| **Dossier principal** | /var/www/html/rack |

## 🔑 Préparation de la Clé SSH

### Option 1 : Utiliser le script automatique (Recommandé)

```bash
# Exécuter le script de configuration de la clé
bash save-ssh-key.sh
```

### Option 2 : Configuration manuelle

La clé SSH a déjà été générée. Vérifiez qu'elle existe :

```bash
ls -la ~/.ssh/automecanik_key
```

Si la clé n'existe pas, exécutez d'abord `save-ssh-key.sh`.

## 🖥️ Configuration dans FileZilla

### Étape 1 : Installer FileZilla (si nécessaire)

**Sur Linux (Ubuntu/Debian) :**
```bash
sudo apt update
sudo apt install filezilla
```

**Note :** Vous travaillez dans un Dev Container. FileZilla avec interface graphique ne fonctionnera pas directement. Voir les alternatives ci-dessous.

### Étape 2 : Configuration du Gestionnaire de Sites

Si vous avez accès à l'interface graphique de FileZilla :

1. Ouvrir FileZilla
2. Aller dans **Fichier** → **Gestionnaire de sites** (ou `Ctrl+S`)
3. Cliquer sur **Nouveau site**
4. Nommer le site : `VPS Automecanik`

**Configuration :**
- **Protocole :** SFTP - SSH File Transfer Protocol
- **Hôte :** 195.154.82.222
- **Port :** 22
- **Type d'authentification :** Fichier de clés
- **Utilisateur :** massdocuser
- **Fichier de clés :** Parcourir vers `~/.ssh/automecanik_key`

5. Cliquer sur **Connexion**

### Étape 3 : Naviguer vers les fichiers

Une fois connecté, naviguez vers :
```
/var/www/html/rack/
```

## 🛠️ Alternatives pour Dev Container

Puisque vous travaillez dans un Dev Container (environnement sans interface graphique), voici les meilleures alternatives :

### Alternative 1 : Utiliser SFTP en ligne de commande

```bash
# Se connecter au serveur via SFTP
sftp -i ~/.ssh/automecanik_key massdocuser@195.154.82.222
```

Une fois connecté, commandes utiles :
```bash
cd /var/www/html/rack/          # Changer de dossier distant
ls                              # Lister les fichiers distants
pwd                             # Afficher le dossier distant actuel
get fichier.jpg                 # Télécharger un fichier
get -r dossier/                 # Télécharger un dossier entier
put fichier.jpg                 # Envoyer un fichier
lcd /chemin/local              # Changer de dossier local
lls                            # Lister les fichiers locaux
bye                            # Quitter
```

### Alternative 2 : Utiliser SCP (Secure Copy)

**Télécharger un fichier :**
```bash
scp -i ~/.ssh/automecanik_key massdocuser@195.154.82.222:/var/www/html/rack/fichier.jpg ./
```

**Télécharger un dossier complet :**
```bash
scp -r -i ~/.ssh/automecanik_key massdocuser@195.154.82.222:/var/www/html/rack/dossier ./
```

**Envoyer un fichier :**
```bash
scp -i ~/.ssh/automecanik_key ./fichier.jpg massdocuser@195.154.82.222:/var/www/html/rack/
```

### Alternative 3 : Utiliser rsync (Recommandé pour synchronisation)

**Synchroniser un dossier distant vers local :**
```bash
rsync -avz -e "ssh -i ~/.ssh/automecanik_key" \
  massdocuser@195.154.82.222:/var/www/html/rack/ \
  ./backup_local/
```

**Options :**
- `-a` : Mode archive (préserve les permissions, dates, etc.)
- `-v` : Mode verbeux (affiche les détails)
- `-z` : Compression pendant le transfert
- `-n` : Mode dry-run (simulation sans modification)

### Alternative 4 : VS Code Remote SSH

VS Code peut se connecter directement au serveur :

1. Installer l'extension **Remote - SSH**
2. Appuyer sur `F1` et taper `Remote-SSH: Connect to Host`
3. Entrer : `massdocuser@195.154.82.222`
4. Sélectionner le fichier de clé : `~/.ssh/automecanik_key`

## ✅ Test de Connexion

Avant d'utiliser FileZilla, testez votre connexion :

```bash
# Test rapide
bash test-vps-connection.sh

# Ou manuellement
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 "echo 'Connexion réussie!'"
```

## 📁 Structure des Dossiers sur le VPS

```
/var/www/html/rack/
├── dossiers/           # Dossiers de documents
├── images/             # Images diverses
├── factures/           # Factures
└── ...
```

## 🔐 Sécurité

- ✅ La clé SSH est protégée par mot de passe : `07910554`
- ✅ Toujours utiliser SFTP (pas FTP classique)
- ✅ Ne jamais partager la clé SSH
- ✅ Vérifier les permissions de la clé : `chmod 600 ~/.ssh/automecanik_key`

## 📊 Commandes Utiles

### Vérifier l'espace disque
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "df -h /var/www/html/rack"
```

### Compter les fichiers
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "find /var/www/html/rack -type f | wc -l"
```

### Lister les 10 plus gros fichiers
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "find /var/www/html/rack -type f -exec ls -lh {} \; | sort -k5 -hr | head -10"
```

## 🆘 Dépannage

### Erreur : Permission denied

```bash
# Vérifier les permissions de la clé
chmod 600 ~/.ssh/automecanik_key
```

### Erreur : Connection refused

```bash
# Vérifier que le serveur est accessible
ping 195.154.82.222

# Vérifier que le port SSH est ouvert
nc -zv 195.154.82.222 22
```

### Clé SSH manquante

```bash
# Régénérer la clé
bash save-ssh-key.sh
```

## 📞 Support

Si vous rencontrez des problèmes :
1. Vérifiez que la clé SSH est correctement configurée
2. Testez la connexion avec `test-vps-connection.sh`
3. Vérifiez les logs : `ssh -vvv -i ~/.ssh/automecanik_key massdocuser@195.154.82.222`

---

**✨ Conseil :** Pour une utilisation régulière dans le Dev Container, privilégiez `rsync` ou `scp` plutôt que FileZilla GUI.
