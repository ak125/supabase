#!/bin/bash

# 🔐 Script d'anonymisation des credentials
# =========================================
# Remplace tous les credentials par des placeholders

echo "🔐 Anonymisation des credentials dans le code téléchargé"
echo "========================================================="

ORIGINAL_DIR="./automecanik-site/original"

# Fonction pour anonymiser un fichier
anonymize_file() {
    local file="$1"
    if [ ! -f "$file" ]; then
        echo "⚠️  Fichier non trouvé: $file"
        return
    fi
    
    echo "🔄 Anonymisation: $file"
    
    # Backup
    cp "$file" "$file.backup"
    
    # Remplacer les credentials
    sed -i 's/MASSDOC@mg\.2022/[PASSWORD_REMOVED]/g' "$file"
    sed -i 's/MASSDOCUSER/[DB_USER]/g' "$file"
    sed -i 's/MASSDOC/[DB_NAME]/g' "$file"
    sed -i 's/127\.0\.0\.1/[DB_HOST]/g' "$file"
    
    # Clés API SendInBlue
    sed -i 's/EUBRMcFHz2qjdDkt/[SENDINBLUE_API_KEY]/g' "$file"
    sed -i 's/xkeysib-[a-zA-Z0-9-]*/[SENDINBLUE_API_KEY]/g' "$file"
    
    # Emails
    sed -i 's/automecanik\.seo@gmail\.com/[ADMIN_EMAIL]/g' "$file"
    
    echo "✅ Anonymisé: $file"
}

# Liste des fichiers à anonymiser
files=(
    "$ORIGINAL_DIR/config/sql.conf.php"
    "$ORIGINAL_DIR/config/sql.conf.80.php"
    "$ORIGINAL_DIR/config/sql.conf.443.php"
    "$ORIGINAL_DIR/myspace.pswd.php"
    "$ORIGINAL_DIR/core/config/sql.conf.php"
    "$ORIGINAL_DIR/core/config/sql.conf.port443.php"
)

# Anonymiser chaque fichier
for file in "${files[@]}"; do
    anonymize_file "$file"
done

echo ""
echo "✅ Anonymisation terminée!"
echo ""
echo "💡 Note:"
echo "   - Les backups sont dans *.backup"
echo "   - Les credentials réels sont dans ./database-backup/CREDENTIALS.txt"
echo ""
echo "🔒 Prochaine étape: git add + commit + push"
