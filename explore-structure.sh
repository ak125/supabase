#!/bin/bash

echo "🔍 Exploration de la structure des images sur le VPS"
echo "=================================================="
echo ""

SSH_KEY="~/.ssh/automecanik_key"
VPS_USER="massdocuser"
VPS_IP="195.154.82.222"
BASE_PATH="/var/www/html/rack"

echo "📁 Structure des dossiers principaux..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $VPS_USER@$VPS_IP "ls -la $BASE_PATH/ | head -20"

echo ""
echo "📊 Analyse des dossiers (taille et nombre de fichiers)..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $VPS_USER@$VPS_IP "
for dir in \$(ls -1 $BASE_PATH/ | head -10); do
    if [ -d \"$BASE_PATH/\$dir\" ]; then
        file_count=\$(find \"$BASE_PATH/\$dir\" -type f 2>/dev/null | wc -l)
        dir_size=\$(du -sh \"$BASE_PATH/\$dir\" 2>/dev/null | cut -f1)
        echo \"📂 \$dir: \$file_count fichiers (\$dir_size)\"
    fi
done
"

echo ""
echo "🖼️  Échantillon d'images dans le premier dossier..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $VPS_USER@$VPS_IP "
first_dir=\$(ls -1 $BASE_PATH/ | head -1)
if [ -d \"$BASE_PATH/\$first_dir\" ]; then
    echo \"Contenu du dossier: \$first_dir\"
    ls -la \"$BASE_PATH/\$first_dir/\" | head -10
fi
"

echo ""
echo "📈 Types d'extensions trouvées..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $VPS_USER@$VPS_IP "
find $BASE_PATH/ -type f -name '*.*' 2>/dev/null | sed 's/.*\.//' | sort | uniq -c | sort -nr | head -10
"

echo ""
echo "💾 Taille totale du dossier rack..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $VPS_USER@$VPS_IP "du -sh $BASE_PATH/"

echo ""
echo "🔢 Nombre total de dossiers..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $VPS_USER@$VPS_IP "find $BASE_PATH/ -type d | wc -l"