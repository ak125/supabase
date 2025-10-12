#!/bin/bash

# 🔌 Script de connexion SFTP au VPS
# Usage: ./connect-sftp.sh

echo "🔌 Connexion SFTP au VPS Automecanik"
echo "======================================"
echo ""
echo "📋 Informations :"
echo "   Serveur : 195.154.82.222"
echo "   Utilisateur : massdocuser"
echo "   Dossier principal : /var/www/html/rack"
echo ""
echo "💡 Commandes SFTP utiles :"
echo "   cd /var/www/html/rack/  → Naviguer dans le dossier"
echo "   ls                      → Lister les fichiers"
echo "   get fichier.jpg         → Télécharger un fichier"
echo "   get -r dossier/         → Télécharger un dossier"
echo "   put fichier.jpg         → Envoyer un fichier"
echo "   lcd /chemin/local       → Changer dossier local"
echo "   pwd                     → Voir dossier distant"
echo "   lpwd                    → Voir dossier local"
echo "   bye                     → Quitter"
echo ""
echo "🔑 Mot de passe de la clé SSH : 07910554"
echo ""
read -p "Appuyez sur Entrée pour vous connecter..."
echo ""

# Vérifier que la clé existe
if [ ! -f ~/.ssh/automecanik_key ]; then
    echo "❌ Clé SSH non trouvée !"
    echo "🔧 Exécutez d'abord : bash save-ssh-key.sh"
    exit 1
fi

# Se connecter via SFTP
sftp -i ~/.ssh/automecanik_key massdocuser@195.154.82.222
