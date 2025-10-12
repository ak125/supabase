# 🚀 INSTALLATION IMMÉDIATE DU MONITORING

## 📋 **ÉTAPE 1 : ACCÉDER À SUPABASE**

1. Ouvrez votre navigateur
2. Allez sur : https://app.supabase.com/
3. Connectez-vous à votre compte
4. Sélectionnez votre projet

---

## 📋 **ÉTAPE 2 : OUVRIR L'ÉDITEUR SQL**

1. Dans le menu latéral gauche, cliquez sur **"SQL Editor"**
2. Cliquez sur **"New Query"** ou utilisez l'éditeur principal

---

## 📋 **ÉTAPE 3 : COPIER LE SCRIPT DE MONITORING**

Copiez et collez ce script complet dans l'éditeur SQL :

```sql
-- 📊 SCRIPT DE MISE EN PLACE DU MONITORING
-- Généré le: 2025-09-19T18:35:55.201707
-- Mode: SAFE - Création de vues READ-ONLY

-- Vue pour monitoring des tables
CREATE OR REPLACE VIEW v_table_health AS
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
    n_live_tup as live_rows,
    n_dead_tup as dead_rows,
    ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) as dead_ratio,
    last_vacuum,
    last_autovacuum,
    last_analyze
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Vue pour monitoring des index
CREATE OR REPLACE VIEW v_index_usage AS
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch,
    pg_size_pretty(pg_relation_size(indexrelid)) as index_size
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan;

-- Fonction pour vérifier la santé (READ-ONLY)
CREATE OR REPLACE FUNCTION check_database_health()
RETURNS TABLE(
    check_type TEXT,
    status TEXT,
    details TEXT
) 
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        'DEAD_TUPLES'::TEXT,
        CASE 
            WHEN dead_ratio > 20 THEN 'WARNING'
            WHEN dead_ratio > 50 THEN 'CRITICAL'
            ELSE 'OK'
        END,
        format('Table %s has %.1f%% dead tuples', tablename, dead_ratio)::TEXT
    FROM v_table_health
    WHERE dead_ratio > 20;
END;
$$;

-- Tester le monitoring
SELECT * FROM check_database_health();
```

---

## 📋 **ÉTAPE 4 : EXÉCUTER LE SCRIPT**

1. Cliquez sur le bouton **"Run"** (ou utilisez Ctrl+Enter)
2. Attendez la confirmation d'exécution
3. Vérifiez qu'il n'y a pas d'erreurs

**✅ Résultat attendu :**
- Message de succès pour chaque CREATE
- Résultat de la fonction de test

---

## 📋 **ÉTAPE 5 : TESTER LE MONITORING**

Une fois installé, testez avec ces requêtes :

```sql
-- Voir la santé des tables
SELECT * FROM v_table_health;

-- Voir l'usage des index
SELECT * FROM v_index_usage LIMIT 10;

-- Vérification globale
SELECT * FROM check_database_health();
```

---

## 🎯 **CE QUE VOUS VENEZ D'INSTALLER**

### 📊 **v_table_health**
- Taille des tables
- Nombre de lignes vivantes/mortes
- Dates de dernière maintenance

### 📈 **v_index_usage**
- Utilisation des index
- Taille des index
- Statistiques de performance

### 🔍 **check_database_health()**
- Fonction de vérification automatique
- Détection des problèmes
- Recommandations d'actions

---

## 🚀 **PROCHAINES ÉTAPES**

### **SURVEILLANCE QUOTIDIENNE :**
```sql
SELECT * FROM check_database_health();
```

### **ANALYSE HEBDOMADAIRE :**
```sql
SELECT * FROM v_table_health WHERE dead_ratio > 10;
SELECT * FROM v_index_usage WHERE idx_scan < 100;
```

### **MAINTENANCE SI NÉCESSAIRE :**
- Si dead_ratio > 20% : Planifier un VACUUM
- Si index inutilisé : Considérer la suppression
- Si table très grosse : Analyser les performances

---

## ✅ **INSTALLATION TERMINÉE !**

🎊 **Félicitations !** Votre système de monitoring est maintenant actif.

**📞 Pour la configuration PostgreSQL :**
Contactez Supabase Support avec le fichier `03_postgresql_config_supabase_safe.sql`

**🔄 SURVEILLANCE CONTINUE :**
Exécutez `check_database_health()` régulièrement pour maintenir des performances optimales.