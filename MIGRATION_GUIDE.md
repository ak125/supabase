# 🚀 Migration Ultra-Rapide vers Supabase

## 📦 Fichiers Essentiels

- **`ultra_stream.py`** - Script de migration ultra-optimisé (streaming + mega-batches)
- **`PIECES_REF_SEARCH.csv`** - Fichier source original (3.8GB)
- **`.env`** - Configuration Supabase (NE PAS COMMITER)
- **`.env.example`** - Template de configuration

## ⚡ Migration Rapide

### 1️⃣ Configuration
Assurez-vous que le fichier `.env` contient vos clés Supabase :
```env
SUPABASE_URL="https://xxx.supabase.co"
SUPABASE_SERVICE_ROLE_KEY="eyJ..."
```

### 2️⃣ Migration Complète
```bash
python3 ultra_stream.py
```

### 3️⃣ Migration avec Options
```bash
# Migrer à partir d'une ligne spécifique
python3 ultra_stream.py --start-line 1000000

# Ajuster la taille des batches (défaut: 30000)
python3 ultra_stream.py --batch-size 50000
```

## 🎯 Performance Attendue

- **Vitesse** : 3,000-15,000 lignes/seconde
- **Streaming** : Pas de limitation mémoire
- **Mega-batches** : 30,000 lignes par requête API
- **Gestion erreurs** : Retry automatique

## 📊 Comprendre les Données

Cette base contient une **TABLE DE RECHERCHE** où :
- Chaque pièce (`prs_piece_id`) apparaît **plusieurs fois**
- Chaque ligne = une combinaison de recherche différente
- C'est **NORMAL** et **INTENTIONNEL** pour le système de recherche

## ⚠️ Important

- Les "doublons" ne sont PAS des erreurs
- Ne PAS supprimer les lignes avec même `prs_piece_id`
- C'est une table d'indexation pour la recherche multi-critères

## 🔍 Vérification Post-Migration

```sql
-- Compter les lignes totales
SELECT COUNT(*) FROM pieces_ref_search;

-- Compter les pièces uniques
SELECT COUNT(DISTINCT prs_piece_id) FROM pieces_ref_search;

-- Vérifier une pièce spécifique
SELECT * FROM pieces_ref_search WHERE prs_piece_id = 1000001;
```

## 📈 Résultats de la Dernière Migration

- ✅ **73,105,422 lignes** migrées avec succès
- 🎯 **3,815,672 pièces uniques** référencées  
- ⚡ **14,674 lignes/sec** en vitesse finale
- ⏱️ **7m 45s** pour 6.8M lignes finales

## 🎯 Options de migration

### Option 1 : VÉRIFICATION SEULEMENT
```bash
python3 migrate_via_api.py --csv-file chunks_PIECES_REF_SEARCH/chunk_1.csv --mode check
```

### Option 2 : AJOUTER LES NOUVELLES DONNÉES (recommandé)
```bash
# Test avec un petit échantillon d'abord
python3 migrate_via_api.py --csv-file chunks_PIECES_REF_SEARCH/chunk_1.csv --mode append --max-lines 1000

# Migration complète d'un chunk
python3 migrate_via_api.py --csv-file chunks_PIECES_REF_SEARCH/chunk_1.csv --mode append

# Migration de tous les chunks
for chunk in chunks_PIECES_REF_SEARCH/chunk_*.csv; do
    echo "Migration de $chunk..."
    python3 migrate_via_api.py --csv-file "$chunk" --mode append
done
```

### Option 3 : REMPLACER LES DONNÉES EXISTANTES
```bash
# Remplace les lignes si elles existent déjà (basé sur la clé primaire)
python3 migrate_via_api.py --csv-file chunks_PIECES_REF_SEARCH/chunk_1.csv --mode replace
```

### Option 4 : EFFACER ET RECOMMENCER
```bash
# ⚠️  ATTENTION: Supprime toutes les données existantes
python3 migrate_via_api.py --csv-file chunks_PIECES_REF_SEARCH/chunk_1.csv --mode clear
```

## 📊 Structure des données

### En-têtes CSV (maintenant en minuscules):
- `prs_piece_id` (BIGINT) - ID de la pièce
- `prs_search` (TEXT) - Terme de recherche
- `prs_kind` (TEXT) - Type de recherche
- `prs_ref` (TEXT) - Référence de la pièce
- `prs_prb_id` (BIGINT) - ID de la marque
- `prs_year` (INTEGER) - Année
- `prs_piece_prime` (TEXT) - Pièce primaire

### Clé primaire composite:
- `prs_piece_id` + `prs_search` + `prs_kind`

## ⚡ Recommandations

### Pour votre cas (20M lignes existantes):

1. **Test d'abord** :
   ```bash
   python3 migrate_via_api.py --csv-file chunks_PIECES_REF_SEARCH/chunk_1.csv --mode append --max-lines 100
   ```

2. **Migration par chunks** (mode append pour éviter les doublons) :
   ```bash
   # Script automatisé
   ./migrate_all_chunks_api.sh
   ```

3. **Surveillance** : L'API Supabase peut avoir des limites de débit

## 🔧 Scripts disponibles

- `migrate_via_api.py` - Migration via API REST (fonctionne)
- `migrate_csv_to_postgres_smart.py` - Migration PostgreSQL directe (IPv6 ❌)
- `test_connection_advanced.py` - Tests de connectivité
- `split_csv.sh` - Division en chunks (✅ fait)
- `convert_headers_to_lowercase.sh` - Conversion en minuscules (✅ fait)

## 📈 Performance estimée

- **Vitesse API** : ~1000-5000 lignes/minute
- **Temps total** : 15-50 heures pour 77M lignes
- **Recommandation** : Faire en plusieurs sessions

## 🚨 Points d'attention

1. **Sauvegarde** : Faire une sauvegarde avant migration massive
2. **Limites API** : Supabase peut limiter le débit
3. **Doublons** : Mode `append` avec gestion des conflits
4. **Surveillance** : Vérifier les logs pendant la migration

## 🎯 Action recommandée

**Commencer par un test avec un chunk complet :**

```bash
python3 migrate_via_api.py \
  --csv-file chunks_PIECES_REF_SEARCH/chunk_1.csv \
  --mode append \
  --batch-size 500
```

Si le test réussit, continuer avec tous les chunks.
