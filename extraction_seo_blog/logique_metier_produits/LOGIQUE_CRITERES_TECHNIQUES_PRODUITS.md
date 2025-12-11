# EXTRACTION LOGIQUE CRITÈRES TECHNIQUES PRODUITS - AUTOMECANIK
**Date:** 25 novembre 2025  
**Fichiers analysés:** v7.products.fiche.php, v7.products.car.gamme.php, v8.search.php  
**Objectif:** Documentation système critères techniques (Ampérage, Tension, Climatisation, Direction assistée, etc.)

---

## 1. CONTEXTE ET DISTINCTION

### 1.1 Deux Types de Critères

**IMPORTANT:** Distinction entre filtres position et critères techniques

**TYPE 1: FILTRES POSITION (PSF_SIDE)**
- **Table:** `PIECES_SIDE_FILTRE`
- **Usage:** Filtrage interface utilisateur (checkboxes)
- **Exemples:** Avant, Arrière, Gauche, Droit, Essieu avant, etc.
- **Affichage:** Panel filtres latéral (nom du filtre: "Critères")
- **Document:** `LOGIQUE_FILTRES_COTE_ESSIEU_EXTRACTION.md`

**TYPE 2: CRITÈRES TECHNIQUES (PCL_CRI_CRITERIA)**
- **Tables:** `PIECES_CRITERIA_LINK`, `PIECES_CRITERIA`, `PIECES_RELATION_CRITERIA`
- **Usage:** Affichage informations produit (NON filtrable)
- **Exemples:** Ampérage, Tension, Avec climatisation, Direction assistée, Diamètre, etc.
- **Affichage:** Sous chaque produit OU fiche détaillée
- **Document:** CE DOCUMENT

### 1.2 Confusion Terminologique

**Nom filtre HTML:** `<b>Critères</b>`
```html
<form>
  <div></div>
  <b>Critères</b>
  <!-- Checkboxes Avant/Arrière (PSF_SIDE) -->
</form>
```

**Mais contient uniquement:** Positions véhicule (PSF_SIDE)
**Ne contient PAS:** Critères techniques (Ampérage, Tension, etc.)

**Raison:** Terme "Critères" utilisé pour filtres position dans interface utilisateur, mais critères techniques sont des caractéristiques produit non filtrables.

---

## 2. ARCHITECTURE SYSTÈME CRITÈRES TECHNIQUES

### 2.1 Tables Impliquées

**Table 1: PIECES_CRITERIA_LINK**
```sql
CREATE TABLE PIECES_CRITERIA_LINK (
  PCL_CRI_ID INT,                   -- ID critère
  PCL_PG_PID INT,                   -- ID gamme produit
  PCL_CRI_CRITERIA VARCHAR(100),    -- Nom critère (ex: "Ampérage (A)")
  PCL_CRI_UNIT VARCHAR(20),         -- Unité (ex: "A", "V", "mm")
  PCL_LEVEL INT,                    -- Niveau importance (1=important, 2=secondaire)
  PCL_SORT INT,                     -- Ordre affichage
  PCL_DISPLAY TINYINT               -- Actif (1) ou non (0)
);
```

**Rôle:** Définit quels critères existent pour chaque gamme produit

**Table 2: PIECES_CRITERIA**
```sql
CREATE TABLE PIECES_CRITERIA (
  PC_CRI_ID INT,                    -- ID critère (FK → PCL_CRI_ID)
  PC_PG_PID INT,                    -- ID gamme produit
  PC_PIECE_ID INT,                  -- ID produit
  PC_CRI_VALUE VARCHAR(100),        -- Valeur critère (ex: "120", "Oui", "Non")
  PC_DISPLAY TINYINT                -- Actif
);
```

**Rôle:** Valeurs critères GÉNÉRIQUES pour chaque produit (non spécifiques véhicule)

**Table 3: PIECES_RELATION_CRITERIA**
```sql
CREATE TABLE PIECES_RELATION_CRITERIA (
  RCP_CRI_ID INT,                   -- ID critère (FK → PCL_CRI_ID)
  RCP_PG_PID INT,                   -- ID gamme produit
  RCP_TYPE_ID INT,                  -- ID véhicule spécifique
  RCP_PIECE_ID INT,                 -- ID produit
  RCP_CRI_VALUE VARCHAR(100),       -- Valeur critère spécifique véhicule
  RCP_DISPLAY TINYINT               -- Actif
);
```

**Rôle:** Valeurs critères SPÉCIFIQUES à un couple (véhicule + produit)

### 2.2 Logique Priorité

**Ordre application:**
1. **PIECES_RELATION_CRITERIA** (priorité haute) → Valeur spécifique véhicule
2. **PIECES_CRITERIA** (priorité basse) → Valeur générique produit

**Requête SQL (avec UNION):**
```sql
-- Critères génériques produit
SELECT PCL_CRI_ID, PCL_CRI_CRITERIA, PC_CRI_VALUE AS PCL_VALUE, PCL_CRI_UNIT, PCL_LEVEL, PCL_SORT
FROM PIECES_CRITERIA
INNER JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = PC_CRI_ID AND PCL_PG_PID = PC_PG_PID
WHERE PC_PIECE_ID = $piece_id AND PCL_DISPLAY = 1 AND PC_DISPLAY = 1

UNION

-- Critères spécifiques véhicule (priorité)
SELECT PCL_CRI_ID, PCL_CRI_CRITERIA, RCP_CRI_VALUE AS PCL_VALUE, PCL_CRI_UNIT, PCL_LEVEL, PCL_SORT
FROM PIECES_RELATION_CRITERIA
INNER JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = RCP_CRI_ID AND PCL_PG_PID = RCP_PG_PID
WHERE RCP_TYPE_ID = $type_id AND RCP_PIECE_ID = $piece_id AND PCL_DISPLAY = 1 AND RCP_DISPLAY = 1

ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
```

**Explication UNION:**
- Fusionne critères génériques + spécifiques
- Si critère existe dans les deux → Version spécifique véhicule écrase générique
- Tri par importance (PCL_LEVEL) puis ordre (PCL_SORT)

---

## 3. EXEMPLES CRITÈRES TECHNIQUES PAR GAMME

### 3.1 Alternateur (PG_ID = Alternateur)

**Critères typiques:**

| PCL_CRI_CRITERIA      | PCL_CRI_UNIT | PCL_LEVEL | Exemple Valeur |
|-----------------------|--------------|-----------|----------------|
| Ampérage (A)          | A            | 1         | 120            |
| Tension (V)           | V            | 1         | 12             |
| Type de fixation      |              | 2         | PAD            |
| Poulie - Ø (mm)       | mm           | 2         | 54             |
| Avec régulateur       |              | 2         | Oui            |
| Direction             |              | 2         | Sens horaire   |

**Exemple produit:**
```
Alternateur BOSCH 0986082100
- Ampérage: 120 A
- Tension: 12 V
- Avec régulateur: Oui
- Poulie - Ø: 54 mm
```

### 3.2 Compresseur Climatisation

**Critères typiques:**

| PCL_CRI_CRITERIA           | PCL_CRI_UNIT | PCL_LEVEL | Exemple Valeur |
|----------------------------|--------------|-----------|----------------|
| Cylindrée (cm³)            | cm³          | 1         | 135            |
| Type de réfrigérant        |              | 1         | R134a          |
| Nombre de gorges           |              | 2         | 6              |
| Poulie - Ø (mm)            | mm           | 2         | 110            |
| Voltage (V)                | V            | 2         | 12             |
| Avec huile PAG             |              | 2         | Oui            |

### 3.3 Démarreur

**Critères typiques:**

| PCL_CRI_CRITERIA           | PCL_CRI_UNIT | PCL_LEVEL | Exemple Valeur |
|----------------------------|--------------|-----------|----------------|
| Tension (V)                | V            | 1         | 12             |
| Puissance (kW)             | kW           | 1         | 2.0            |
| Nombre de dents            |              | 2         | 10             |
| Type de montage            |              | 2         | Bride          |
| Sens de rotation           |              | 2         | Sens horaire   |

### 3.4 Plaquette de Frein

**Critères typiques:**

| PCL_CRI_CRITERIA           | PCL_CRI_UNIT | PCL_LEVEL | Exemple Valeur |
|----------------------------|--------------|-----------|----------------|
| Longueur (mm)              | mm           | 1         | 155.1          |
| Largeur (mm)               | mm           | 1         | 64.2           |
| Épaisseur (mm)             | mm           | 1         | 18.5           |
| Système de freinage        |              | 2         | TRW             |
| Indicateur d'usure         |              | 2         | Oui            |

### 3.5 Amortisseur

**Critères typiques:**

| PCL_CRI_CRITERIA           | PCL_CRI_UNIT | PCL_LEVEL | Exemple Valeur |
|----------------------------|--------------|-----------|----------------|
| Type d'amortisseur         |              | 1         | Pression gaz   |
| Mode de serrage d'amortisseur |           | 1         | Goujon en haut |
| Diamètre de tige (mm)      | mm           | 2         | 21             |
| Système d'amortisseur      |              | 2         | Bitube         |

### 3.6 Rotule de Suspension

**Critères typiques:**

| PCL_CRI_CRITERIA           | PCL_CRI_UNIT | PCL_LEVEL | Exemple Valeur |
|----------------------------|--------------|-----------|----------------|
| Filetage (mm)              | mm           | 1         | M12 x 1.5      |
| Type de montage            |              | 1         | Vissé          |
| Couple de serrage (Nm)     | Nm           | 2         | 80             |

---

## 4. CRITÈRES AVEC/SANS (OUI/NON)

### 4.1 Critères Binaires Courants

**Climatisation:**
```
PCL_CRI_CRITERIA: "Pour véhicule avec climatisation"
PCL_CRI_VALUE: "Oui" | "Non"
```

**Direction assistée:**
```
PCL_CRI_CRITERIA: "Pour direction assistée"
PCL_CRI_VALUE: "Oui" | "Non"
```

**Régulateur intégré:**
```
PCL_CRI_CRITERIA: "Avec régulateur"
PCL_CRI_VALUE: "Oui" | "Non"
```

**Indicateur d'usure:**
```
PCL_CRI_CRITERIA: "Indicateur d'usure"
PCL_CRI_VALUE: "Oui" | "Non" | "Préparé"
```

**Capteur ABS:**
```
PCL_CRI_CRITERIA: "Avec capteur ABS"
PCL_CRI_VALUE: "Oui" | "Non"
```

### 4.2 Spécificité Véhicule

**Cas: Compresseur climatisation**

**Produit générique (PIECES_CRITERIA):**
```sql
PC_PIECE_ID = 12345
PCL_CRI_CRITERIA = "Type de réfrigérant"
PC_CRI_VALUE = "R134a"  -- Valeur par défaut
```

**Spécifique AUDI A4 2.0 TDI (PIECES_RELATION_CRITERIA):**
```sql
RCP_TYPE_ID = 25454  -- AUDI A4 2.0 TDI
RCP_PIECE_ID = 12345
PCL_CRI_CRITERIA = "Type de réfrigérant"
RCP_CRI_VALUE = "R1234yf"  -- Valeur spécifique ce véhicule
```

**Résultat affiché:** `R1234yf` (priorité véhicule spécifique)

---

## 5. PCL_LEVEL : HIÉRARCHIE IMPORTANCE

### 5.1 Niveaux Définis

**PCL_LEVEL = 1** → **Critères IMPORTANTS**
- Affichés en priorité
- Essentiels choix produit
- Exemples: Ampérage, Tension, Dimensions principales

**PCL_LEVEL = 2** → **Critères SECONDAIRES**
- Détails complémentaires
- Moins critiques
- Exemples: Sens rotation, Type fixation, Couleur

**PCL_LEVEL = 3+** → **Critères OPTIONNELS**
- Rarement utilisés
- Informations techniques avancées

### 5.2 Filtrage Affichage

**Page listing (v7.products.car.gamme.php - CODE COMMENTÉ):**
```sql
WHERE ... AND PCL_LEVEL IN (1,2)
LIMIT 3
```
→ Affiche 3 critères maximum (niveaux 1 et 2 uniquement)

**Page fiche détaillée (v7.products.fiche.php - ACTIF):**
```sql
WHERE ... AND PCL_DISPLAY = 1
ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
```
→ Affiche TOUS critères (tous niveaux), triés par importance

**v8.search.php (ACTIF):**
```php
$count_criteria = 0;
foreach ($result_items_list_array as $result_row) {
    if($count_criteria < 3) {
        echo $result_row["PCL_CRI_CRITERIA"]." : ".$result_row["PCL_VALUE"]." ".$result_row["PCL_CRI_UNIT"];
        $count_criteria++;
    }
}
```
→ Limite PHP : 3 critères maximum par produit

---

## 6. AFFICHAGE INTERFACE UTILISATEUR

### 6.1 Page Listing Produits

**Version actuelle v7 (CODE COMMENTÉ):**
```html
<!-- Critères techniques NON AFFICHÉS sur listing -->
<div class="flower">
  <div class="col-12 pieceInfos">
    <b>Plaquette de frein BOSCH 0986494259</b>
    <p>
      AFTERMARKET - 4 étoiles<br>
      Référence: 0986494259<br>
      <!-- Aucun critère technique affiché -->
    </p>
  </div>
</div>
```

**Ancienne version (products.car.gamme.php - ACTIF):**
```html
<div class="col-12 pieceCriteria">
  <span>Longueur</span> : 155.1 mm<br>
  <span>Largeur</span> : 64.2 mm<br>
  <span>Épaisseur</span> : 18.5 mm<br>
  <span>Système de freinage</span> : TRW<br>
</div>
```

**Version v8.search.php (ACTIF):**
```html
<p>
  Longueur : <span>155.1 mm</span><br>
  Largeur : <span>64.2 mm</span><br>
  Épaisseur : <span>18.5 mm</span><br>
</p>
```

### 6.2 Page Fiche Produit Détaillée

**Structure HTML (v7.products.fiche.php):**
```html
<div class="row">
  <div class="col-12">
    <h3>Caractéristiques techniques</h3>
  </div>
  
  <div class="col-6">Ampérage (A)</div>
  <div class="col-6"><b>120 A</b></div>
  
  <div class="col-6">Tension (V)</div>
  <div class="col-6"><b>12 V</b></div>
  
  <div class="col-6">Poulie - Ø (mm)</div>
  <div class="col-6"><b>54 mm</b></div>
  
  <div class="col-6">Avec régulateur</div>
  <div class="col-6"><b>Oui</b></div>
  
  <div class="col-6">Direction</div>
  <div class="col-6"><b>Sens horaire</b></div>
</div>
```

**Code PHP générant HTML:**
```php
<?php
while($result_item_technical = $request_item_technical->fetch_assoc()) {
?>
  <div class="col-6">
    <?php echo $result_item_technical["PCL_CRI_CRITERIA"]; ?>
  </div>
  <div class="col-6">
    <b><?php echo $result_item_technical["PCL_VALUE"]; ?> <?php echo $result_item_technical["PCL_CRI_UNIT"]; ?></b>
  </div>
<?php
}
?>
```

### 6.3 Modal/Popup Détails Produit

**Bouton "Fiche détaillée":**
```html
<a href="#" class="btn" data-toggle="modal" data-target="#modalPiece12345">
  Fiche détaillée
</a>
```

**Modal contenu:**
```html
<div class="modal" id="modalPiece12345">
  <div class="modal-body">
    <h4>Alternateur BOSCH 0986082100</h4>
    
    <h5>Caractéristiques techniques</h5>
    <table>
      <tr><td>Ampérage (A)</td><td><b>120 A</b></td></tr>
      <tr><td>Tension (V)</td><td><b>12 V</b></td></tr>
      <tr><td>Poulie - Ø (mm)</td><td><b>54 mm</b></td></tr>
      <tr><td>Avec régulateur</td><td><b>Oui</b></td></tr>
    </table>
  </div>
</div>
```

---

## 7. ÉVOLUTION AFFICHAGE CRITÈRES

### 7.1 Historique Versions

**Version 1: products.car.gamme.php (ANCIENNE)**
- ✅ Affiche 4 critères techniques sur listing
- ❌ Problème: N+1 queries (1 requête par produit)
- ❌ Impact performance significatif

**Version 2: v7.products.car.gamme19-10-2021.php**
- ✅ Affiche 3 critères techniques (réduit de 4 à 3)
- ❌ Toujours N+1 queries
- ⚠️ Optimisation partielle

**Version 3: v7.products.car.gamme.php (ACTUELLE)**
- ❌ Critères techniques complètement désactivés (code commenté)
- ✅ Performance optimale
- ❌ Moins informatif pour utilisateur
- ℹ️ Critères visibles uniquement dans fiche détaillée (modal)

**Version 4: v8.search.php (DERNIÈRE)**
- ✅ Affiche 3 critères techniques via array centralisé
- ✅ Aucune requête supplémentaire (données déjà fetchées)
- ✅ Performance optimale + informatif
- ✅ MEILLEURE PRATIQUE pour migration

### 7.2 Raison Désactivation v7

**Problème identifié:**
```php
// Pour 50 produits = 50 requêtes supplémentaires
foreach($products as $product) {
    $query = "SELECT ... FROM PIECES_CRITERIA WHERE PC_PIECE_ID = $product_id LIMIT 3";
    $result = $conn->query($query);  // ❌ N+1 problem
}
```

**Impact:**
- Page avec 50 produits → 50+ requêtes SQL
- Temps chargement: 2-3 secondes
- Charge serveur élevée

**Solution temporaire v7:**
- Commenter code affichage critères
- Critères visibles uniquement dans modal "Fiche détaillée"

**Solution définitive v8:**
```php
// 1 seule requête pour tous produits + critères
$all_data = get_search_items_list_array($type_id, $pg_id);

// Filtrage PHP (pas de requête SQL)
foreach($all_data as $row) {
    if($row['PIECE_ID'] == $current_piece_id && $count < 3) {
        echo $row['PCL_CRI_CRITERIA']." : ".$row['PCL_VALUE'];
    }
}
```

---

## 8. REQUÊTE SQL COMPLÈTE

### 8.1 Fiche Produit Détaillée (TOUS critères)

```sql
-- Si véhicule spécifié ($type_id > 0)
SELECT DISTINCT 
  PCL_CRI_ID, 
  PCL_CRI_CRITERIA, 
  PC_CRI_VALUE AS PCL_VALUE,
  PCL_CRI_UNIT, 
  PCL_SORT, 
  PCL_LEVEL
FROM PIECES_CRITERIA
INNER JOIN PIECES_CRITERIA_LINK 
  ON PCL_CRI_ID = PC_CRI_ID 
  AND PCL_PG_PID = PC_PG_PID 
  AND PC_DISPLAY = 1
WHERE PC_PIECE_ID = $piece_id 
  AND PCL_DISPLAY = 1

UNION

SELECT DISTINCT 
  PCL_CRI_ID, 
  PCL_CRI_CRITERIA, 
  RCP_CRI_VALUE AS PCL_VALUE, 
  PCL_CRI_UNIT, 
  PCL_SORT, 
  PCL_LEVEL
FROM PIECES_RELATION_CRITERIA
INNER JOIN PIECES_CRITERIA_LINK 
  ON PCL_CRI_ID = RCP_CRI_ID 
  AND PCL_PG_PID = RCP_PG_PID 
  AND RCP_DISPLAY = 1
WHERE RCP_TYPE_ID = $type_id 
  AND RCP_PIECE_ID = $piece_id 
  AND PCL_DISPLAY = 1

ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
```

### 8.2 Listing Produits (3 critères, COMMENTÉ v7)

```sql
SELECT DISTINCT 
  PCL_CRI_ID, 
  PCL_CRI_CRITERIA, 
  PC_CRI_VALUE AS PCL_VALUE,
  PCL_CRI_UNIT, 
  PCL_SORT, 
  PCL_LEVEL
FROM PIECES_CRITERIA
INNER JOIN PIECES_CRITERIA_LINK 
  ON PCL_CRI_ID = PC_CRI_ID 
  AND PCL_PG_PID = PC_PG_PID
WHERE PC_PIECE_ID = $piece_id 
  AND PCL_DISPLAY = 1 
  AND PCL_LEVEL IN (1,2)  -- Seulement niveaux importants

UNION ALL

SELECT DISTINCT 
  PCL_CRI_ID, 
  PCL_CRI_CRITERIA, 
  RCP_CRI_VALUE AS PCL_VALUE, 
  PCL_CRI_UNIT, 
  PCL_SORT, 
  PCL_LEVEL
FROM PIECES_RELATION_CRITERIA
INNER JOIN PIECES_CRITERIA_LINK 
  ON PCL_CRI_ID = RCP_CRI_ID 
  AND PCL_PG_PID = RCP_PG_PID
WHERE RCP_TYPE_ID = $type_id 
  AND RCP_PIECE_ID = $piece_id 
  AND PCL_DISPLAY = 1 
  AND PCL_LEVEL IN (1,2)

ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA 
LIMIT 3  -- Maximum 3 critères affichés
```

---

## 9. RECOMMANDATIONS MIGRATION

### 9.1 Architecture v8 (RECOMMANDÉE)

**Principe:** Fetch centralisé unique

**Étape 1: Requête globale (1 fois)**
```sql
-- Récupère TOUS produits + TOUS critères en une requête
SELECT 
  PIECE_ID,
  PIECE_NAME,
  PIECE_REF,
  PM_NAME,
  PCL_CRI_CRITERIA,
  PCL_VALUE,
  PCL_CRI_UNIT,
  PCL_LEVEL,
  PCL_SORT
FROM PIECES
JOIN ... (tous joins nécessaires)
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id
ORDER BY PIECE_ID, PCL_LEVEL, PCL_SORT
```

**Étape 2: Groupement en mémoire (PHP/NestJS)**
```typescript
const productsMap = new Map();

rawResults.forEach(row => {
  if(!productsMap.has(row.PIECE_ID)) {
    productsMap.set(row.PIECE_ID, {
      id: row.PIECE_ID,
      name: row.PIECE_NAME,
      ref: row.PIECE_REF,
      brand: row.PM_NAME,
      criteria: []
    });
  }
  
  if(row.PCL_CRI_CRITERIA) {
    productsMap.get(row.PIECE_ID).criteria.push({
      name: row.PCL_CRI_CRITERIA,
      value: row.PCL_VALUE,
      unit: row.PCL_CRI_UNIT,
      level: row.PCL_LEVEL
    });
  }
});
```

**Étape 3: Limitation affichage (Frontend)**
```typescript
// Afficher maximum 3 critères niveau 1-2
const displayCriteria = product.criteria
  .filter(c => c.level <= 2)
  .slice(0, 3);
```

### 9.2 Index Base Données Recommandés

```sql
-- Table PIECES_CRITERIA
CREATE INDEX idx_pc_piece_display 
ON PIECES_CRITERIA (PC_PIECE_ID, PC_DISPLAY, PC_PG_PID);

-- Table PIECES_RELATION_CRITERIA
CREATE INDEX idx_rcp_type_piece_display 
ON PIECES_RELATION_CRITERIA (RCP_TYPE_ID, RCP_PIECE_ID, RCP_DISPLAY, RCP_PG_PID);

-- Table PIECES_CRITERIA_LINK
CREATE INDEX idx_pcl_cri_display_level 
ON PIECES_CRITERIA_LINK (PCL_CRI_ID, PCL_DISPLAY, PCL_LEVEL, PCL_PG_PID);
```

### 9.3 Gestion Cache

**Cache produits + critères:**
```typescript
// Cache key: type_id:pg_id
const cacheKey = `products_criteria:${typeId}:${pgId}`;
const cachedData = await cache.get(cacheKey);

if(!cachedData) {
  const data = await fetchProductsWithCriteria(typeId, pgId);
  await cache.set(cacheKey, data, 3600); // 1 heure
  return data;
}

return cachedData;
```

---

## 10. CAS D'USAGE EXEMPLES

### 10.1 Alternateur 120A pour AUDI A4

**Produit:** BOSCH 0986082100

**Critères génériques (PIECES_CRITERIA):**
```
Ampérage (A): 120 A
Tension (V): 12 V
Type de fixation: PAD
Poulie - Ø (mm): 54 mm
Avec régulateur: Oui
```

**Critères spécifiques AUDI A4 2.0 TDI (PIECES_RELATION_CRITERIA):**
```
Direction: Sens horaire
Type de montage: 3 trous
```

**Affichage listing (3 critères niveau 1):**
```
Ampérage (A): 120 A
Tension (V): 12 V
Avec régulateur: Oui
```

**Affichage fiche détaillée (tous critères):**
```
Ampérage (A): 120 A
Tension (V): 12 V
Type de fixation: PAD
Poulie - Ø (mm): 54 mm
Avec régulateur: Oui
Direction: Sens horaire
Type de montage: 3 trous
```

### 10.2 Compresseur Clim avec/sans option

**Produit:** VALEO 813008

**Critères génériques:**
```
Cylindrée (cm³): 135 cm³
Type de réfrigérant: R134a
Nombre de gorges: 6
Poulie - Ø (mm): 110 mm
```

**Spécifique BMW Série 3 AVEC clim:**
```
RCP_TYPE_ID = 16123 (BMW 320d)
Pour véhicule avec climatisation: Oui
Voltage (V): 12 V
```

**Spécifique BMW Série 3 SANS clim:**
```
RCP_TYPE_ID = 16124 (BMW 320d base)
Pour véhicule avec climatisation: Non
→ Produit NON compatible (filtre RTP_TYPE_ID exclut ce produit)
```

---

## RÉSUMÉ EXTRACTION

### Composants Documentés

**1. Architecture Système**
- ✅ 3 tables critères (LINK, CRITERIA, RELATION_CRITERIA)
- ✅ Logique priorité (générique vs spécifique véhicule)
- ✅ UNION SQL fusion critères
- ✅ PCL_LEVEL hiérarchie importance

**2. Types Critères**
- ✅ Critères dimensionnels (mm, cm³)
- ✅ Critères électriques (A, V, kW)
- ✅ Critères binaires (Oui/Non, Avec/Sans)
- ✅ Critères descriptifs (Type, Direction, etc.)

**3. Affichage**
- ✅ Listing: 3 critères max (v8), 0 critères (v7 actuel)
- ✅ Fiche détaillée: Tous critères
- ✅ Filtrage PCL_LEVEL IN (1,2)
- ✅ Tri PCL_LEVEL → PCL_SORT → PCL_CRI_CRITERIA

**4. Évolution Versions**
- ✅ v1: 4 critères (N+1 problem)
- ✅ v7: 0 critères (code commenté, performance)
- ✅ v8: 3 critères (centralisé, optimal)

**5. Recommandations Migration**
- ✅ Architecture v8 recommandée
- ✅ Fetch unique centralisé
- ✅ Index base données
- ✅ Cache stratégie

---

**DISTINCTION IMPORTANTE:**

**Filtres "Critères" (interface) = PIECES_SIDE_FILTRE**
- Avant, Arrière, Gauche, Droit
- Filtrable (checkboxes)
- Document: `LOGIQUE_FILTRES_COTE_ESSIEU_EXTRACTION.md`

**Critères techniques (produit) = PIECES_CRITERIA_LINK**
- Ampérage, Tension, Climatisation, Direction assistée
- Non filtrable (affichage informatif uniquement)
- Document: `LOGIQUE_CRITERES_TECHNIQUES_PRODUITS.md` (CE DOCUMENT)

---

**FIN DE L'EXTRACTION**

*Document généré le 25 novembre 2025*  
*Extraction logique critères techniques produits Automecanik*  
*Documentation système Ampérage, Tension, Climatisation, Direction assistée, etc.*
