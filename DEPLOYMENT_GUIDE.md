# 🚀 GUIDE DE DÉPLOIEMENT DES FONCTIONS SUPABASE

## Étapes pour déployer les fonctions PostgreSQL

### 1. **Accéder à l'éditeur SQL Supabase**
1. Aller sur https://supabase.com/dashboard
2. Sélectionner votre projet
3. Aller dans "SQL Editor" (éditeur SQL)

### 2. **Exécuter le script des fonctions**
1. Copier tout le contenu du fichier `supabase_functions.sql`
2. Le coller dans l'éditeur SQL
3. Cliquer sur "Run" pour exécuter

### 3. **Vérifier le déploiement**
```sql
-- Tester les fonctions
SELECT * FROM analyze_duplicates();
```

### 4. **Utiliser le script Python**
```bash
python3 rpc_cleaner.py
```

## 📋 **FONCTIONS CRÉÉES :**

### `analyze_duplicates()`
- Analyse les doublons dans la table
- Retourne les statistiques complètes
- Pas de paramètres

### `delete_duplicates_batch(batch_size, max_deletions)`
- Suppression intelligente des doublons
- Garde le premier de chaque groupe
- Paramètres ajustables

### `delete_first_records_batch(batch_size, max_deletions)`
- Suppression simple des premiers enregistrements
- Plus rapide mais moins précise
- Paramètres ajustables

## 🎯 **AVANTAGES DES FONCTIONS RPC :**

✅ **Performance:** Exécution côté serveur, pas de transfert de données
✅ **Fiabilité:** Pas de timeout API REST
✅ **Contrôle:** Batch size ajustable
✅ **Sécurité:** Transactions atomiques
✅ **Monitoring:** Retour de statistiques en temps réel

## ⚡ **RECOMMANDATIONS :**

1. **Commencer par un test** avec 1000 suppressions
2. **Utiliser la méthode intelligente** pour préserver les données uniques
3. **Ajuster la taille des batch** selon les performances
4. **Surveiller les logs** pendant l'exécution

## 🆘 **EN CAS DE PROBLÈME :**

Si les fonctions RPC ne fonctionnent pas, vous avez toujours les alternatives :
- `delete_duplicates_fast.sh` (nécessite psql)
- `massive_deletion_direct.py` (connexion directe)
- `robust_api_cleaner.py` (API REST simple)
