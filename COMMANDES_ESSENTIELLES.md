# ⚡ COMMANDES ESSENTIELLES - OPTIMISATION SUPABASE

## 🚀 DÉMARRAGE RAPIDE

### 1. Lancer l'Optimiseur Principal
```bash
cd /workspaces/supabase
python supabase_optimizer.py
```

### 2. Installer le Monitoring (RECOMMANDÉ EN PREMIER)
```bash
# Dans l'optimiseur, choisir option 2
# OU directement :
psql "$DATABASE_URL" -f fix_scripts_20250919_183555/04_monitoring_setup.sql
```

### 3. Tester le Monitoring
```sql
-- Voir la santé des tables
SELECT * FROM v_table_health;

-- Diagnostic automatique
SELECT * FROM check_database_health();

-- Utilisation des index
SELECT * FROM v_index_usage WHERE idx_scan < 100;
```

---

## 📊 COMMANDES DE SURVEILLANCE

### Santé de la Table Principale
```sql
-- État de pieces_criteria
SELECT 
    tablename,
    total_size,
    live_rows,
    dead_rows,
    dead_ratio,
    last_vacuum,
    last_autovacuum
FROM v_table_health 
WHERE tablename = 'pieces_criteria';
```

### Performance des Requêtes
```sql
-- Test de performance
EXPLAIN ANALYZE SELECT count(*) FROM pieces_criteria;

-- Statistiques détaillées
SELECT * FROM pg_stat_user_tables WHERE relname = 'pieces_criteria';
```

### Index Non Utilisés
```sql
-- Identifier les index inutiles
SELECT 
    tablename,
    indexname,
    idx_scan,
    index_size
FROM v_index_usage 
WHERE idx_scan = 0
ORDER BY pg_size_pretty(pg_relation_size(indexrelid)) DESC;
```

---

## 🔧 COMMANDES D'OPTIMISATION

### Configuration PostgreSQL (AVEC PRÉCAUTIONS)
```bash
# Version conservative recommandée
psql "$DATABASE_URL" -f fix_scripts_20250919_183555/03_postgresql_config_supabase_safe.sql
```

### Vérifier la Configuration
```sql
-- Paramètres actuels
SELECT name, setting, unit 
FROM pg_settings 
WHERE name IN (
    'work_mem',
    'maintenance_work_mem',
    'autovacuum_analyze_scale_factor',
    'autovacuum_vacuum_scale_factor'
);
```

---

## 🧪 COMMANDES DE TEST

### Test Post-Déploiement
```bash
# Tests automatisés complets
python test_post_deployment.py
```

### Test de Connectivité
```bash
# Vérifier les connexions
python test_connection.py
```

### Validation des Scripts
```bash
# Valider avant exécution
python script_validator.py
```

---

## 💾 COMMANDES DE BACKUP

### Backup Complet
```bash
# Créer un backup avant modifications
pg_dump -Fc -f "backup_supabase_$(date +%Y%m%d_%H%M%S).dump" "$DATABASE_URL"
```

### Vérifier le Backup
```bash
# Lister le contenu du backup
pg_restore --list backup_supabase_*.dump | head -10
```

### Restauration (si nécessaire)
```bash
# Restaurer complètement
pg_restore -c -d "$DATABASE_URL" backup_supabase_*.dump
```

---

## 🔄 COMMANDES DE ROLLBACK

### Rollback Configuration PostgreSQL
```sql
-- Revenir aux paramètres par défaut
ALTER SYSTEM RESET work_mem;
ALTER SYSTEM RESET maintenance_work_mem;
ALTER SYSTEM RESET autovacuum_analyze_scale_factor;
ALTER SYSTEM RESET autovacuum_vacuum_scale_factor;
ALTER SYSTEM RESET max_parallel_workers_per_gather;
SELECT pg_reload_conf();
```

### Rollback Monitoring
```sql
-- Supprimer les vues (si besoin)
DROP VIEW IF EXISTS v_table_health;
DROP VIEW IF EXISTS v_index_usage;
DROP FUNCTION IF EXISTS check_database_health();
```

---

## 📋 COMMANDES DE MAINTENANCE

### VACUUM Manuel (si nécessaire)
```sql
-- VACUUM sur la table principale
VACUUM ANALYZE pieces_criteria;

-- VACUUM complet en cas de problème
VACUUM FULL pieces_criteria;  -- ATTENTION: Bloque la table
```

### Mise à Jour des Statistiques
```sql
-- Forcer une analyse des statistiques
ANALYZE pieces_criteria;

-- Analyse complète
ANALYZE;
```

### Vérifier l'Activité Autovacuum
```sql
-- Activité récente
SELECT 
    relname,
    last_vacuum,
    last_autovacuum,
    last_analyze,
    last_autoanalyze,
    vacuum_count,
    autovacuum_count
FROM pg_stat_user_tables 
WHERE relname = 'pieces_criteria';
```

---

## 🔍 COMMANDES DE DIAGNOSTIC

### Problèmes de Performance
```sql
-- Requêtes lentes (si pg_stat_statements activé)
SELECT query, mean_time, calls 
FROM pg_stat_statements 
WHERE query LIKE '%pieces_criteria%'
ORDER BY mean_time DESC 
LIMIT 10;
```

### Espace Disque
```sql
-- Taille des tables
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Index Manquants Potentiels
```sql
-- Tables sans index (attention)
SELECT 
    t.tablename,
    t.schemaname
FROM pg_tables t
LEFT JOIN pg_indexes i ON t.tablename = i.tablename
WHERE i.tablename IS NULL
AND t.schemaname = 'public';
```

---

## 📈 COMMANDES DE MONITORING CONTINU

### Surveiller Quotidiennement
```sql
-- Check santé global
SELECT * FROM check_database_health();
```

### Surveiller Hebdomadairement  
```sql
-- Évolution de la taille
SELECT 
    'pieces_criteria' as table_name,
    pg_size_pretty(pg_total_relation_size('pieces_criteria')) as current_size,
    (SELECT count(*) FROM pieces_criteria) as row_count;
```

### Surveiller Mensuellement
```sql
-- Analyse des tendances
SELECT 
    relname,
    seq_scan,
    seq_tup_read,
    idx_scan,
    idx_tup_fetch,
    n_tup_ins,
    n_tup_upd,
    n_tup_del
FROM pg_stat_user_tables 
WHERE relname = 'pieces_criteria';
```

---

## 🎯 COMMANDES FAVORITES (LES PLUS UTILES)

```bash
# 1. Démarrer l'optimisation
python supabase_optimizer.py

# 2. Surveillance quotidienne
psql "$DATABASE_URL" -c "SELECT * FROM check_database_health();"

# 3. Performance de la table principale
psql "$DATABASE_URL" -c "SELECT * FROM v_table_health WHERE tablename = 'pieces_criteria';"

# 4. Test de performance
psql "$DATABASE_URL" -c "EXPLAIN ANALYZE SELECT count(*) FROM pieces_criteria;"

# 5. Backup de sécurité
pg_dump -Fc -f "backup_$(date +%Y%m%d).dump" "$DATABASE_URL"
```

---

**💡 Conseil : Créez un alias pour les commandes fréquentes !**

```bash
# Dans votre .bashrc ou .zshrc
alias supabase-opt='cd /workspaces/supabase && python supabase_optimizer.py'
alias supabase-health='psql "$DATABASE_URL" -c "SELECT * FROM check_database_health();"'
alias supabase-backup='pg_dump -Fc -f "backup_$(date +%Y%m%d).dump" "$DATABASE_URL"'
```