#!/bin/bash

# 📥 Script de téléchargement du code PHP du site Automecanik

echo "📥 Téléchargement du site PHP Automecanik"
echo "=========================================="
echo ""

SSH_KEY="$HOME/.ssh/automecanik_key"
VPS_USER="massdocuser"
VPS_IP="195.154.82.222"
SITE_PATH="/var/www/html"
LOCAL_PATH="./automecanik-site/original"

# Vérifier la connexion
if [ ! -f "$SSH_KEY" ]; then
    echo "❌ Clé SSH non trouvée. Exécutez : bash save-ssh-key.sh"
    exit 1
fi

# Créer le dossier de destination
mkdir -p "$LOCAL_PATH"

echo "📋 Configuration:"
echo "   Source : $VPS_USER@$VPS_IP:$SITE_PATH"
echo "   Destination : $LOCAL_PATH"
echo ""

echo "⚠️  IMPORTANT: Ce script télécharge uniquement le code (pas d'analyse sur le VPS)"
echo "   L'analyse sera faite localement après le téléchargement"
echo ""

# Estimation simplifiée sans commande lourde
echo "⏳ Préparation du téléchargement..."
echo "📊 Exclusions: images (rack/), fichiers média volumineux"
echo ""

read -p "Continuer avec le téléchargement ? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Téléchargement annulé"
    exit 0
fi

echo ""
echo "🔄 Téléchargement en cours..."
echo ""

# Télécharger tout sauf les images (déjà sur Supabase)
rsync -avz --progress \
    --exclude 'rack/' \
    --exclude '*.jpg' \
    --exclude '*.jpeg' \
    --exclude '*.JPG' \
    --exclude '*.JPEG' \
    --exclude '*.png' \
    --exclude '*.PNG' \
    --exclude '*.gif' \
    --exclude '*.GIF' \
    --exclude '*.webp' \
    --exclude '*.svg' \
    -e "ssh -i $SSH_KEY" \
    "$VPS_USER@$VPS_IP:$SITE_PATH/" \
    "$LOCAL_PATH/"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Téléchargement terminé !"
    echo ""
    
    # Créer une archive de sauvegarde
    echo "📦 Création d'une archive de sauvegarde..."
    BACKUP_FILE="$LOCAL_PATH/backup_$(date +%Y%m%d_%H%M%S).tar.gz"
    cd "$LOCAL_PATH" && tar -czf "$BACKUP_FILE" --exclude='*.tar.gz' ./*
    
    echo "✅ Sauvegarde créée: $BACKUP_FILE"
    echo ""
    
    # Statistiques
    echo "📊 Statistiques du code téléchargé:"
    echo "   Fichiers PHP: $(find $LOCAL_PATH -name '*.php' | wc -l)"
    echo "   Fichiers HTML: $(find $LOCAL_PATH -name '*.html' | wc -l)"
    echo "   Fichiers JS: $(find $LOCAL_PATH -name '*.js' | wc -l)"
    echo "   Fichiers CSS: $(find $LOCAL_PATH -name '*.css' | wc -l)"
    echo ""
    
    echo "💡 Prochaines étapes:"
    echo "   1. Analyser le code: grep -r 'mysql_query' $LOCAL_PATH"
    echo "   2. Identifier les fichiers principaux"
    echo "   3. Commencer le refactoring"
else
    echo ""
    echo "❌ Erreur lors du téléchargement"
    exit 1
fi
