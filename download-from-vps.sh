#!/bin/bash

# 📥 Script de téléchargement depuis le VPS
# Usage: ./download-from-vps.sh [chemin_distant] [destination_locale]

SSH_KEY="$HOME/.ssh/automecanik_key"
VPS_USER="massdocuser"
VPS_IP="195.154.82.222"
BASE_PATH="/var/www/html/rack"

echo "📥 Téléchargement depuis le VPS Automecanik"
echo "============================================="
echo ""

# Vérifier que la clé existe
if [ ! -f "$SSH_KEY" ]; then
    echo "❌ Clé SSH non trouvée : $SSH_KEY"
    echo "🔧 Exécutez d'abord : bash save-ssh-key.sh"
    exit 1
fi

# Si aucun argument, afficher l'aide
if [ $# -eq 0 ]; then
    echo "📋 Usage :"
    echo "   $0 [chemin_distant] [destination_locale]"
    echo ""
    echo "📝 Exemples :"
    echo "   # Télécharger un fichier spécifique"
    echo "   $0 /var/www/html/rack/10/image.jpg ./images/"
    echo ""
    echo "   # Télécharger un dossier entier"
    echo "   $0 /var/www/html/rack/10/ ./dossier10/"
    echo ""
    echo "   # Télécharger depuis le chemin de base (rack)"
    echo "   $0 10/image.jpg ./images/"
    echo ""
    echo "🔑 Mot de passe de la clé : 07910554"
    echo ""
    
    # Afficher quelques dossiers disponibles
    echo "📁 Dossiers disponibles sur le VPS (aperçu) :"
    ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no "$VPS_USER@$VPS_IP" \
        "ls -1 $BASE_PATH/ 2>/dev/null | head -20" 2>/dev/null || echo "   (Connexion requise pour voir les dossiers)"
    
    exit 0
fi

REMOTE_PATH="$1"
LOCAL_PATH="${2:-.}"  # Destination locale (. par défaut)

# Si le chemin ne commence pas par /, ajouter le BASE_PATH
if [[ ! "$REMOTE_PATH" =~ ^/ ]]; then
    REMOTE_PATH="$BASE_PATH/$REMOTE_PATH"
fi

echo "📍 Source  : $VPS_USER@$VPS_IP:$REMOTE_PATH"
echo "📍 Destination : $LOCAL_PATH"
echo ""
echo "🔑 Mot de passe de la clé : 07910554"
echo ""

# Créer le dossier de destination s'il n'existe pas
mkdir -p "$LOCAL_PATH"

# Télécharger avec scp
echo "⏳ Téléchargement en cours..."
scp -r -i "$SSH_KEY" -o StrictHostKeyChecking=no \
    "$VPS_USER@$VPS_IP:$REMOTE_PATH" "$LOCAL_PATH"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Téléchargement terminé !"
    echo "📁 Fichiers dans : $LOCAL_PATH"
    ls -lh "$LOCAL_PATH" | head -10
else
    echo ""
    echo "❌ Erreur lors du téléchargement"
    exit 1
fi
