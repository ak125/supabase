#!/bin/bash

# 🔍 Script d'analyse du code PHP du site Automecanik
# Ce script explore le VPS et analyse le code pour identifier les problèmes

echo "🔍 Analyse du site PHP Automecanik"
echo "===================================="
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

echo "📊 1. Structure générale du site"
echo "================================"
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    echo '📁 Dossiers principaux (hors images):'
    ls -lah | grep -v rack | head -20
"

echo ""
echo "📈 2. Statistiques des fichiers"
echo "================================"
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    echo '📊 Nombre de fichiers par type:'
    find . -type f -not -path './rack/*' | sed 's/.*\\.//' | sort | uniq -c | sort -rn | head -15
"

echo ""
echo "🐘 3. Fichiers PHP principaux"
echo "============================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    echo '📄 Fichiers PHP (20 premiers):'
    find . -name '*.php' -type f -not -path './rack/*' | head -20
"

echo ""
echo "📏 4. Taille du code PHP"
echo "========================"
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    echo '📏 Lignes de code PHP:'
    find . -name '*.php' -type f -not -path './rack/*' -exec wc -l {} + | tail -1
"

echo ""
echo "🔐 5. Détection de problèmes de sécurité"
echo "========================================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    
    echo '⚠️  Fichiers avec mysql_query (ancien, dangereux):'
    grep -r 'mysql_query\|mysqli_query' --include='*.php' . 2>/dev/null | wc -l
    
    echo '⚠️  Fichiers avec \$_GET/\$_POST direct (injection possible):'
    grep -r '\$_GET\|\$_POST' --include='*.php' . 2>/dev/null | wc -l
    
    echo '⚠️  Fichiers avec eval() (très dangereux):'
    grep -r 'eval(' --include='*.php' . 2>/dev/null | wc -l
    
    echo '⚠️  Upload de fichiers (à vérifier):'
    grep -r 'move_uploaded_file\|\$_FILES' --include='*.php' . 2>/dev/null | wc -l
"

echo ""
echo "🗄️  6. Configuration de la base de données"
echo "=========================================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    echo '🔍 Fichiers de configuration trouvés:'
    find . -name 'config*.php' -o -name 'db*.php' -o -name 'database*.php' -o -name 'connexion*.php' | head -10
"

echo ""
echo "📦 7. Dépendances et includes"
echo "============================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    echo '📦 Fichiers avec include/require:'
    grep -r 'include\|require' --include='*.php' . 2>/dev/null | wc -l
    
    echo '📦 Composer.json trouvé?'
    if [ -f 'composer.json' ]; then
        echo '✅ Oui'
        cat composer.json
    else
        echo '❌ Non (pas de gestion moderne des dépendances)'
    fi
"

echo ""
echo "🌐 8. Point d'entrée principal"
echo "=============================="
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_IP" "
    cd $SITE_PATH
    echo '📄 Fichiers à la racine:'
    ls -lh *.php *.html 2>/dev/null | head -10
"

echo ""
echo "✅ Analyse terminée!"
echo ""
echo "💡 Prochaines étapes:"
echo "   1. Télécharger le code: bash download-site.sh"
echo "   2. Analyser localement les failles de sécurité"
echo "   3. Commencer le refactoring"
