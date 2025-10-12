# 🔍 DIAGNOSTIC DES "DEAD TUPLES"

## ❓ **C'EST QUOI DES "DEAD TUPLES" ?**

- **Lignes supprimées** mais pas encore nettoyées physiquement
- **Lignes modifiées** (anciennes versions conservées)
- **Espace perdu** qui ralentit les requêtes

## 🕵️ **POUR ÊTRE SÛR - DIAGNOSTIC COMPLET**

### **Dans Supabase SQL Editor :**

```sql
-- 1. VOIR LES DÉTAILS D'UNE TABLE SUSPECTE
SELECT 
    schemaname,
    relname,
    n_live_tup as "Lignes vivantes",
    n_dead_tup as "Lignes mortes", 
    ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) as "% mortes",
    last_vacuum as "Dernier VACUUM",
    last_autovacuum as "Dernier AUTO-VACUUM",
    last_analyze as "Dernière ANALYZE"
FROM pg_stat_user_tables 
WHERE relname = '___config'  -- Remplacer par votre table
ORDER BY n_dead_tup DESC;

-- 2. VOIR L'ACTIVITÉ RÉCENTE (INSERT/UPDATE/DELETE)
SELECT 
    relname,
    n_tup_ins as "Insertions",
    n_tup_upd as "Modifications", 
    n_tup_del as "Suppressions",
    n_live_tup as "Lignes actuelles"
FROM pg_stat_user_tables 
WHERE relname IN ('___config', 'pieces_details', 'cart_metadata')
ORDER BY n_tup_del DESC;

-- 3. VÉRIFIER SI C'EST UNE TABLE ACTIVE
SELECT 
    relname,
    seq_scan as "Lectures séquentielles",
    seq_tup_read as "Lignes lues",
    idx_scan as "Lectures par index",
    n_tup_ins + n_tup_upd + n_tup_del as "Activité totale"
FROM pg_stat_user_tables 
WHERE relname = '___config'  -- Remplacer par votre table
ORDER BY seq_scan DESC;
```

## 🧐 **INTERPRÉTATION**

### **DEAD TUPLES = NORMALES SI :**
- Table très active (beaucoup d'UPDATE/DELETE)
- Dernier VACUUM ancien (> 1 semaine)
- Beaucoup d'activité récente

### **DEAD TUPLES = PROBLÉMATIQUES SI :**
- Table peu active mais beaucoup de dead tuples
- Pas de VACUUM depuis longtemps
- Ratio > 50% sur table importante

## ✅ **SAFE TEST - VACUUM SUR UNE PETITE TABLE**

```sql
-- Test sur une petite table d'abord
VACUUM VERBOSE ___config;

-- Vérifier le résultat
SELECT * FROM v_table_health WHERE tablename = '___config';
```

## 🎯 **SIGNES QUE C'EST SAFE**

- **VACUUM VERBOSE** montre les pages libérées
- **Pas d'erreur** lors du VACUUM
- **Réduction** du ratio de dead tuples
- **Performance** améliorée

**VACUUM ne détruit JAMAIS de données, il ne fait que nettoyer !** ✅