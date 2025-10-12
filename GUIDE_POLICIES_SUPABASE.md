# 🔒 CONFIGURATION DES POLICIES SUPABASE
## À faire manuellement dans le Dashboard

---

## ⚠️ POURQUOI MANUEL ?

L'erreur `ERROR: 42501: must be owner of table objects` indique que vous n'avez pas les permissions pour modifier directement la table `storage.objects` via SQL.

Les **policies de sécurité** doivent être créées via l'interface Dashboard Supabase.

---

## 📋 ÉTAPES À SUIVRE

### 1. Aller dans Storage
```
Dashboard Supabase > Storage > rack-images
```

### 2. Cliquer sur "Policies"
Dans la page du bucket `rack-images`, chercher l'onglet **Policies**

### 3. Créer les 4 policies suivantes

---

## 🔓 POLICY 1: Lecture publique

**Nom:** `Public read access`  
**Operation:** `SELECT`  
**Target roles:** `public` (anon)

**Policy definition:**
```sql
bucket_id = 'rack-images'
```

**Description:** Permet à tout le monde de voir les images (lecture publique)

---

## 🔐 POLICY 2: Upload authentifié

**Nom:** `Authenticated upload`  
**Operation:** `INSERT`  
**Target roles:** `authenticated`

**Policy definition (WITH CHECK):**
```sql
bucket_id = 'rack-images'
```

**Description:** Seuls les utilisateurs authentifiés peuvent uploader

---

## ✏️ POLICY 3: Mise à jour par propriétaire

**Nom:** `Owner update`  
**Operation:** `UPDATE`  
**Target roles:** `authenticated`

**Policy definition (USING):**
```sql
bucket_id = 'rack-images' AND owner = auth.uid()
```

**Description:** Seul le propriétaire peut modifier ses fichiers

---

## 🗑️ POLICY 4: Suppression par propriétaire

**Nom:** `Owner delete`  
**Operation:** `DELETE`  
**Target roles:** `authenticated`

**Policy definition (USING):**
```sql
bucket_id = 'rack-images' AND owner = auth.uid()
```

**Description:** Seul le propriétaire peut supprimer ses fichiers

---

## ✅ ALTERNATIVE: Interface graphique

Si vous préférez l'interface graphique:

1. **Storage > rack-images > Configuration**
2. Activer **"Public bucket"** si ce n'est pas déjà fait
3. Les policies de base seront créées automatiquement

---

## 🔍 VÉRIFICATION

Une fois les policies créées, exécuter cette requête SQL:

```sql
SELECT 
    policyname,
    cmd as operation,
    roles,
    qual as condition
FROM pg_policies 
WHERE tablename = 'objects' 
  AND schemaname = 'storage'
ORDER BY policyname;
```

Vous devriez voir vos 4 policies listées.

---

## 📊 STATISTIQUES (FONCTIONNENT SANS PERMISSIONS)

Le fichier `supabase_stats_safe.sql` contient des requêtes qui fonctionnent:
- Comptage des images
- Taille totale du storage
- Top 10 des dossiers
- Analyse des types de fichiers
- Fichiers récents

**Exécuter:** Dashboard Supabase > SQL Editor > Coller le contenu de `supabase_stats_safe.sql`

---

## 🎯 RÉSUMÉ

**✅ À FAIRE MAINTENANT:**
1. Aller dans Dashboard > Storage > rack-images > Policies
2. Créer les 4 policies (ou activer "Public bucket")
3. Exécuter `supabase_stats_safe.sql` dans SQL Editor

**❌ NE PAS EXÉCUTER:**
- Les commandes `ALTER TABLE storage.objects` (erreur 42501)
- Les commandes `CREATE POLICY` directement en SQL (besoin admin)

**✅ FONCTIONNE:**
- Toutes les requêtes SELECT (statistiques, comptages, analyses)
- Les requêtes dans `supabase_stats_safe.sql`
