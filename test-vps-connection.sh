#!/bin/bash

echo "🔌 Test de connexion au VPS..."
echo "================================"
echo "IP: 195.154.82.222"
echo "Utilisateur: massdocuser"
echo "Port: 22 (SSH)"
echo ""

# Vérifier que la clé existe
if [ ! -f ~/.ssh/automecanik_key ]; then
    echo "❌ Clé SSH non trouvée. Exécutez d'abord save-ssh-key.sh"
    exit 1
fi

echo "🔑 Utilisation de la clé : ~/.ssh/automecanik_key"
echo ""

# Test de connexion basique
echo "1️⃣ Test de connexion SSH..."
ssh -i ~/.ssh/automecanik_key -o StrictHostKeyChecking=no -o ConnectTimeout=10 massdocuser@195.154.82.222 "echo '✅ Connexion SSH réussie!'"

if [ $? -eq 0 ]; then
    echo ""
    echo "2️⃣ Test d'accès au dossier des images..."
    ssh -i ~/.ssh/automecanik_key -o StrictHostKeyChecking=no massdocuser@195.154.82.222 "ls -la /var/www/html/rack/ 2>/dev/null | head -10"
    
    echo ""
    echo "3️⃣ Comptage des fichiers images..."
    ssh -i ~/.ssh/automecanik_key -o StrictHostKeyChecking=no massdocuser@195.154.82.222 "find /var/www/html/rack/ -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.gif' -o -iname '*.webp' -o -iname '*.svg' \) 2>/dev/null | wc -l"
    
    echo ""
    echo "✅ Tests terminés avec succès!"
    echo "💡 Vous pouvez maintenant lancer la migration vers Supabase"
else
    echo ""
    echo "❌ Échec de connexion SSH"
    echo "🔧 Vérifications à faire :"
    echo "   - La clé SSH est-elle correcte ?"
    echo "   - Le serveur est-il accessible ?"
    echo "   - Le port 22 est-il ouvert ?"
fi