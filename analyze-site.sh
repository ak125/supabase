#!/bin/bash

# 🔍 Script d'analyse LOCAL du code PHP du site Automecanik
# ⚠️  ANALYSE LOCALE UNIQUEMENT - NE PAS EXÉCUTER SUR LE VPS (risque de crash)
# Ce script analyse le code APRÈS téléchargement

echo "🔍 Analyse locale du code PHP Automecanik"
echo "==========================================="
echo ""

LOCAL_PATH="./automecanik-site/original"

# Vérifier que le code a été téléchargé
if [ ! -d "$LOCAL_PATH" ]; then
    echo "❌ Code non trouvé dans $LOCAL_PATH"
    echo ""
    echo "💡 Téléchargez d'abord le code avec:"
    echo "   bash download-site.sh"
    exit 1
fi

# Vérifier qu'il y a des fichiers
FILE_COUNT=$(find "$LOCAL_PATH" -type f | wc -l)
if [ "$FILE_COUNT" -eq 0 ]; then
    echo "❌ Aucun fichier trouvé dans $LOCAL_PATH"
    echo "� Téléchargez d'abord le code avec: bash download-site.sh"
    exit 1
fi

echo "✅ Code trouvé: $FILE_COUNT fichiers"
echo ""

echo "� 1. Statistiques générales"
echo "============================"
echo "📄 Fichiers PHP: $(find $LOCAL_PATH -name '*.php' -type f | wc -l)"
echo "📄 Fichiers HTML: $(find $LOCAL_PATH -name '*.html' -type f | wc -l)"
echo "� Fichiers JS: $(find $LOCAL_PATH -name '*.js' -type f | wc -l)"
echo "📄 Fichiers CSS: $(find $LOCAL_PATH -name '*.css' -type f | wc -l)"
echo "📏 Lignes de code PHP: $(find $LOCAL_PATH -name '*.php' -type f -exec cat {} + | wc -l)"

echo ""
echo "🐘 2. Fichiers PHP principaux"
echo "============================="
find "$LOCAL_PATH" -name '*.php' -type f | head -20

echo ""
echo "� 3. AUDIT DE SÉCURITÉ"
echo "======================="
echo ""

echo "⚠️  SQL Injection (mysql_query):"
MYSQL_COUNT=$(grep -r 'mysql_query\|mysqli_query' --include='*.php' "$LOCAL_PATH" 2>/dev/null | wc -l)
echo "   $MYSQL_COUNT occurrences trouvées"
if [ "$MYSQL_COUNT" -gt 0 ]; then
    echo "   🚨 CRITIQUE: Utilisation de mysql_* deprecated"
    grep -r 'mysql_query\|mysqli_query' --include='*.php' "$LOCAL_PATH" 2>/dev/null | head -5
fi

echo ""
echo "⚠️  Injections potentielles (\$_GET/\$_POST):"
INPUT_COUNT=$(grep -r '\$_GET\|\$_POST\|\$_REQUEST' --include='*.php' "$LOCAL_PATH" 2>/dev/null | wc -l)
echo "   $INPUT_COUNT occurrences trouvées"
if [ "$INPUT_COUNT" -gt 0 ]; then
    echo "   ⚠️  À vérifier: Validation des entrées nécessaire"
fi

echo ""
echo "⚠️  Code dangereux (eval):"
EVAL_COUNT=$(grep -r 'eval(' --include='*.php' "$LOCAL_PATH" 2>/dev/null | wc -l)
echo "   $EVAL_COUNT occurrences trouvées"
if [ "$EVAL_COUNT" -gt 0 ]; then
    echo "   🚨 CRITIQUE: eval() est extrêmement dangereux!"
fi

echo ""
echo "⚠️  Upload de fichiers:"
UPLOAD_COUNT=$(grep -r 'move_uploaded_file\|\$_FILES' --include='*.php' "$LOCAL_PATH" 2>/dev/null | wc -l)
echo "   $UPLOAD_COUNT occurrences trouvées"
if [ "$UPLOAD_COUNT" -gt 0 ]; then
    echo "   ⚠️  À vérifier: Validation des uploads nécessaire"
fi

echo ""
echo "⚠️  Mots de passe en clair:"
PASSWORD_COUNT=$(grep -ri 'password.*=.*[\x27\x22]' --include='*.php' "$LOCAL_PATH" 2>/dev/null | grep -v '//' | wc -l)
echo "   $PASSWORD_COUNT occurrences potentielles"

echo ""
echo "🗄️  4. Configuration base de données"
echo "===================================="
echo "🔍 Fichiers de config trouvés:"
find "$LOCAL_PATH" -name 'config*.php' -o -name 'db*.php' -o -name 'database*.php' -o -name 'connexion*.php' 2>/dev/null

echo ""
echo "📦 5. Dépendances"
echo "================"
if [ -f "$LOCAL_PATH/composer.json" ]; then
    echo "✅ composer.json trouvé"
    cat "$LOCAL_PATH/composer.json"
else
    echo "❌ Pas de composer.json (pas de gestion moderne des dépendances)"
fi

echo ""
echo "🌐 6. Points d'entrée"
echo "===================="
echo "📄 Fichiers à la racine:"
ls -lh "$LOCAL_PATH"/*.php "$LOCAL_PATH"/*.html 2>/dev/null | head -10

echo ""
echo "✅ Analyse locale terminée!"
echo ""
echo "📊 RÉSUMÉ DES PROBLÈMES:"
echo "   🚨 mysql_query: $MYSQL_COUNT"
echo "   ⚠️  \$_GET/\$_POST: $INPUT_COUNT"
echo "   🚨 eval(): $EVAL_COUNT"
echo "   ⚠️  Uploads: $UPLOAD_COUNT"
echo ""
echo "💡 Prochaines étapes:"
echo "   1. Examiner les fichiers de config pour les credentials"
echo "   2. Identifier l'architecture actuelle"
echo "   3. Créer un plan de refactoring détaillé"
echo "   4. Commencer la migration vers Supabase"
