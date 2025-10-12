# ⚠️ SÉCURITÉ VPS - À LIRE AVANT TOUTE MANIPULATION

## 🚨 RÈGLES IMPORTANTES

### ❌ NE JAMAIS FAIRE SUR LE VPS DE PRODUCTION

1. **Pas d'analyse exhaustive** 
   - Pas de `grep -r` sur tout le filesystem
   - Pas de `find` sans limite de profondeur
   - Pas de comptage massif (`wc -l` sur tous les fichiers)

2. **Pas de commandes lourdes**
   - Pas de `du -sh` sur de gros dossiers
   - Pas d'analyse de code en temps réel
   - Pas de scan de sécurité automatisé

3. **Pas de modifications**
   - Ne jamais modifier les fichiers en production
   - Ne jamais tester du code sur le VPS
   - Ne jamais redémarrer de services

### ✅ CE QUI EST SÛR

1. **Exploration légère**
   ```bash
   # Lister les fichiers à la racine
   ls -lh /var/www/html/*.php
   
   # Voir les dossiers principaux
   ls -lh /var/www/html/
   
   # Trouver un fichier spécifique
   find /var/www/html -maxdepth 2 -name "config.php"
   ```

2. **Téléchargement (rsync)**
   ```bash
   # Télécharger le code pour analyser LOCALEMENT
   bash download-site.sh
   ```

3. **Connexion SFTP simple**
   ```bash
   # Naviguer et télécharger manuellement
   bash connect-sftp.sh
   ```

## 🛠️ WORKFLOW SÉCURISÉ

### Étape 1 : Exploration légère (SAFE)
```bash
# Juste voir la structure sans analyse lourde
bash explore-site-safe.sh
```

### Étape 2 : Téléchargement (SAFE)
```bash
# Récupérer le code pour l'analyser localement
bash download-site.sh
```

### Étape 3 : Analyse locale (SAFE)
```bash
# Analyser le code téléchargé LOCALEMENT
bash analyze-site.sh
```

### Étape 4 : Refactoring local
```bash
# Travailler sur le code dans automecanik-site/refactored/
# Ne JAMAIS toucher à l'original sur le VPS
```

## 📋 Scripts Disponibles

| Script | Sûr ? | Description |
|--------|-------|-------------|
| `explore-site-safe.sh` | ✅ OUI | Exploration légère du VPS |
| `download-site.sh` | ✅ OUI | Télécharge le code |
| `analyze-site.sh` | ✅ OUI | Analyse LOCAL après download |
| `connect-sftp.sh` | ✅ OUI | SFTP interactif |
| ~~`analyze-site.sh (old)`~~ | ❌ NON | ~~Analyse sur VPS (dangereux)~~ |

## 🎯 Principe de Base

> **TOUT CE QUI EST ANALYSE DOIT ÊTRE FAIT LOCALEMENT**
> 
> 1. Télécharger le code
> 2. Analyser localement
> 3. Refactorer localement
> 4. Tester localement
> 5. Déployer seulement quand c'est sûr

## 🚀 Si vous devez quand même accéder au VPS

### Pour consulter un fichier
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "cat /var/www/html/index.php"
```

### Pour voir la config
```bash
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "cat /var/www/html/config.php"
```

### Pour télécharger un fichier spécifique
```bash
./download-from-vps.sh /var/www/html/config.php ./
```

## 💡 En Résumé

- ✅ Exploration légère = OK
- ✅ Téléchargement = OK
- ✅ Analyse locale = OK
- ❌ Analyse sur VPS = DANGER
- ❌ Grep récursif sur VPS = DANGER
- ❌ Modifications sur VPS = DANGER

---

**Toujours se rappeler : Le VPS est en PRODUCTION. Ne rien faire qui pourrait le ralentir ou le crasher.**
