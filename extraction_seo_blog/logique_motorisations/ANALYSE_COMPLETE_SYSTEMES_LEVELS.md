# ANALYSE COMPLÈTE DES SYSTÈMES DE NIVEAUX (LEVELS) - AUTOMECANIK
**Date:** 1er décembre 2025  
**Objectif:** Documentation exhaustive de tous les systèmes de hiérarchisation par niveaux

---

## 1. VUE D'ENSEMBLE DES SYSTÈMES DE NIVEAUX

### 1.1 Identification des Systèmes

**4 systèmes de niveaux identifiés dans la base de données :**

| Système | Table | Colonne | Usage | Valeurs | Objectif |
|---------|-------|---------|-------|---------|----------|
| **1. CGC_LEVEL** | `__CROSS_GAMME_CAR_NEW` | `CGC_LEVEL` | Curation véhicules par gamme | 1, 2, 3 | Prioriser véhicules affichés selon type page |
| **2. PCL_LEVEL** | `PIECES_CRITERIA_LINK` | `PCL_LEVEL` | Hiérarchie critères techniques | 1, 2 | Prioriser critères importants vs secondaires |
| **3. PG_LEVEL** | `PIECES_GAMME` | `PG_LEVEL` | Catégorisation gammes produits | 1, 2 | Distinguer gammes principales vs sous-catégories |
| **4. FM_LEVEL** | `___FOOTER_MENU` | `FM_LEVEL` | Organisation menu footer | 1, 2 | Séparer colonnes footer (politiques vs légal) |

### 1.2 Conclusion Niveaux 4 et 5

**❌ AUCUN niveau 4 ou 5 n'existe dans le code actuel**

**Analyse exhaustive effectuée :**
- ✅ Tous fichiers PHP scannés
- ✅ Toutes requêtes SQL analysées
- ✅ Tous usages de LEVEL vérifiés

**Résultat :** Les systèmes utilisent uniquement les niveaux 1, 2 et exceptionnellement 3.

---

## 2. SYSTÈME 1 : CGC_LEVEL (Cross-Référence Gamme ↔ Véhicules)

### 2.1 Vue d'Ensemble

**Table :** `__CROSS_GAMME_CAR_NEW`

**Objectif :** Gérer quels véhicules sont affichés pour chaque gamme de produits, avec priorisation selon le type de page.

**Colonnes table :**
```sql
CREATE TABLE __CROSS_GAMME_CAR_NEW (
  CGC_ID INT AUTO_INCREMENT PRIMARY KEY,   -- ID unique (ordre insertion)
  CGC_PG_ID INT,                            -- ID gamme produit (FK PIECES_GAMME)
  CGC_TYPE_ID INT,                          -- ID motorisation (FK AUTO_TYPE)
  CGC_LEVEL TINYINT                         -- Niveau priorité (1, 2, 3)
);
```

### 2.2 CGC_LEVEL = 1 (Priorité HAUTE)

**Usage :** Pages gamme produits - Section "Motorisations les plus consultées"

**Fichiers concernés :**
- `v7.products.gamme.php`
- `products.gamme.php`
- `v7.products.gamme*.php`

**Requête type :**
```sql
SELECT DISTINCT 
  CGC_TYPE_ID,
  TYPE_NAME, TYPE_POWER_PS, TYPE_YEAR_FROM, TYPE_YEAR_TO,
  MODELE_NAME, MODELE_ALIAS,
  MARQUE_NAME, MARQUE_ALIAS
FROM __CROSS_GAMME_CAR_NEW 
JOIN AUTO_TYPE ON TYPE_ID = CGC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
WHERE CGC_PG_ID = $pg_id 
  AND TYPE_DISPLAY = 1 
  AND MODELE_DISPLAY = 1 
  AND MARQUE_DISPLAY = 1
  AND CGC_LEVEL = 1                         -- ⭐ NIVEAU 1 UNIQUEMENT
GROUP BY TYPE_MODELE_ID 
ORDER BY CGC_ID, MODELE_NAME, TYPE_NAME
```

**Affichage :**
```html
<div class="container-fluid">
  <h2>Les motorisations les plus consultées pour Kit d'embrayage</h2>
  
  <div class="carousel">
    <!-- Véhicule niveau 1 -->
    <div class="item">
      <img src="renault-clio.webp" alt="RENAULT Clio">
      <h3>RENAULT Clio 1.5 dCi 75 ch</h3>
      <p>de 2005 à 2012</p>
      <a href="/pieces/kit-d-embrayage-479/renault-5/clio-11234/1-5-dci-15678.html">
        Voir les pièces
      </a>
    </div>
    
    <!-- Véhicule niveau 1 -->
    <div class="item">
      <img src="peugeot-206.webp" alt="PEUGEOT 206">
      <h3>PEUGEOT 206 1.4 HDi 68 ch</h3>
      <p>de 2001 à 2009</p>
      <a href="/pieces/kit-d-embrayage-479/peugeot-4/206-4028/1-4-hdi-12890.html">
        Voir les pièces
      </a>
    </div>
  </div>
</div>
```

**Critères sélection niveau 1 :**
- ✅ Volume de ventes élevé
- ✅ Popularité modèle en France
- ✅ Diversité marques (ne pas afficher que Renault)
- ✅ Pertinence pour la gamme
- ✅ Disponibilité pièces en stock
- ✅ Curation éditoriale manuelle

**Exemple concret :**
```
Gamme : Kit d'embrayage (PG_ID = 479)

Niveau 1 (affichés) :
- RENAULT Clio 1.5 dCi
- PEUGEOT 206 1.4 HDi
- CITROËN C3 1.6 HDi
- VOLKSWAGEN Golf 1.9 TDI
- FORD Focus 1.6 TDCi
```

### 2.3 CGC_LEVEL = 2 (Priorité MOYENNE)

**Usage :** Pages marque constructeur

**Fichiers concernés :**
- `v7.constructeurs.marque.php`
- `constructeurs.marque.php`
- `v7.blog.constructeurs.concept.php`
- `blog.constructeurs.concept.php`

**Requête type :**
```sql
SELECT DISTINCT 
  CGC_TYPE_ID,
  TYPE_NAME, TYPE_POWER_PS,
  MODELE_NAME, MODELE_ALIAS,
  PG_NAME, PG_ALIAS
FROM __CROSS_GAMME_CAR_NEW 
JOIN AUTO_TYPE ON TYPE_ID = CGC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN PIECES_GAMME ON PG_ID = CGC_PG_ID
WHERE MODELE_MARQUE_ID = $marque_id
  AND TYPE_DISPLAY = 1
  AND PG_DISPLAY = 1
  AND CGC_LEVEL = 2                         -- ⭐ NIVEAU 2 UNIQUEMENT
ORDER BY MODELE_NAME, TYPE_NAME
LIMIT 50
```

**Affichage :**
```html
<div class="container">
  <h1>Pièces détachées RENAULT</h1>
  
  <h2>Véhicules RENAULT populaires</h2>
  
  <div class="row">
    <!-- Véhicule niveau 2 -->
    <div class="col-md-4">
      <h3>RENAULT Clio III 1.5 dCi</h3>
      <ul>
        <li><a href="/pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html">Kit d'embrayage</a></li>
        <li><a href="/pieces/plaquette-de-frein-402/renault-5/clio-iii-5010/1-5-dci-16789.html">Plaquette de frein</a></li>
        <li><a href="/pieces/disque-de-frein-401/renault-5/clio-iii-5010/1-5-dci-16789.html">Disque de frein</a></li>
      </ul>
    </div>
    
    <!-- Véhicule niveau 2 -->
    <div class="col-md-4">
      <h3>RENAULT Mégane II 1.9 dCi</h3>
      <ul>
        <li><a href="/pieces/kit-d-embrayage-479/renault-5/megane-ii-5009/1-9-dci-16788.html">Kit d'embrayage</a></li>
        <li><a href="/pieces/filtre-a-huile-408/renault-5/megane-ii-5009/1-9-dci-16788.html">Filtre à huile</a></li>
      </ul>
    </div>
  </div>
</div>
```

**Différence avec niveau 1 :**
- Affichage sur page marque (pas page gamme)
- Plus de véhicules affichés (jusqu'à 50)
- Organisation par modèle
- Liens vers plusieurs gammes par véhicule

**Exemple concret :**
```
Marque : RENAULT (MARQUE_ID = 5)

Niveau 2 (affichés sur page marque) :
- RENAULT Clio III 1.5 dCi
- RENAULT Mégane II 1.9 dCi
- RENAULT Scénic II 1.5 dCi
- RENAULT Kangoo 1.5 dCi
- RENAULT Laguna II 2.0 dCi
```

### 2.4 CGC_LEVEL = 3 (Priorité BASSE)

**Usage :** Pages fiche motorisation/type véhicule

**Fichiers concernés :**
- `v7.constructeurs.type.php`
- `constructeurs.type.php`

**Requête type :**
```sql
SELECT DISTINCT 
  CGC_PG_ID,
  PG_NAME, PG_ALIAS, PG_PIC,
  COUNT(DISTINCT PIECE_ID) AS NB_PIECES
FROM __CROSS_GAMME_CAR_NEW 
JOIN PIECES_GAMME ON PG_ID = CGC_PG_ID
JOIN PIECES_RELATION_TYPE ON RTP_PG_ID = PG_ID AND RTP_TYPE_ID = CGC_TYPE_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID AND PIECE_DISPLAY = 1
WHERE CGC_TYPE_ID = $type_id
  AND PG_DISPLAY = 1
  AND CGC_LEVEL = 3                         -- ⭐ NIVEAU 3 UNIQUEMENT
GROUP BY PG_ID
ORDER BY PG_NAME
LIMIT 48
```

**Affichage :**
```html
<div class="container">
  <h1>Pièces pour RENAULT Clio III 1.5 dCi 75 ch (2005-2012)</h1>
  
  <h2>Toutes les pièces disponibles</h2>
  
  <div class="row">
    <!-- Gamme niveau 3 -->
    <div class="col-md-3">
      <a href="/pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html">
        <img src="kit-embrayage.webp" alt="Kit d'embrayage">
        <h3>Kit d'embrayage</h3>
        <p>142 pièces disponibles</p>
      </a>
    </div>
    
    <!-- Gamme niveau 3 -->
    <div class="col-md-3">
      <a href="/pieces/plaquette-de-frein-402/renault-5/clio-iii-5010/1-5-dci-16789.html">
        <img src="plaquette-frein.webp" alt="Plaquette de frein">
        <h3>Plaquette de frein</h3>
        <p>89 pièces disponibles</p>
      </a>
    </div>
  </div>
</div>
```

**Différence avec niveaux 1 et 2 :**
- Affichage sur page motorisation (pas page gamme ni marque)
- Liste TOUTES les gammes compatibles avec ce véhicule
- Affichage exhaustif (jusqu'à 48 gammes)
- Comptage produits par gamme

**Exemple concret :**
```
Véhicule : RENAULT Clio III 1.5 dCi (TYPE_ID = 16789)

Niveau 3 (toutes gammes compatibles) :
- Kit d'embrayage (142 pièces)
- Plaquette de frein (89 pièces)
- Disque de frein (67 pièces)
- Filtre à huile (34 pièces)
- Filtre à air (28 pièces)
- Amortisseur (156 pièces)
- ... (48 gammes au total)
```

### 2.5 Logique Globale CGC_LEVEL

**Principe hiérarchique :**

```
┌─────────────────────────────────────────────────────────────┐
│                    BASE DE DONNÉES                          │
│                                                              │
│  __CROSS_GAMME_CAR_NEW                                      │
│  ┌────────────┬────────────┬───────────────┐               │
│  │ CGC_PG_ID  │ CGC_TYPE_ID│  CGC_LEVEL    │               │
│  ├────────────┼────────────┼───────────────┤               │
│  │    479     │   16789    │      1        │ ← Clio dCi    │
│  │    479     │   16790    │      1        │ ← 206 HDi     │
│  │    479     │   16791    │      2        │ ← Mégane dCi  │
│  │    479     │   16792    │      3        │ ← Scénic dCi  │
│  └────────────┴────────────┴───────────────┘               │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    AFFICHAGE SITE                           │
│                                                              │
│  Page gamme (v7.products.gamme.php)                        │
│  WHERE CGC_LEVEL = 1                                        │
│  → Carousel "Motorisations les plus consultées"            │
│  → Affiche : Clio dCi, 206 HDi (niveau 1 uniquement)      │
│                                                              │
│  Page marque (v7.constructeurs.marque.php)                 │
│  WHERE CGC_LEVEL = 2                                        │
│  → Liste véhicules populaires RENAULT                       │
│  → Affiche : Mégane dCi (niveau 2 uniquement)              │
│                                                              │
│  Page motorisation (v7.constructeurs.type.php)             │
│  WHERE CGC_LEVEL = 3                                        │
│  → Toutes gammes pour Scénic dCi                           │
│  → Affiche : Kit embrayage, Plaquettes, etc. (niveau 3)   │
└─────────────────────────────────────────────────────────────┘
```

**Résumé en une phrase :**
- **Niveau 1** = Véhicules VEDETTES (high-traffic, carousel)
- **Niveau 2** = Véhicules SECONDAIRES (page marque)
- **Niveau 3** = Gammes EXHAUSTIVES (page véhicule)

---

## 3. SYSTÈME 2 : PCL_LEVEL (Critères Techniques Produits)

### 3.1 Vue d'Ensemble

**Table :** `PIECES_CRITERIA_LINK`

**Objectif :** Hiérarchiser critères techniques produits par importance pour l'utilisateur.

**Colonnes table :**
```sql
CREATE TABLE PIECES_CRITERIA_LINK (
  PCL_CRI_ID INT,                           -- ID critère
  PCL_PG_PID INT,                           -- ID gamme produit
  PCL_CRI_CRITERIA VARCHAR(100),            -- Nom critère (ex: "Ampérage (A)")
  PCL_CRI_UNIT VARCHAR(20),                 -- Unité (ex: "A", "V", "mm")
  PCL_LEVEL TINYINT,                        -- Niveau importance (1, 2)
  PCL_SORT INT,                             -- Ordre affichage
  PCL_DISPLAY TINYINT                       -- Actif (1) ou non (0)
);
```

### 3.2 PCL_LEVEL = 1 (Critères IMPORTANTS)

**Définition :** Critères essentiels au choix du produit, affichés en priorité.

**Critères niveau 1 par gamme :**

**Alternateur :**
- ✅ Ampérage (A) → Crucial compatibilité électrique
- ✅ Tension (V) → 12V ou 24V (véhicules légers vs poids lourds)

**Plaquette de frein :**
- ✅ Longueur (mm) → Dimension critique
- ✅ Largeur (mm) → Dimension critique
- ✅ Épaisseur (mm) → Dimension critique

**Compresseur climatisation :**
- ✅ Cylindrée (cm³) → Puissance compresseur
- ✅ Type de réfrigérant → R134a ou R1234yf (non interchangeables)

**Amortisseur :**
- ✅ Type d'amortisseur → Pression gaz / Hydraulique
- ✅ Mode de serrage → Goujon / Vis / Clip

**Requête type :**
```sql
-- Affichage listing produits (v8.search.php)
SELECT 
  PIECE_ID,
  PCL_CRI_CRITERIA,
  PC_CRI_VALUE AS PCL_VALUE,
  PCL_CRI_UNIT,
  PCL_LEVEL
FROM PIECES_CRITERIA
JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = PC_CRI_ID
WHERE PC_PIECE_ID = $piece_id
  AND PCL_DISPLAY = 1
  AND PCL_LEVEL IN (1,2)                    -- ⭐ NIVEAUX 1 ET 2
ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
LIMIT 3
```

**Affichage :**
```html
<div class="product-card">
  <h3>Alternateur BOSCH 0986082100</h3>
  <p class="criteria">
    Ampérage (A) : <span>120 A</span><br>
    Tension (V) : <span>12 V</span><br>
    Avec régulateur : <span>Oui</span>
  </p>
  <div class="price">189,90 €</div>
</div>
```

### 3.3 PCL_LEVEL = 2 (Critères SECONDAIRES)

**Définition :** Critères utiles mais non critiques, affichés si place disponible.

**Critères niveau 2 par gamme :**

**Alternateur :**
- ⚪ Type de fixation → PAD / Bride / Patte
- ⚪ Poulie - Ø (mm) → Diamètre poulie
- ⚪ Direction → Sens horaire / antihoraire
- ⚪ Nombre de gorges → 5, 6, 7

**Plaquette de frein :**
- ⚪ Système de freinage → TRW / Lucas / ATE
- ⚪ Indicateur d'usure → Oui / Non / Préparé
- ⚪ Matière → Céramique / Semi-métallique

**Compresseur climatisation :**
- ⚪ Nombre de gorges → 4, 5, 6
- ⚪ Poulie - Ø (mm) → Diamètre poulie
- ⚪ Voltage (V) → 12V
- ⚪ Avec huile PAG → Oui / Non

**Amortisseur :**
- ⚪ Diamètre de tige (mm) → 18, 21, 24 mm
- ⚪ Système d'amortisseur → Monotube / Bitube
- ⚪ Couleur → Noir / Jaune / Rouge

**Affichage fiche détaillée :**
```html
<div class="product-details">
  <h2>Alternateur BOSCH 0986082100</h2>
  
  <h3>Caractéristiques techniques</h3>
  <table>
    <tr class="level-1">
      <td>Ampérage (A)</td>
      <td><b>120 A</b></td>
    </tr>
    <tr class="level-1">
      <td>Tension (V)</td>
      <td><b>12 V</b></td>
    </tr>
    <tr class="level-2">
      <td>Type de fixation</td>
      <td>PAD</td>
    </tr>
    <tr class="level-2">
      <td>Poulie - Ø (mm)</td>
      <td>54 mm</td>
    </tr>
    <tr class="level-2">
      <td>Nombre de gorges</td>
      <td>6</td>
    </tr>
  </table>
</div>
```

### 3.4 Logique Affichage PCL_LEVEL

**Page listing (v8.search.php) :**
```php
// Limite 3 critères maximum (niveaux 1 et 2)
$count_criteria = 0;
foreach ($result_items_list_array as $result_row) {
    if($result_row['PIECE_ID'] == $piece_id && $count_criteria < 3) {
        echo $result_row["PCL_CRI_CRITERIA"]." : <span>".$result_row["PCL_VALUE"]." ".$result_row["PCL_CRI_UNIT"]."</span><br>";
        $count_criteria++;
    }
}
```

**Ordre affichage :**
1. Critères niveau 1 d'abord (importance haute)
2. Puis critères niveau 2 (si place restante)
3. Tri secondaire par PCL_SORT
4. Maximum 3 critères affichés sur listing

**Page fiche détaillée (v7.products.fiche.php) :**
```sql
-- Affiche TOUS les critères (tous niveaux)
SELECT 
  PCL_CRI_CRITERIA,
  PC_CRI_VALUE AS PCL_VALUE,
  PCL_CRI_UNIT,
  PCL_LEVEL
FROM PIECES_CRITERIA
JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = PC_CRI_ID
WHERE PC_PIECE_ID = $piece_id
  AND PCL_DISPLAY = 1
ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
-- ⭐ PAS DE LIMITE : tous critères affichés
```

**Comparaison :**

| Contexte | Niveaux affichés | Limite | Objectif |
|----------|------------------|--------|----------|
| Listing produits | 1, 2 | 3 critères max | Aperçu rapide |
| Fiche détaillée | 1, 2 (tous) | Aucune limite | Exhaustif |
| v7 actuel listing | Aucun (commenté) | 0 | Performance |

### 3.5 Évolution Historique PCL_LEVEL

**Version 1 (products.car.gamme.php) :**
```sql
WHERE PCL_LEVEL IN (1,2)
LIMIT 0,4  -- 4 critères affichés
```
❌ Problème : N+1 queries (1 requête par produit)

**Version 2 (v7.products.car.gamme19-10-2021.php) :**
```sql
WHERE PCL_LEVEL IN (1,2)
LIMIT 3  -- Réduit à 3 critères
```
⚠️ Toujours N+1 queries

**Version 3 (v7.products.car.gamme.php ACTUEL) :**
```php
/*
Code entièrement commenté
*/
```
✅ Performance optimale, ❌ Moins informatif

**Version 4 (v8.search.php ACTUEL) :**
```php
// Critères inclus dans array centralisé
$count_criteria = 0;
foreach($data as $row) {
    if($count < 3) echo $row['PCL_CRI_CRITERIA'];
}
```
✅ Performance + informatif (meilleure solution)

---

## 4. SYSTÈME 3 : PG_LEVEL (Gammes Produits)

### 4.1 Vue d'Ensemble

**Table :** `PIECES_GAMME`

**Objectif :** Distinguer gammes principales (catégories) des sous-catégories.

**Colonnes table :**
```sql
CREATE TABLE PIECES_GAMME (
  PG_ID INT PRIMARY KEY,                    -- ID gamme
  PG_NAME VARCHAR(100),                     -- Nom gamme
  PG_ALIAS VARCHAR(100),                    -- Slug URL
  PG_LEVEL TINYINT,                         -- Niveau hiérarchie (1, 2)
  PG_PARENT_ID INT,                         -- ID gamme parente (si niveau 2)
  PG_DISPLAY TINYINT,                       -- Actif
  PG_TOP TINYINT                            -- Gamme vedette (homepage)
);
```

### 4.2 PG_LEVEL = 1 (Gammes PRINCIPALES)

**Définition :** Catégories principales produits, affichées dans navigation principale.

**Exemples gammes niveau 1 :**

| PG_ID | PG_NAME | PG_ALIAS | PG_PARENT_ID | Description |
|-------|---------|----------|--------------|-------------|
| 479 | Kit d'embrayage | kit-d-embrayage | NULL | Gamme principale |
| 402 | Plaquette de frein | plaquette-de-frein | NULL | Gamme principale |
| 401 | Disque de frein | disque-de-frein | NULL | Gamme principale |
| 408 | Filtre à huile | filtre-a-huile | NULL | Gamme principale |
| 397 | Amortisseur | amortisseur | NULL | Gamme principale |

**Requête type :**
```sql
-- Navigation principale
SELECT PG_ID, PG_NAME, PG_ALIAS, PG_PIC
FROM PIECES_GAMME
WHERE PG_DISPLAY = 1
  AND PG_LEVEL = 1                          -- ⭐ NIVEAU 1 UNIQUEMENT
  AND PG_TOP = 1                            -- Gammes vedettes
ORDER BY PG_SORT
LIMIT 20
```

**Affichage navigation :**
```html
<nav class="main-nav">
  <ul>
    <li><a href="/pieces/kit-d-embrayage-479.html">Kit d'embrayage</a></li>
    <li><a href="/pieces/plaquette-de-frein-402.html">Plaquette de frein</a></li>
    <li><a href="/pieces/disque-de-frein-401.html">Disque de frein</a></li>
    <li><a href="/pieces/amortisseur-397.html">Amortisseur</a></li>
    <li><a href="/pieces/filtre-a-huile-408.html">Filtre à huile</a></li>
  </ul>
</nav>
```

**Page gamme (URL générée) :**
```
/pieces/{pg_alias}-{pg_id}.html
/pieces/kit-d-embrayage-479.html
```

### 4.3 PG_LEVEL = 2 (Gammes SECONDAIRES / Sous-catégories)

**Définition :** Sous-catégories ou variantes d'une gamme principale.

**Exemples gammes niveau 2 :**

| PG_ID | PG_NAME | PG_ALIAS | PG_PARENT_ID | PG_LEVEL | Description |
|-------|---------|----------|--------------|----------|-------------|
| 4021 | Plaquette céramique | plaquette-ceramique | 402 | 2 | Sous-catégorie plaquettes |
| 4022 | Plaquette performance | plaquette-performance | 402 | 2 | Sous-catégorie plaquettes |
| 4791 | Kit embrayage renforcé | kit-embrayage-renforce | 479 | 2 | Sous-catégorie kits |

**Requête type :**
```sql
-- Sous-catégories d'une gamme principale
SELECT PG_ID, PG_NAME, PG_ALIAS
FROM PIECES_GAMME
WHERE PG_DISPLAY = 1
  AND PG_LEVEL = 2                          -- ⭐ NIVEAU 2 UNIQUEMENT
  AND PG_PARENT_ID = 402                    -- Plaquettes de frein
ORDER BY PG_NAME
```

**Affichage page gamme :**
```html
<div class="container">
  <h1>Plaquette de frein</h1>
  
  <div class="subcategories">
    <h2>Types de plaquettes</h2>
    <ul>
      <li><a href="/pieces/plaquette-ceramique-4021.html">Plaquette céramique</a></li>
      <li><a href="/pieces/plaquette-performance-4022.html">Plaquette performance</a></li>
      <li><a href="/pieces/plaquette-frein-402.html">Toutes les plaquettes</a></li>
    </ul>
  </div>
</div>
```

### 4.4 Usage Combiné PG_LEVEL IN (1,2)

**Requête fréquente :**
```sql
-- Recherche produits tous niveaux
SELECT PIECE_ID, PIECE_NAME, PG_NAME, PG_LEVEL
FROM PIECES
JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
WHERE PIECE_DISPLAY = 1
  AND PG_DISPLAY = 1
  AND PG_LEVEL IN (1,2)                     -- ⭐ NIVEAUX 1 ET 2
ORDER BY PG_LEVEL, PG_NAME
```

**Objectif :** Inclure produits des gammes principales ET sous-catégories dans les résultats.

**Exemple concret :**
```
Recherche : "plaquette frein RENAULT Clio"

Résultats incluent :
✅ Plaquettes gamme principale (PG_LEVEL = 1, PG_ID = 402)
✅ Plaquettes céramique (PG_LEVEL = 2, PG_ID = 4021)
✅ Plaquettes performance (PG_LEVEL = 2, PG_ID = 4022)
```

### 4.5 PG_LEVEL et Cross-Selling

**Requête gammes même famille :**
```sql
-- Gammes de la même famille (exemple : freinage)
SELECT DISTINCT 
  PG_ID, PG_ALIAS, PG_NAME, PG_PIC
FROM PIECES_GAMME 
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
WHERE PG_DISPLAY = 1 
  AND PG_LEVEL IN (1,2)                     -- ⭐ TOUS NIVEAUX
  AND MC_MF_ID = $mf_id                     -- Même famille
  AND MC_PG_ID != $pg_id                    -- Exclure gamme actuelle
ORDER BY MC_SORT
```

**Affichage :**
```html
<div class="related-products">
  <h3>Dans la même famille (Freinage)</h3>
  <ul>
    <li><a href="/pieces/disque-de-frein-401.html">Disque de frein</a></li>
    <li><a href="/pieces/etrier-de-frein-403.html">Étrier de frein</a></li>
    <li><a href="/pieces/flexible-de-frein-404.html">Flexible de frein</a></li>
  </ul>
</div>
```

---

## 5. SYSTÈME 4 : FM_LEVEL (Menu Footer)

### 5.1 Vue d'Ensemble

**Table :** `___FOOTER_MENU`

**Objectif :** Organiser liens footer en colonnes distinctes.

**Colonnes table :**
```sql
CREATE TABLE ___FOOTER_MENU (
  FM_ID INT PRIMARY KEY,                    -- ID lien
  FM_NAME VARCHAR(100),                     -- Texte lien
  FM_URL VARCHAR(255),                      -- URL destination
  FM_LEVEL TINYINT,                         -- Colonne footer (1, 2)
  FM_RELFOLLOW TINYINT,                     -- SEO: nofollow (0) ou follow (1)
  FM_DISPLAY TINYINT                        -- Actif
);
```

### 5.2 FM_LEVEL = 1 (Colonne POLITIQUES)

**Définition :** Liens politiques internes entreprise.

**Requête type :**
```sql
SELECT FM_ID, FM_NAME, FM_URL
FROM ___FOOTER_MENU
WHERE FM_LEVEL = 1                          -- ⭐ NIVEAU 1
  AND FM_RELFOLLOW = 0                      -- nofollow
  AND FM_DISPLAY = 1
ORDER BY FM_ID ASC
```

**Exemples liens niveau 1 :**
- Conditions générales de vente
- Politique de confidentialité
- Politique de retour
- Garantie produits
- Service client

**Affichage :**
```html
<footer>
  <div class="container">
    <div class="row">
      
      <!-- Colonne niveau 1 -->
      <div class="col-md-3">
        <span>Politiques</span>
        <ul>
          <li><a href="/cgv.html" rel="nofollow">CGV</a></li>
          <li><a href="/confidentialite.html" rel="nofollow">Confidentialité</a></li>
          <li><a href="/retour.html" rel="nofollow">Retours</a></li>
          <li><a href="/garantie.html" rel="nofollow">Garantie</a></li>
        </ul>
      </div>
      
      <!-- ... autres colonnes ... -->
      
    </div>
  </div>
</footer>
```

### 5.3 FM_LEVEL = 2 (Colonne LÉGAL)

**Définition :** Liens légaux obligatoires.

**Requête type :**
```sql
SELECT FM_ID, FM_NAME, FM_URL
FROM ___FOOTER_MENU
WHERE FM_LEVEL = 2                          -- ⭐ NIVEAU 2
  AND FM_RELFOLLOW = 0                      -- nofollow
  AND FM_DISPLAY = 1
ORDER BY FM_ID ASC
```

**Exemples liens niveau 2 :**
- Mentions légales
- Cookies
- Plan du site
- Contact
- À propos

**Affichage :**
```html
<footer>
  <div class="container">
    <div class="row">
      
      <!-- Colonne niveau 2 -->
      <div class="col-md-3">
        <span>Légal</span>
        <ul>
          <li><a href="/mentions-legales.html" rel="nofollow">Mentions légales</a></li>
          <li><a href="/cookies.html" rel="nofollow">Gestion cookies</a></li>
          <li><a href="/sitemap.html" rel="nofollow">Plan du site</a></li>
          <li><a href="/contact.html" rel="nofollow">Contact</a></li>
        </ul>
      </div>
      
    </div>
  </div>
</footer>
```

### 5.4 Logique Organisationnelle FM_LEVEL

**Structure footer complète :**

```
┌─────────────────────────────────────────────────────────────┐
│                         FOOTER                              │
├────────────────┬────────────────┬────────────────┬──────────┤
│   À propos     │  Politiques    │     Légal      │  Social  │
│                │  (FM_LEVEL=1)  │  (FM_LEVEL=2)  │          │
├────────────────┼────────────────┼────────────────┼──────────┤
│ Qui sommes-    │ ✅ CGV         │ ✅ Mentions    │ Facebook │
│ nous?          │ ✅ Retours     │    légales     │ Twitter  │
│                │ ✅ Garantie    │ ✅ Cookies     │ LinkedIn │
│ Blog pièces    │ ✅ Livraison   │ ✅ Plan site   │          │
│ auto           │ ✅ Paiement    │ ✅ Contact     │          │
└────────────────┴────────────────┴────────────────┴──────────┘
```

**Raison séparation niveaux :**
- **Niveau 1** = Liens commerciaux/service client (politiques internes)
- **Niveau 2** = Liens légaux obligatoires (conformité RGPD/ePrivacy)

**SEO :**
- Tous liens footer : `rel="nofollow"` (FM_RELFOLLOW = 0)
- Évite dilution PageRank sur pages non stratégiques

---

## 6. COMPARAISON GLOBALE DES SYSTÈMES

### 6.1 Tableau Récapitulatif

| Système | Table | Niveaux | Objectif | Contexte Affichage |
|---------|-------|---------|----------|-------------------|
| **CGC_LEVEL** | `__CROSS_GAMME_CAR_NEW` | 1, 2, 3 | Curation véhicules | Pages gamme / marque / type |
| **PCL_LEVEL** | `PIECES_CRITERIA_LINK` | 1, 2 | Prioriser critères techniques | Listing produits / fiche détaillée |
| **PG_LEVEL** | `PIECES_GAMME` | 1, 2 | Hiérarchie catégories | Navigation / recherche / cross-sell |
| **FM_LEVEL** | `___FOOTER_MENU` | 1, 2 | Organisation footer | Footer site (toutes pages) |

### 6.2 Logique Commune

**Principe hiérarchique partagé :**

```
Niveau 1 = Priorité HAUTE / Principal / Vedette
Niveau 2 = Priorité MOYENNE / Secondaire / Complémentaire
Niveau 3 = Priorité BASSE / Exhaustif (uniquement CGC_LEVEL)
```

**Aucun niveau 4 ou 5 n'existe dans le système actuel.**

### 6.3 Usage WHERE Clauses

**Patterns SQL fréquents :**

```sql
-- Pattern 1 : Filtrage strict sur niveau 1
WHERE CGC_LEVEL = 1
WHERE PG_LEVEL = 1
WHERE FM_LEVEL = 1

-- Pattern 2 : Inclusion niveaux 1 et 2
WHERE PCL_LEVEL IN (1,2)
WHERE PG_LEVEL IN (1,2)

-- Pattern 3 : Filtrage strict sur niveau 3 (rare)
WHERE CGC_LEVEL = 3
```

**Jamais de filtrage sur niveaux 4+ (n'existent pas).**

---

## 7. CAS D'USAGE COMBINÉS

### 7.1 Page Gamme Produits (Niveau 1)

**Fichier :** `v7.products.gamme.php`

**URL :** `/pieces/kit-d-embrayage-479.html`

**Systèmes de niveaux utilisés :**

```sql
-- 1. Gamme principale
SELECT * FROM PIECES_GAMME
WHERE PG_ID = 479 AND PG_LEVEL IN (1,2)     -- ✅ PG_LEVEL

-- 2. Motorisations vedettes
SELECT * FROM __CROSS_GAMME_CAR_NEW
WHERE CGC_PG_ID = 479 AND CGC_LEVEL = 1     -- ✅ CGC_LEVEL

-- 3. Critères techniques (commenté v7)
/*SELECT * FROM PIECES_CRITERIA
WHERE PCL_DISPLAY = 1 AND PCL_LEVEL IN (1,2)*/  -- ✅ PCL_LEVEL

-- 4. Footer
SELECT * FROM ___FOOTER_MENU
WHERE FM_LEVEL = 1 AND FM_DISPLAY = 1       -- ✅ FM_LEVEL
```

**Résultat page :**
- Gamme : Kit d'embrayage (PG_LEVEL = 1)
- Carousel : RENAULT Clio, PEUGEOT 206, etc. (CGC_LEVEL = 1)
- Critères : Ampérage, Tension (PCL_LEVEL = 1,2) - désactivé v7
- Footer : CGV, Retours, Mentions légales (FM_LEVEL = 1,2)

### 7.2 Page Marque Constructeur (Niveau 2)

**Fichier :** `v7.constructeurs.marque.php`

**URL :** `/pieces-auto/renault-5.html`

**Systèmes de niveaux utilisés :**

```sql
-- 1. Véhicules populaires marque
SELECT * FROM __CROSS_GAMME_CAR_NEW
WHERE CGC_LEVEL = 2                         -- ✅ CGC_LEVEL niveau 2
AND MODELE_MARQUE_ID = 5                    -- RENAULT

-- 2. Gammes compatibles
SELECT * FROM PIECES_GAMME
WHERE PG_LEVEL IN (1,2) AND PG_DISPLAY = 1  -- ✅ PG_LEVEL

-- 3. Footer
SELECT * FROM ___FOOTER_MENU
WHERE FM_LEVEL IN (1,2)                     -- ✅ FM_LEVEL
```

**Résultat page :**
- Véhicules : RENAULT Clio III, Mégane II, etc. (CGC_LEVEL = 2)
- Gammes : Kit embrayage, Plaquettes, etc. (PG_LEVEL = 1,2)
- Footer : Standard (FM_LEVEL = 1,2)

### 7.3 Page Fiche Motorisation (Niveau 3)

**Fichier :** `v7.constructeurs.type.php`

**URL :** `/pieces-auto/renault-5/clio-iii-5010/1-5-dci-16789.html`

**Systèmes de niveaux utilisés :**

```sql
-- 1. Gammes compatibles véhicule
SELECT * FROM __CROSS_GAMME_CAR_NEW
WHERE CGC_TYPE_ID = 16789                   -- RENAULT Clio 1.5 dCi
AND CGC_LEVEL = 3                           -- ✅ CGC_LEVEL niveau 3

-- 2. Toutes gammes
SELECT * FROM PIECES_GAMME
WHERE PG_LEVEL IN (1,2)                     -- ✅ PG_LEVEL

-- 3. Critères produits
SELECT * FROM PIECES_CRITERIA
WHERE PCL_LEVEL IN (1,2)                    -- ✅ PCL_LEVEL

-- 4. Footer
SELECT * FROM ___FOOTER_MENU
WHERE FM_LEVEL IN (1,2)                     -- ✅ FM_LEVEL
```

**Résultat page :**
- Gammes exhaustives : 48 gammes compatibles (CGC_LEVEL = 3)
- Catégories principales + sous-catégories (PG_LEVEL = 1,2)
- Critères techniques complets (PCL_LEVEL = 1,2)
- Footer standard (FM_LEVEL = 1,2)

---

## 8. RECOMMANDATIONS MIGRATION

### 8.1 Conservation Systèmes

**À CONSERVER intégralement :**

✅ **CGC_LEVEL** (1, 2, 3)
- Système de curation essentiel
- Évite affichage aléatoire véhicules
- Optimise pertinence contenu par page

✅ **PCL_LEVEL** (1, 2)
- Hiérarchise informations produit
- Améliore lisibilité fiches
- Permet affichage progressif (listing → détail)

✅ **PG_LEVEL** (1, 2)
- Structure navigation logique
- Permet sous-catégorisation
- Essentiel cross-selling

✅ **FM_LEVEL** (1, 2)
- Organisation footer claire
- Séparation politique/légal
- Conformité RGPD

### 8.2 Améliorations Possibles

**CGC_LEVEL :**
```typescript
// Ajouter metadata explicatif
interface CrossGammeCarLevel {
  level: 1 | 2 | 3;
  description: string;
  displayContext: 'carousel' | 'brand-page' | 'vehicle-page';
  priority: 'high' | 'medium' | 'low';
}

const CGC_LEVEL_CONFIG = {
  1: { description: 'Véhicules vedettes', displayContext: 'carousel', priority: 'high' },
  2: { description: 'Véhicules secondaires', displayContext: 'brand-page', priority: 'medium' },
  3: { description: 'Toutes gammes', displayContext: 'vehicle-page', priority: 'low' }
};
```

**PCL_LEVEL :**
```typescript
// Renommer pour clarté
enum CriteriaImportanceLevel {
  CRITICAL = 1,        // Critères essentiels choix produit
  SECONDARY = 2        // Critères complémentaires
}

// Filtrage conditionnel selon contexte
function getCriteria(context: 'listing' | 'detail') {
  const maxCriteria = context === 'listing' ? 3 : Infinity;
  return criteria
    .filter(c => c.level <= 2)
    .slice(0, maxCriteria);
}
```

**PG_LEVEL :**
```typescript
// Enrichir avec profondeur hiérarchique
interface ProductCategory {
  id: number;
  name: string;
  level: 1 | 2;
  parentId: number | null;
  depth: number;        // 0 = racine, 1 = sous-catégorie
}

// Permettre navigation breadcrumb
function getBreadcrumb(categoryId: number): ProductCategory[] {
  const category = getCategory(categoryId);
  if (category.level === 1) return [category];
  const parent = getCategory(category.parentId);
  return [parent, category];
}
```

### 8.3 Index Base Données

**Index recommandés pour performance :**

```sql
-- CGC_LEVEL
CREATE INDEX idx_cgc_pg_level ON __CROSS_GAMME_CAR_NEW (CGC_PG_ID, CGC_LEVEL);
CREATE INDEX idx_cgc_type_level ON __CROSS_GAMME_CAR_NEW (CGC_TYPE_ID, CGC_LEVEL);

-- PCL_LEVEL
CREATE INDEX idx_pcl_cri_level_display ON PIECES_CRITERIA_LINK (PCL_CRI_ID, PCL_LEVEL, PCL_DISPLAY);

-- PG_LEVEL
CREATE INDEX idx_pg_level_display ON PIECES_GAMME (PG_LEVEL, PG_DISPLAY);
CREATE INDEX idx_pg_parent_level ON PIECES_GAMME (PG_PARENT_ID, PG_LEVEL);

-- FM_LEVEL
CREATE INDEX idx_fm_level_display ON ___FOOTER_MENU (FM_LEVEL, FM_DISPLAY);
```

### 8.4 Cache Stratégie

**Données à cacher par niveau :**

```typescript
// Cache différencié selon niveau
const CACHE_CONFIG = {
  'cgc_level_1': { ttl: 3600, key: 'motorisations:carousel:{pgId}' },
  'cgc_level_2': { ttl: 7200, key: 'motorisations:brand:{marqueId}' },
  'cgc_level_3': { ttl: 3600, key: 'gammes:vehicle:{typeId}' },
  'pcl_level': { ttl: 86400, key: 'criteria:product:{pieceId}' },
  'pg_level': { ttl: 86400, key: 'categories:all' },
  'fm_level': { ttl: 604800, key: 'footer:menu' }  // 1 semaine
};
```

---

## 9. CONCLUSION

### 9.1 Synthèse Analyse

**4 systèmes de niveaux identifiés :**
1. ✅ **CGC_LEVEL** (1, 2, 3) - Curation véhicules
2. ✅ **PCL_LEVEL** (1, 2) - Hiérarchie critères techniques
3. ✅ **PG_LEVEL** (1, 2) - Catégorisation gammes
4. ✅ **FM_LEVEL** (1, 2) - Organisation footer

**❌ Aucun niveau 4 ou 5 n'existe**

**Niveaux maximum par système :**
- CGC_LEVEL : 3 niveaux
- PCL_LEVEL : 2 niveaux
- PG_LEVEL : 2 niveaux
- FM_LEVEL : 2 niveaux

### 9.2 Logique Unifiée

**Principe hiérarchique commun :**

```
Niveau 1 = PRINCIPAL / PRIORITAIRE / VEDETTE
Niveau 2 = SECONDAIRE / COMPLÉMENTAIRE
Niveau 3 = EXHAUSTIF / TOUT INCLURE (CGC_LEVEL uniquement)
```

**Pattern SQL récurrent :**
- `WHERE LEVEL = 1` → Affichage haute priorité
- `WHERE LEVEL IN (1,2)` → Affichage inclusif
- `WHERE LEVEL = 3` → Affichage exhaustif (rare)

### 9.3 Importance Architecture

**Ces systèmes de niveaux sont ESSENTIELS car ils :**

1. **Optimisent pertinence contenu**
   - Affichage véhicules populaires (pas aléatoire)
   - Critères techniques importants en premier
   - Navigation intuitive catégories

2. **Améliorent performance**
   - Curation pré-calculée (pas de calcul dynamique)
   - Limitation affichage (pas de surcharge)
   - Cache efficace par niveau

3. **Structurent SEO**
   - Contenu varié par type de page
   - Liens internes optimisés
   - Footer organisé (nofollow)

4. **Facilitent maintenance**
   - Ajout véhicules vedettes simple (INSERT CGC_LEVEL=1)
   - Modification hiérarchie gammes (UPDATE PG_LEVEL)
   - Gestion critères techniques (PCL_LEVEL)

**Conservation obligatoire pour migration ✅**

---

**FIN DE L'ANALYSE COMPLÈTE**

*Document généré le 1er décembre 2025*  
*Analyse exhaustive des 4 systèmes de niveaux Automecanik*  
*Aucun niveau 4 ou 5 trouvé dans l'architecture actuelle*
