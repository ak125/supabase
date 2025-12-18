#!/bin/bash

# 👀 Script d'exploration LÉGÈRE du VPS (SAFE - pas d'analyse lourde)
# Juste pour voir la structure sans risquer de crasher le serveur

echo "👀 Exploration légère du VPS Automecanik"
echo "========================================="
echo ""
echo "⚠️  MODE SAFE: Commandes légères uniquement, pas d'analyse exhaustive"
echo ""

SSH_KEY="$HOME/.ssh/automecanik_key"
VPS_USER="massdocuser"
VPS_IP="195.154.82.222"
SITE_PATH="/var/www/html"

# Vérifier la connexion
if [ ! -f "$SSH_KEY" ]; then
    echo "❌ Clé SSH non trouvée. Exécutez : bash save-ssh-key.sh"
    exit 1
fi

echo "📁 1. Liste des dossiers principaux (rapide)"
echo "============================================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "ls -lh $SITE_PATH/ | grep -v rack | head -20"

echo ""
echo "📄 2. Fichiers à la racine (rapide)"
echo "===================================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "ls -lh $SITE_PATH/*.php $SITE_PATH/*.html 2>/dev/null | head -10"

echo ""
echo "🔍 3. Recherche de fichiers de config (rapide)"
echo "==============================================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "find $SITE_PATH -maxdepth 2 -name 'config*.php' -o -name 'db*.php' -o -name '.env' 2>/dev/null | grep -v rack | head -10"

echo ""
echo "✅ Exploration terminée (aucune commande lourde exécutée)"
echo ""
echo "💡 Prochaines étapes SÛRES:"
echo "   1. Télécharger le code: bash download-site.sh"
echo "   2. Analyser LOCALEMENT: bash analyze-site.sh"
echo "   3. Ne PAS exécuter d'analyse sur le VPS de production"
