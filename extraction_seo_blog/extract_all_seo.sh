#!/bin/bash

echo "🔍 EXTRACTION COMPLÈTE DES CONFIGURATIONS SEO"
echo "=============================================="
echo ""

SSH_KEY="~/.ssh/automecanik_key"
SSH_USER="massdocuser"
SSH_HOST="195.154.82.222"
DB_USER="massdocuser"
DB_PASS="massdocpass2022"
DB_NAME="massdoc_db"

# Créer le dossier de sortie
mkdir -p seo_database_export

echo "📊 Extraction des tables SEO..."

# 1. Meta tags ariane (pages standards)
echo "  → ___META_TAGS_ARIANE"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT * FROM ___META_TAGS_ARIANE' --xml" > seo_database_export/meta_tags_ariane.xml 2>/dev/null

# 2. Meta tags blog
echo "  → __BLOG_META_TAGS_ARIANE"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT * FROM __BLOG_META_TAGS_ARIANE' --xml" > seo_database_export/blog_meta_tags_ariane.xml 2>/dev/null

# 3. SEO Gammes (pages produits)
echo "  → __SEO_GAMME"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT * FROM __SEO_GAMME' --xml" > seo_database_export/seo_gamme.xml 2>/dev/null

# 4. SEO Constructeurs Type
echo "  → __SEO_TYPE"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT * FROM __SEO_TYPE' --xml" > seo_database_export/seo_type.xml 2>/dev/null

# 5. SEO Type Switch
echo "  → __SEO_TYPE_SWITCH"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT * FROM __SEO_TYPE_SWITCH' --xml" > seo_database_export/seo_type_switch.xml 2>/dev/null

# 6. Info gammes
echo "  → PIECES_GAMME"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT PG_ID, PG_NAME, PG_NAME_META, PG_ALIAS, PG_RELFOLLOW FROM PIECES_GAMME' --xml" > seo_database_export/pieces_gamme.xml 2>/dev/null

# 7. Info marques
echo "  → AUTO_MARQUE"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT MARQUE_ID, MARQUE_NAME, MARQUE_NAME_META, MARQUE_NAME_META_TITLE, MARQUE_ALIAS, MARQUE_RELFOLLOW FROM AUTO_MARQUE WHERE MARQUE_DISPLAY=1' --xml" > seo_database_export/auto_marque.xml 2>/dev/null

# 8. Info modèles
echo "  → AUTO_MODELE"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT MODELE_ID, MODELE_MARQUE_ID, MODELE_NAME, MODELE_NAME_META, MODELE_ALIAS, MODELE_RELFOLLOW FROM AUTO_MODELE WHERE MODELE_DISPLAY=1' --xml" > seo_database_export/auto_modele.xml 2>/dev/null

# 9. Info types/motorisations
echo "  → AUTO_TYPE"
ssh -i $SSH_KEY $SSH_USER@$SSH_HOST "mysql -u $DB_USER -p'$DB_PASS' $DB_NAME -e 'SELECT TYPE_ID, TYPE_MARQUE_ID, TYPE_MODELE_ID, TYPE_NAME, TYPE_NAME_META, TYPE_ALIAS, TYPE_RELFOLLOW FROM AUTO_TYPE WHERE TYPE_DISPLAY=1 LIMIT 1000' --xml" > seo_database_export/auto_type.xml 2>/dev/null

echo ""
echo "✅ Extraction terminée !"
echo ""
echo "📁 Fichiers créés dans : seo_database_export/"
ls -lh seo_database_export/
