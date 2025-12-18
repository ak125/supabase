#!/bin/bash

# 🗄️ Export du schéma et des données MySQL du VPS
# ================================================

echo "🗄️ Export de la base de données MySQL depuis le VPS"
echo "===================================================="
echo ""

# Configuration
VPS_HOST="195.154.82.222"
VPS_USER="massdocuser"
SSH_KEY="$HOME/.ssh/automecanik_key"
DB_NAME="MASSDOC"
DB_USER="MASSDOCUSER"
DB_PASS="MASSDOC@mg.2022"

# Répertoire de destination
BACKUP_DIR="./database-backup"
mkdir -p "$BACKUP_DIR"

echo "📊 Étape 1: Export du schéma (structure sans données)"
echo "-----------------------------------------------------"
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_HOST" \
  "mysqldump -u $DB_USER -p'$DB_PASS' --no-data --skip-triggers $DB_NAME" \
  > "$BACKUP_DIR/schema_only.sql"

if [ $? -eq 0 ]; then
  echo "✅ Schéma exporté: $BACKUP_DIR/schema_only.sql"
  LINES=$(wc -l < "$BACKUP_DIR/schema_only.sql")
  echo "   📏 $LINES lignes"
else
  echo "❌ Erreur lors de l'export du schéma"
  exit 1
fi

echo ""
echo "📋 Étape 2: Liste des tables"
echo "----------------------------"
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_HOST" \
  "mysql -u $DB_USER -p'$DB_PASS' -e 'SHOW TABLES;' $DB_NAME" \
  > "$BACKUP_DIR/tables_list.txt"

if [ $? -eq 0 ]; then
  echo "✅ Liste des tables exportée: $BACKUP_DIR/tables_list.txt"
  TABLE_COUNT=$(tail -n +2 "$BACKUP_DIR/tables_list.txt" | wc -l)
  echo "   📊 $TABLE_COUNT tables trouvées"
  echo ""
  echo "📋 Aperçu des tables:"
  tail -n +2 "$BACKUP_DIR/tables_list.txt" | head -20
  if [ $TABLE_COUNT -gt 20 ]; then
    echo "   ... et $((TABLE_COUNT - 20)) autres tables"
  fi
else
  echo "❌ Erreur lors de l'export de la liste des tables"
  exit 1
fi

echo ""
echo "📊 Étape 3: Statistiques des tables (nombre de lignes)"
echo "-------------------------------------------------------"
# Pour chaque table, compter le nombre de lignes
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_HOST" << 'EOF' > "$BACKUP_DIR/tables_stats.txt"
mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -e "
SELECT 
    TABLE_NAME as 'Table',
    TABLE_ROWS as 'Rows',
    ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) as 'Size_MB'
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'MASSDOC'
ORDER BY TABLE_ROWS DESC;
"
EOF

if [ $? -eq 0 ]; then
  echo "✅ Statistiques exportées: $BACKUP_DIR/tables_stats.txt"
  echo ""
  echo "📊 Top 20 tables par nombre de lignes:"
  cat "$BACKUP_DIR/tables_stats.txt" | head -21
else
  echo "❌ Erreur lors de l'export des statistiques"
fi

echo ""
echo "🔍 Étape 4: Analyse de la structure des tables principales"
echo "-----------------------------------------------------------"
# Identifier les tables "user", "product", "order", "blog"
ssh -i "$SSH_KEY" "$VPS_USER@$VPS_HOST" << 'EOF' > "$BACKUP_DIR/key_tables_structure.txt"
echo "=== Structure des tables clés ==="
echo ""

# Rechercher les tables importantes
for table in $(mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -sN -e "SHOW TABLES LIKE '%user%';")
do
    echo "📋 Table: $table"
    mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -e "DESCRIBE $table;"
    echo ""
done

for table in $(mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -sN -e "SHOW TABLES LIKE '%product%';")
do
    echo "📋 Table: $table"
    mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -e "DESCRIBE $table;"
    echo ""
done

for table in $(mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -sN -e "SHOW TABLES LIKE '%order%';")
do
    echo "📋 Table: $table"
    mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -e "DESCRIBE $table;"
    echo ""
done

for table in $(mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -sN -e "SHOW TABLES LIKE '%commande%';")
do
    echo "📋 Table: $table"
    mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -e "DESCRIBE $table;"
    echo ""
done

for table in $(mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -sN -e "SHOW TABLES LIKE '%blog%';")
do
    echo "📋 Table: $table"
    mysql -u MASSDOCUSER -p'MASSDOC@mg.2022' MASSDOC -e "DESCRIBE $table;"
    echo ""
done
EOF

if [ $? -eq 0 ]; then
  echo "✅ Structure des tables clés exportée: $BACKUP_DIR/key_tables_structure.txt"
  echo ""
  echo "📋 Aperçu (50 premières lignes):"
  head -50 "$BACKUP_DIR/key_tables_structure.txt"
else
  echo "❌ Erreur lors de l'analyse des tables clés"
fi

echo ""
echo "💾 Étape 5: Export complet (ATTENTION: peut être volumineux!)"
echo "--------------------------------------------------------------"
read -p "Voulez-vous exporter TOUTES les données? Cela peut prendre du temps. (o/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[OoYy]$ ]]; then
  echo "📦 Export des données en cours..."
  ssh -i "$SSH_KEY" "$VPS_USER@$VPS_HOST" \
    "mysqldump -u $DB_USER -p'$DB_PASS' $DB_NAME" \
    | gzip > "$BACKUP_DIR/full_backup_$(date +%Y%m%d_%H%M%S).sql.gz"
  
  if [ $? -eq 0 ]; then
    BACKUP_FILE=$(ls -t "$BACKUP_DIR"/full_backup_*.sql.gz | head -1)
    SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
    echo "✅ Backup complet créé: $BACKUP_FILE"
    echo "   💾 Taille: $SIZE"
  else
    echo "❌ Erreur lors de l'export complet"
  fi
else
  echo "⏭️  Export complet ignoré"
fi

echo ""
echo "✅ Export terminé!"
echo ""
echo "📁 Fichiers générés dans $BACKUP_DIR:"
ls -lh "$BACKUP_DIR/"
echo ""
echo "💡 Prochaines étapes:"
echo "   1. Analyser le schéma: cat $BACKUP_DIR/schema_only.sql"
echo "   2. Voir les tables: cat $BACKUP_DIR/tables_list.txt"
echo "   3. Voir les stats: cat $BACKUP_DIR/tables_stats.txt"
echo "   4. Structure clés: cat $BACKUP_DIR/key_tables_structure.txt"
echo "   5. Créer le schéma Supabase correspondant"
