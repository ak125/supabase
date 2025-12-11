# EXTRACTION LOGIQUE MÉTIER PRODUITS - AUTOMECANIK
**Date:** 22 novembre 2025  
**Fichiers analysés:** 6 fichiers PHP (144 KB)  
**Objectif:** Documentation de la logique métier existante

---

## 1. ARCHITECTURE DES PAGES PRODUITS

### 1.1 Page Listing (v7.products.car.gamme.php) - 88 KB

**URL Structure:**
```
/pieces/{gamme}-{pg_id}/{marque}-{marque_id}/{modele}-{modele_id}/type-{type_id}.html

Exemple:
/pieces/rotule-de-suspension-2462/chrysler-45/pt-cruiser-45031/type-16581.html
```

**Paramètres extraits:**
```php
$pg_id = $_GET['pg_id'];        // 2462
$marque_id = $_GET['marque_id']; // 45
$modele_id = $_GET['modele_id']; // 45031
$type_id = $_GET['type_id'];     // 16581
```

**Type page:** `composit` (combine gamme + véhicule)

### 1.2 Page Fiche Produit (v7.products.fiche.php) - 20 KB

**URL Structure:**
```
/fiche/{piece_id}/{type_id}

Exemple:
/fiche/12345/16581
```

**Paramètres:**
```php
$this_piece_id = $_GET['piece_id'];  // 12345
$this_type_id = $_GET['type_id'];    // 16581
```

**Type page:** `fiche`

---

## 2. LOGIQUE PAGE LISTING PRODUITS

### 2.1 Validation Initiale

**Étape 1: Vérifier la gamme existe et est active**
```sql
SELECT PG_ID FROM PIECES_GAMME 
WHERE PG_ID = $pg_id 
  AND PG_DISPLAY = 1 
  AND PG_LEVEL IN (1,2)
```
→ Si non trouvé: Page 410

**Étape 2: Vérifier le véhicule existe**
```sql
SELECT TYPE_ID FROM AUTO_TYPE 
WHERE TYPE_ID = $type_id 
  AND TYPE_MARQUE_ID = $marque_id 
  AND TYPE_MODELE_ID = $modele_id 
  AND TYPE_DISPLAY = 1
```
→ Si non trouvé: Page 410

### 2.2 Comptage Articles Disponibles

```sql
SELECT DISTINCT PIECE_ID 
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1
```

**Résultat stocké:** `$GammeCarCountArticle`

→ Si compte = 0: Page 412 (Aucun produit)

### 2.3 Calcul Prix Minimum

```sql
SELECT MIN(PRI_VENTE_TTC * PIECE_QTY_SALE) as MinPrice
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_PRICE ON PRI_PIECE_ID = PIECE_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id
```

**Utilisation:** Affichage "À partir de X.XX €" + variable SEO `#MinPrice#`

### 2.4 Récupération Données Gamme

```sql
SELECT 
  PG_NAME,           -- "Rotule de suspension"
  PG_ALIAS,          -- "rotule-de-suspension"
  PG_IMG,            -- "rotule.webp" ou "rotule.jpg"
  PG_NAME_URL,       -- Nom pour URLs
  PG_NAME_META,      -- Nom pour meta tags
  MF_ID,             -- ID famille
  MF_NAME,           -- "Direction"
  MF_ALIAS           -- "direction"
FROM PIECES_GAMME
JOIN CATALOG_GAMME_FAMILY ON MF_ID = PG_MF_ID
WHERE PG_ID = $pg_id
```

**Variables extraites:**
- `$pg_name_site` → Affichage titre
- `$pg_alias` → URLs
- `$pg_img` → Image gamme
- `$mf_name_site` → Famille (pour cross-selling)

**Gestion images:**
```php
if($isMacVersion == false) {
    $pg_pic = $pg_img;  // .webp
} else {
    $pg_pic = str_replace(".webp", ".jpg", $pg_img);
}
```

### 2.5 Récupération Données Véhicule

```sql
SELECT 
  MARQUE_NAME,        -- "CHRYSLER"
  MARQUE_ALIAS,       -- "chrysler"
  MARQUE_LOGO,        -- "chrysler.webp"
  MODELE_NAME,        -- "PT CRUISER"
  MODELE_ALIAS,       -- "pt-cruiser"
  TYPE_NAME,          -- "2.0"
  TYPE_ALIAS,         -- "2-0"
  TYPE_FUEL,          -- "Essence"
  TYPE_POWER_PS,      -- "141"
  TYPE_DATE_START,    -- "2000-06-01"
  TYPE_DATE_END,      -- "2010-12-31"
  TYPE_CAROSSERIE,    -- "Berline"
  TYPE_CODE_MOTEUR    -- "ECC"
FROM AUTO_TYPE
JOIN AUTO_MARQUE ON MARQUE_ID = TYPE_MARQUE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
WHERE TYPE_ID = $type_id
```

**Variables extraites:**
- `$marque_name_site` → "CHRYSLER"
- `$modele_name_site` → "PT CRUISER"
- `$type_name_site` → "2.0"
- `$type_fuel` → "Essence"
- `$type_nbch` → "141"
- `$type_date` → "06/2000 - 12/2010"
- `$type_carosserie` → "Berline"
- `$type_code_moteur` → "ECC"

### 2.6 Système de Filtrage

#### Filtre A: Côté/Essieu (PSF_SIDE)

```sql
SELECT DISTINCT PSF_ID, PSF_SIDE
FROM PIECES_RELATION_TYPE
JOIN PIECES_SIDE_FILTRE ON PSF_ID = RTP_PSF_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1 
  AND PSF_ID != 9999
ORDER BY PSF_SORT
```

**Valeurs possibles:**
- Avant
- Arrière
- Gauche
- Droite
- Avant gauche
- Avant droit
- Arrière gauche
- Arrière droit

**Affichage HTML:**
```html
<form>
  <b>Critères</b>
  <label>
    <input type="checkbox" name="fl-psfselect" 
           value="avant" id="avant" />
    Avant
  </label>
  <label>
    <input type="checkbox" name="fl-psfselect" 
           value="arriere" id="arriere" />
    Arrière
  </label>
</form>
```

**Condition affichage:** Seulement si `num_rows > 1` (au moins 2 côtés différents)

#### Filtre B: Qualité (PM_OES)

```sql
SELECT DISTINCT PM_OES
FROM PIECES_MARQUE
JOIN PIECES_RELATION_TYPE ON RTP_PM_ID = PM_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE PM_DISPLAY = 1 
  AND RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1 
  AND PM_OES IS NOT NULL
ORDER BY PM_OES
```

**Logique de conversion:**
```php
if($this_pm_quality == 'A') {
    $this_pm_quality = "AFTERMARKET";
} else {
    $this_pm_quality = "OES";  // Qualité équivalent origine
}
```

**Valeurs affichées:**
- AFTERMARKET
- OES
- Echange Standard (si consigne > 0)

**Affichage HTML:**
```html
<form>
  <b>Qualité</b>
  <label>
    <input type="checkbox" name="fl-qualityselect" 
           value="aftermarket" id="aftermarket" />
    AFTERMARKET
  </label>
  <label>
    <input type="checkbox" name="fl-qualityselect" 
           value="oes" id="oes" />
    OES
  </label>
  <label>
    <input type="checkbox" name="fl-qualityselect" 
           value="echange-standard" id="echange-standard" />
    Echange Standard
  </label>
</form>
```

#### Filtre C: Performance/Étoiles (PM_NB_STARS)

```sql
SELECT DISTINCT PM_NB_STARS
FROM PIECES_MARQUE
JOIN PIECES_RELATION_TYPE ON RTP_PM_ID = PM_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE PM_DISPLAY = 1 
  AND RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1 
  AND PM_NB_STARS > 0
ORDER BY PM_NB_STARS DESC
```

**Valeurs:** 1 à 6 étoiles

**Affichage étoiles:**
```php
$istars = 0;
while($istars < $this_pm_stars) { 
    echo '*';  // Étoiles pleines
    $istars++; 
}
if($istars < 6) {
    echo "<u>";
    while($istars < 6) { 
        echo '*';  // Étoiles vides
        $istars++; 
    }
    echo "</u>";
}
```

**Exemple:** `***<u>***</u>` = 3 étoiles sur 6

**Alias filtre:** `st1ars`, `st2ars`, `st3ars`, `st4ars`, `st5ars`, `st6ars`

#### Filtre D: Équipementiers (PM_ID)

```sql
SELECT DISTINCT PM_ID, PM_NAME, PM_ALIAS
FROM PIECES_MARQUE
JOIN PIECES_RELATION_TYPE ON RTP_PM_ID = PM_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE PM_DISPLAY = 1 
  AND RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1
ORDER BY PM_SORT
```

**Affichage:**
```html
<form>
  <b>Équipementiers</b>
  <label>
    <input type="checkbox" name="fl-pmselect" 
           value="trw" id="trw" />
    TRW
  </label>
  <label>
    <input type="checkbox" name="fl-pmselect" 
           value="lemforder" id="lemforder" />
    LEMFÖRDER
  </label>
</form>
```

### 2.7 Listing Produits (Regroupement)

**Étape 1: Groupes de produits**

```sql
SELECT DISTINCT 
  PIECE_FIL_ID,     -- ID filtre (sous-catégorie)
  PSF_ID,           -- ID côté
  PIECE_FIL_NAME,   -- "Rotule"
  PSF_SIDE          -- "Avant gauche"
FROM PIECES_RELATION_TYPE
JOIN PIECES_SIDE_FILTRE ON PSF_ID = RTP_PSF_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1
```

**Pour chaque groupe:** Titre `<h2>Rotule Avant gauche</h2>`

**Étape 2: Produits du groupe**

```sql
SELECT DISTINCT 
  PIECE_ID,
  PIECE_REF,              -- Référence produit
  PIECE_REF_CLEAN,        -- Ref nettoyée
  PIECE_DES,              -- Description
  PIECE_NAME,             -- "Rotule de suspension"
  PIECE_HAS_IMG,          -- A une image (0/1)
  PIECE_HAS_OEM,          -- A des refs OEM (0/1)
  PIECE_QTY_SALE,         -- Quantité vente (1, 2, 4...)
  PIECE_QTY_PACK,         -- Quantité pack
  COALESCE(PSF_SIDE, PIECE_NAME_SIDE) AS PIECE_NAME_SIDE,  -- Côté
  PIECE_NAME_COMP,        -- Complément nom
  PM_ID,                  -- ID marque
  PM_NAME,                -- "TRW"
  PM_ALIAS,               -- "trw"
  PM_LOGO,                -- "trw.webp"
  COALESCE(PIECE_DES, PM_QUALITY) AS PM_QUALITY,
  PM_OES,                 -- 'A' ou 'O'
  PM_NB_STARS             -- 1-6
FROM PIECES_RELATION_TYPE
JOIN PIECES_SIDE_FILTRE ON PSF_ID = RTP_PSF_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_MARQUE ON PM_ID = PIECE_PM_ID
JOIN PIECES_PRICE ON PRI_PIECE_ID = PIECE_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id
  AND RTP_PSF_ID = $filter_side_id 
  AND PIECE_FIL_ID = $filter_id
  AND PIECE_DISPLAY = 1 
  AND PM_DISPLAY = 1
```

### 2.8 Calcul Prix par Produit

```sql
SELECT 
  PRI_CONSIGNE_TTC,  -- Prix consigne TTC
  PRI_VENTE_HT,      -- Prix vente HT
  PRI_VENTE_TTC      -- Prix vente TTC
FROM PIECES_PRICE 
WHERE PRI_PIECE_ID = $piece_id 
ORDER BY PRI_TYPE DESC  -- Promo en premier
```

**Calcul final:**
```php
$price_PV_TTC = $PRI_VENTE_TTC * $PIECE_QTY_SALE;
$price_CS_TTC = $PRI_CONSIGNE_TTC * $PIECE_QTY_SALE;
```

**Logique qualité "Echange Standard":**
```php
if($price_CS_TTC > 0) {
    $this_pm_quality = "Echange Standard";
    $filter_pm_quality_alias = url_title($this_pm_quality);
}
```

**Affichage prix:**
```php
// Séparation entier et décimales
$price_PV_TTC_integer = intval($price_PV_TTC);
$price_PV_TTC_float = number_format((($price_PV_TTC - $price_PV_TTC_integer) * 100), 0, '.', '');
```

```html
<span class="price">
  123<strong>.45 €</strong>
  <br>
  <u>
    <?php if($price_CS_TTC > 0) { ?>
      Consigne 50.00 € (Total 173.45 € TTC)
    <?php } else { ?>
      Prix TTC
    <?php } ?>
  </u>
</span>
```

### 2.9 Images Produits

**Si PIECE_HAS_IMG = 1:**
```sql
SELECT CONCAT('rack/', PMI_FOLDER, '/', PMI_NAME) AS PIECE_IMG 
FROM PIECES_MEDIA_IMG 
WHERE PMI_PIECE_ID = $piece_id 
  AND PMI_DISPLAY = 1
```

**Exemple résultat:** `rack/12/12345.webp`

**Si pas d'image:**
```php
$photo_link = "upload/articles/no.png";
$photo_alt = "";
$photo_title = "";
```

**Alt et Title:**
```php
$photo_alt = $PIECE_NAME . " " . $PIECE_NAME_SIDE . " " . $PIECE_NAME_COMP . " " . $PM_NAME . " " . $PIECE_REF;

$photo_title = $PIECE_NAME . " " . $PIECE_NAME_SIDE . " " . $PIECE_NAME_COMP . " " . $marque_name_site . " " . $modele_name_site . " " . $PM_NAME . " " . $PIECE_REF;
```

**Lazy loading:**
```html
<img data-src="<?php echo $domain; ?>/<?php echo $photo_link; ?>" 
     src="/upload/loading-min.gif" 
     alt="<?php echo $photo_alt; ?>" 
     title="<?php echo $photo_title; ?>" 
     width="360" height="360" 
     class="lazy" />
```

### 2.10 Attributs Filtrage JavaScript

**Attribut data-category pour chaque produit:**
```php
$filter_pg_alias = url_title($PIECE_FIL_NAME);           // "rotule"
$filter_psf_alias = url_title($PSF_SIDE);                // "avant-gauche"
$filter_pm_quality_alias = url_title($this_pm_quality); // "aftermarket"
$filter_pm_stars_alias = "st".$PM_NB_STARS."ars";       // "st4ars"
$filter_pm_alias = $PM_ALIAS;                            // "trw"
```

```html
<div class="flower" 
     data-id="ref<?php echo $piece_id; ?>" 
     data-category="<?php echo $filter_pg_alias; ?> 
                    <?php echo $filter_psf_alias; ?> 
                    <?php echo $filter_pm_quality_alias; ?> 
                    <?php echo $filter_pm_stars_alias; ?> 
                    <?php echo $filter_pm_alias; ?>">
  <!-- Contenu produit -->
</div>
```

**Exemple concret:**
```html
data-category="rotule avant-gauche aftermarket st4ars trw"
```

### 2.11 JavaScript Filtrage

**Logique filtrage client-side:**
```javascript
var $filterCheckboxes = $('input[type="checkbox"]');

$filterCheckboxes.on('change', function() {
  var selectedFilters = {};
  
  // Grouper filtres par name (fl-psfselect, fl-qualityselect, etc.)
  $filterCheckboxes.filter(':checked').each(function() {
    if (!selectedFilters.hasOwnProperty(this.name)) {
      selectedFilters[this.name] = [];
    }
    selectedFilters[this.name].push(this.value);
  });
  
  var $filteredResults = $('.flower');
  
  // Pour chaque groupe de filtres
  $.each(selectedFilters, function(name, filterValues) {
    $filteredResults = $filteredResults.filter(function() {
      var matched = false;
      var currentFilterValues = $(this).data('category').split(' ');
      
      // OR dans le groupe: si un match trouvé, afficher
      $.each(currentFilterValues, function(_, currentFilterValue) {
        if ($.inArray(currentFilterValue, filterValues) != -1) {
          matched = true;
          return false;  // break
        }
      });
      
      return matched;
    });
  });
  
  // AND entre groupes: afficher uniquement les produits matchant tous les groupes
  $('.flower').hide().filter($filteredResults).show();
});
```

**Exemple comportement:**
- Filtre "Avant" + "Gauche" sélectionnés → OR → Affiche Avant OU Gauche
- Filtre "Avant" + "TRW" sélectionnés → AND → Affiche Avant ET TRW uniquement

### 2.12 Boutons Actions Produit

**Bouton "Voir fiche":**
```html
<button type="button" 
        class="btn view" 
        data-toggle="modal" 
        data-target="#pieceTechnicalModal" 
        data-whatever="<?php echo $piece_id; ?>/<?php echo $type_id; ?>">
  <i class="pe-7s-look"></i>
</button>
```

**Bouton "Ajouter au panier":**
```html
<button type="button" 
        class="btn cart" 
        data-toggle="modal" 
        data-target="#addtomyCart" 
        data-whatever="<?php echo $piece_id; ?>">
  <i class="pe-7s-cart"></i>
</button>
```

### 2.13 Cross-Selling

#### A. Gammes de Même Famille

```sql
SELECT DISTINCT PG_ID, PG_NAME, PG_ALIAS
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID != $pg_id          -- Exclure gamme actuelle
  AND MC_MF_PRIME = $mc_mf_prime   -- Même famille (ex: Direction)
  AND MC_PG_ID != $pg_id
ORDER BY MC_SORT
```

**Affichage:**
```html
<div class="samefamilyselect">
  <b>Catalogue Direction</b>
  <br><a href="/pieces/rotule-direction-123/chrysler-45/pt-cruiser-45031/type-16581.html">
    Rotule de direction
  </a>
</div>
```

#### B. Gammes à Contrôler (Cross-Reference)

```sql
SELECT DISTINCT PG_ID, PG_NAME, PG_ALIAS, PG_IMG 
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
JOIN PIECES_GAMME_CROSS ON PGC_PG_CROSS = PG_ID
WHERE RTP_TYPE_ID = $type_id 
  AND PGC_PG_ID = $pg_id 
  AND PGC_PG_CROSS != $pg_id
ORDER BY PGC_LEVEL, MC_SORT
```

**Section affichage:**
```html
<h2>Pièces à contrôler lors du remplacement des Rotules de suspension</h2>
<div class="MultiCarousel">
  <!-- Carousel avec gammes liées -->
</div>
```

### 2.14 Sélecteur Véhicule (Changement)

**Requête constructeurs:**
```sql
SELECT MARQUE_ID, MARQUE_NAME, MARQUE_TOP   
FROM AUTO_MARQUE 
WHERE MARQUE_DISPLAY = 1 
ORDER BY MARQUE_SORT
```

**Marques TOP en premier:**
```html
<select name="form-marq" id="form-marq">
  <option value="0">Constructeur</option>
  <option value="45" class="favorite">CHRYSLER</option>  <!-- MARQUE_TOP=1 -->
  <option value="12">ABARTH</option>
  <option value="78">CITROËN</option>
</select>
```

**Cascade AJAX:**

1. **Sélection marque → Années:**
```javascript
$("#form-marq").change(function(){
  $("#form-year").load(
    "_form.get.car.year.php?formCarMarqueid=" + $("#form-marq").val()
  );
  document.getElementById("form-year").disabled = false;
});
```

2. **Sélection année → Modèles:**
```javascript
$("#form-year").change(function(){
  $("#form-model").load(
    "_form.get.car.modele.php?formCarMarqueid=" + $("#form-marq").val() + 
    "&formCarMarqueYear=" + $("#form-year").val()
  );
  document.getElementById("form-model").disabled = false;
});
```

3. **Sélection modèle → Motorisations:**
```javascript
$("#form-model").change(function(){
  $("#form-type").load(
    "_form.get.car.type.php?formCarMarqueid=" + $("#form-marq").val() + 
    "&formCarMarqueYear=" + $("#form-year").val() + 
    "&formCarModelid=" + $("#form-model").val()
  );
  document.getElementById("form-type").disabled = false;
});
```

4. **Sélection motorisation → Redirection:**
```javascript
function MM_jumpMenu(targ, selObj, restore) {
  eval(targ + ".location='" + selObj.options[selObj.selectedIndex].value + "'");
}
```

---

## 3. LOGIQUE PAGE FICHE PRODUIT

### 3.1 Validation

```sql
SELECT 
  PIECE_REF, PIECE_DES, PIECE_NAME, PIECE_NAME_COMP, 
  COALESCE(PSF_SIDE, PIECE_NAME_SIDE) AS PIECE_NAME_SIDE,
  PIECE_DISPLAY,
  PIECE_HAS_IMG,  
  PM_NAME, PM_LOGO, 
  COALESCE(PIECE_DES, PM_QUALITY) AS PM_QUALITY
FROM PIECES_RELATION_TYPE
JOIN PIECES_SIDE_FILTRE ON PSF_ID = RTP_PSF_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_MARQUE ON PM_ID = PIECE_PM_ID
WHERE RTP_TYPE_ID = $this_type_id 
  AND RTP_PIECE_ID = $this_piece_id
```

→ Si `PIECE_DISPLAY = 0` ou pas trouvé: Page 412

### 3.2 Meta-Tags Fiche

```php
$pagetitle = $PIECE_NAME . " " . $PIECE_NAME_SIDE . " " . 
             $PIECE_NAME_COMP . " " . $PM_NAME . " " . $PIECE_REF;

$pagedescription = $pagetitle;
$pagekeywords = $pagetitle;

$pageRobots = "noindex, nofollow";  // Fiches NON indexées
$relfollow = 0;
```

### 3.3 Image Principale

**Si PIECE_HAS_IMG = 1:**
```sql
SELECT CONCAT('rack/', PMI_FOLDER, '/', PMI_NAME, '.webp') AS PIECE_IMG 
FROM PIECES_MEDIA_IMG 
WHERE PMI_PIECE_ID = $this_piece_id 
  AND PMI_DISPLAY = 1
```

**Affichage:**
```html
<img src="<?php echo $domain; ?>/<?php echo $photo_link; ?>" 
     alt="<?php echo $photo_alt; ?>" 
     title="<?php echo $photo_title; ?>" 
     class="w-100" />
```

### 3.4 Critères Techniques

**Requête UNION (critères génériques + spécifiques véhicule):**

```sql
-- Critères génériques du produit
SELECT DISTINCT 
  PCL_CRI_ID,
  PCL_CRI_CRITERIA,    -- "Diamètre"
  PC_CRI_VALUE AS PCL_VALUE,  -- "28"
  PCL_CRI_UNIT,        -- "mm"
  PCL_SORT,
  PCL_LEVEL
FROM PIECES_CRITERIA
JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = PC_CRI_ID 
  AND PCL_PG_PID = PC_PG_PID 
  AND PC_DISPLAY = 1
WHERE PC_PIECE_ID = $this_piece_id 
  AND PCL_DISPLAY = 1 

UNION 

-- Critères spécifiques au véhicule
SELECT DISTINCT 
  PCL_CRI_ID,
  PCL_CRI_CRITERIA,
  RCP_CRI_VALUE AS PCL_VALUE,
  PCL_CRI_UNIT,
  PCL_SORT,
  PCL_LEVEL
FROM PIECES_RELATION_CRITERIA
JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = RCP_CRI_ID 
  AND PCL_PG_PID = RCP_PG_PID 
  AND RCP_DISPLAY = 1
WHERE RCP_TYPE_ID = $this_type_id 
  AND RCP_PIECE_ID = $this_piece_id 
  AND PCL_DISPLAY = 1 

ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
```

**Affichage:**
```html
<h2>Critères techniques</h2>
<div class="col-7">Diamètre</div>
<div class="col-5">28 mm</div>

<div class="col-7">Longueur</div>
<div class="col-5">350 mm</div>

<div class="col-7">Filetage</div>
<div class="col-5">M14x1.5</div>
```

### 3.5 Composition (Kits)

```sql
SELECT DISTINCT PLI_QUANTITY, PIECE_NAME  
FROM PIECES_LIST
JOIN PIECES ON PIECE_ID = PLI_PIECE_COMPONENT
WHERE PLI_PIECE_ID = $this_piece_id 
ORDER BY PLI_SORT
```

**Affichage:**
```html
<h2>Composition</h2>
2 x Rotule de suspension
2 x Écrou
2 x Graisse
```

### 3.6 Références OEM (Origine)

**Requête marques OEM:**
```sql
SELECT DISTINCT PRB_ID, PRB_NAME 
FROM PIECES_REF_OEM
JOIN PIECES_REF_BRAND ON PRB_ID = PRO_PRB_ID
WHERE PRO_PIECE_ID = $this_piece_id 
ORDER BY PRB_NAME
```

**Pour chaque marque, requête références:**
```sql
SELECT PRO_OEM 
FROM PIECES_REF_OEM
WHERE PRO_PIECE_ID = $this_piece_id 
  AND PRO_PRB_ID = $prb_id
```

**Affichage:**
```html
<h2>Ref. OEM</h2>

<div class="extratitle">CHRYSLER</div>
<div class="extraline1">04782769AA</div>
<div class="extraline2">4782769AA</div>

<div class="extratitle">DODGE</div>
<div class="extraline1">04782769AA</div>
```

**Alternance couleur lignes:** `extraline1` / `extraline2`

### 3.7 Références Équipementiers

**Requête marques équipementiers:**
```sql
SELECT DISTINCT PRB_ID, PRB_NAME
FROM PIECES_REF_SEARCH
JOIN PIECES_REF_BRAND ON PRB_ID = PRS_PRB_ID 
  AND PRS_KIND IN (4, 2)  -- 4=OEM, 2=Équipementier
WHERE PRS_PIECE_ID = $this_piece_id 
ORDER BY PRB_NAME
```

**Pour chaque marque:**
```sql
SELECT PRS_REF
FROM PIECES_REF_SEARCH
WHERE PRS_PIECE_ID = $this_piece_id 
  AND PRS_PRB_ID = $prb_id
```

**Affichage:**
```html
<h2>Ref. Equipementiers</h2>

<div class="extratitle">TRW</div>
<div class="extraline1">JBJ123</div>
<div class="extraline2">JBJ124</div>

<div class="extratitle">LEMFÖRDER</div>
<div class="extraline1">12345</div>
```

### 3.8 Compatibilité Véhicules

**Étape 1: Marques compatibles**
```sql
SELECT DISTINCT MARQUE_ID, MARQUE_NAME 
FROM PIECES_RELATION_TYPE
JOIN AUTO_TYPE ON TYPE_ID = RTP_TYPE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = TYPE_MARQUE_ID
WHERE RTP_PIECE_ID = $this_piece_id 
  AND TYPE_DISPLAY = 1 
  AND MARQUE_DISPLAY = 1
ORDER BY MARQUE_SORT
```

**Étape 2: Pour chaque marque, modèles compatibles**
```sql
SELECT DISTINCT MODELE_ID, MODELE_NAME 
FROM PIECES_RELATION_TYPE
JOIN AUTO_TYPE ON TYPE_ID = RTP_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
WHERE RTP_PIECE_ID = $this_piece_id  
  AND TYPE_DISPLAY = 1 
  AND TYPE_MARQUE_ID = $marque_id 
  AND MODELE_DISPLAY = 1
ORDER BY MODELE_SORT
```

**Étape 3: Pour chaque modèle, motorisations compatibles**
```sql
SELECT DISTINCT TYPE_ID, TYPE_NAME, TYPE_FUEL, TYPE_POWER_PS 
FROM PIECES_RELATION_TYPE
JOIN AUTO_TYPE ON TYPE_ID = RTP_TYPE_ID
WHERE RTP_PIECE_ID = $this_piece_id 
  AND TYPE_DISPLAY = 1 
  AND TYPE_MODELE_ID = $modele_id
ORDER BY TYPE_SORT
```

**Affichage:**
```html
<h2>Peut être montée sur</h2>

<div class="extratitle">CHRYSLER</div>
<div class="col-4">PT CRUISER</div>
<div class="col-3">2.0</div>
<div class="col-3">Essence</div>
<div class="col-2">141 Ch</div>

<div class="col-4">PT CRUISER</div>
<div class="col-3">2.4</div>
<div class="col-3">Essence</div>
<div class="col-2">143 Ch</div>
```

### 3.9 Modal Fiche (Appel AJAX)

**Fichier:** `v7.products.fiche.call.php`

**HTML Modal:**
```html
<div class="modal" id="pieceTechnicalModal">
  <div class="modal-dialog modal-lg">
    <div class="modal-content">
      <div class="modal-body p-0 m-0">&nbsp;</div>
    </div>
  </div>
</div>
```

**JavaScript:**
```javascript
$('#pieceTechnicalModal').on('show.bs.modal', function (event) {
  var button = $(event.relatedTarget);
  var recipient = button.data('whatever');  // "12345/16581"
  var modal = $(this);
  
  var url = "<?php echo $domain; ?>/fiche/" + recipient;
  
  $(".modal-body").html(
    '<iframe width="100%" height="497" frameborder="0" src="'+url+'"></iframe>'
  );
});
```

**Fonctionnement:**
1. Clic bouton "Voir fiche" avec `data-whatever="12345/16581"`
2. Modal Bootstrap s'ouvre
3. JavaScript injecte iframe avec URL `/fiche/12345/16581`
4. Page fiche s'affiche dans iframe

---

## 4. TABLES BASE DE DONNÉES

### 4.1 PIECES (Produits)

**Colonnes principales:**
- `PIECE_ID` (PK)
- `PIECE_REF` - Référence (ex: "JBJ123")
- `PIECE_REF_CLEAN` - Référence nettoyée pour recherche
- `PIECE_NAME` - Nom principal (ex: "Rotule de suspension")
- `PIECE_NAME_SIDE` - Côté (ex: "Avant gauche")
- `PIECE_NAME_COMP` - Complément (ex: "avec rotule de direction")
- `PIECE_DES` - Description
- `PIECE_PG_ID` - FK vers PIECES_GAMME
- `PIECE_PM_ID` - FK vers PIECES_MARQUE (équipementier)
- `PIECE_FIL_ID` - FK vers filtre (sous-catégorie)
- `PIECE_DISPLAY` - Actif (0/1)
- `PIECE_HAS_IMG` - Possède image (0/1)
- `PIECE_HAS_OEM` - Possède refs OEM (0/1)
- `PIECE_QTY_SALE` - Quantité vente (1, 2, 4...)
- `PIECE_QTY_PACK` - Quantité conditionnement

### 4.2 PIECES_RELATION_TYPE (Compatibilité produit-véhicule)

**Colonnes:**
- `RTP_ID` (PK)
- `RTP_PIECE_ID` - FK PIECES
- `RTP_TYPE_ID` - FK AUTO_TYPE
- `RTP_PG_ID` - FK PIECES_GAMME
- `RTP_PM_ID` - FK PIECES_MARQUE
- `RTP_PSF_ID` - FK PIECES_SIDE_FILTRE

**Rôle:** Table pivot qui lie chaque produit à tous les véhicules compatibles

### 4.3 PIECES_PRICE (Prix)

**Colonnes:**
- `PRI_ID` (PK)
- `PRI_PIECE_ID` - FK PIECES
- `PRI_VENTE_HT` - Prix vente HT
- `PRI_VENTE_TTC` - Prix vente TTC
- `PRI_CONSIGNE_TTC` - Consigne TTC
- `PRI_DISPO` - Disponibilité
- `PRI_TYPE` - Type prix (0=normal, 1=promo)

### 4.4 PIECES_GAMME (Gammes produits)

**Colonnes:**
- `PG_ID` (PK)
- `PG_NAME` - Nom complet
- `PG_ALIAS` - Slug URL
- `PG_NAME_URL` - Nom pour URLs
- `PG_NAME_META` - Nom pour meta tags
- `PG_IMG` - Image (WebP/JPG)
- `PG_WALL` - Wallpaper
- `PG_MF_ID` - FK CATALOG_GAMME_FAMILY
- `PG_LEVEL` - Niveau (1 ou 2)
- `PG_DISPLAY` - Actif (0/1)
- `PG_SORT` - Ordre tri

### 4.5 PIECES_MARQUE (Équipementiers)

**Colonnes:**
- `PM_ID` (PK)
- `PM_NAME` - Nom marque
- `PM_ALIAS` - Slug URL
- `PM_LOGO` - Logo (WebP/PNG)
- `PM_QUALITY` - Qualité
- `PM_OES` - 'A' (Aftermarket) ou 'O' (OES)
- `PM_NB_STARS` - Étoiles performance (1-6)
- `PM_DISPLAY` - Actif (0/1)
- `PM_SORT` - Ordre tri

### 4.6 PIECES_SIDE_FILTRE (Côtés)

**Colonnes:**
- `PSF_ID` (PK)
- `PSF_SIDE` - Nom côté (Avant, Arrière, Gauche, Droite...)
- `PSF_SORT` - Ordre tri

**Valeur spéciale:** `PSF_ID = 9999` → Non spécifié (exclu des filtres)

### 4.7 PIECES_MEDIA_IMG (Images produits)

**Colonnes:**
- `PMI_ID` (PK)
- `PMI_PIECE_ID` - FK PIECES
- `PMI_FOLDER` - Dossier rack (ex: "12")
- `PMI_NAME` - Nom fichier (ex: "12345")
- `PMI_DISPLAY` - Actif (0/1)

**Path complet:** `rack/{PMI_FOLDER}/{PMI_NAME}.webp`

### 4.8 PIECES_CRITERIA (Critères techniques génériques)

**Colonnes:**
- `PC_ID` (PK)
- `PC_PIECE_ID` - FK PIECES
- `PC_PG_PID` - Gamme parente
- `PC_CRI_ID` - FK critère
- `PC_CRI_VALUE` - Valeur critère
- `PC_DISPLAY` - Actif (0/1)

### 4.9 PIECES_RELATION_CRITERIA (Critères spécifiques véhicule)

**Colonnes:**
- `RCP_ID` (PK)
- `RCP_PIECE_ID` - FK PIECES
- `RCP_TYPE_ID` - FK AUTO_TYPE
- `RCP_PG_PID` - Gamme parente
- `RCP_CRI_ID` - FK critère
- `RCP_CRI_VALUE` - Valeur spécifique
- `RCP_DISPLAY` - Actif (0/1)

### 4.10 PIECES_CRITERIA_LINK (Définition critères)

**Colonnes:**
- `PCL_ID` (PK)
- `PCL_CRI_ID` - ID critère
- `PCL_PG_PID` - Gamme parente
- `PCL_CRI_CRITERIA` - Nom critère ("Diamètre")
- `PCL_CRI_UNIT` - Unité ("mm")
- `PCL_LEVEL` - Niveau importance (1 ou 2)
- `PCL_SORT` - Ordre affichage
- `PCL_DISPLAY` - Actif (0/1)

### 4.11 PIECES_REF_OEM (Références origine)

**Colonnes:**
- `PRO_ID` (PK)
- `PRO_PIECE_ID` - FK PIECES
- `PRO_PRB_ID` - FK PIECES_REF_BRAND
- `PRO_OEM` - Référence OEM

### 4.12 PIECES_REF_SEARCH (Références équipementiers)

**Colonnes:**
- `PRS_ID` (PK)
- `PRS_PIECE_ID` - FK PIECES
- `PRS_PRB_ID` - FK PIECES_REF_BRAND
- `PRS_REF` - Référence
- `PRS_KIND` - Type (2=équipementier, 4=OEM)

### 4.13 PIECES_REF_BRAND (Marques références)

**Colonnes:**
- `PRB_ID` (PK)
- `PRB_NAME` - Nom marque

### 4.14 PIECES_LIST (Composition kits)

**Colonnes:**
- `PLI_ID` (PK)
- `PLI_PIECE_ID` - FK PIECES (produit parent)
- `PLI_PIECE_COMPONENT` - FK PIECES (composant)
- `PLI_QUANTITY` - Quantité
- `PLI_SORT` - Ordre affichage

### 4.15 AUTO_TYPE (Motorisations véhicules)

**Colonnes:**
- `TYPE_ID` (PK)
- `TYPE_MARQUE_ID` - FK AUTO_MARQUE
- `TYPE_MODELE_ID` - FK AUTO_MODELE
- `TYPE_NAME` - Nom motorisation ("2.0")
- `TYPE_ALIAS` - Slug URL ("2-0")
- `TYPE_FUEL` - Carburant (Essence/Diesel)
- `TYPE_POWER_PS` - Puissance ch
- `TYPE_POWER_KW` - Puissance kW
- `TYPE_DATE_START` - Date début production
- `TYPE_DATE_END` - Date fin production
- `TYPE_CAROSSERIE` - Type carrosserie
- `TYPE_CODE_MOTEUR` - Code moteur
- `TYPE_DISPLAY` - Actif (0/1)
- `TYPE_SORT` - Ordre tri

### 4.16 AUTO_MARQUE (Constructeurs)

**Colonnes:**
- `MARQUE_ID` (PK)
- `MARQUE_NAME` - Nom marque
- `MARQUE_ALIAS` - Slug URL
- `MARQUE_LOGO` - Logo
- `MARQUE_TOP` - Marque populaire (0/1)
- `MARQUE_DISPLAY` - Actif (0/1)
- `MARQUE_SORT` - Ordre tri

### 4.17 AUTO_MODELE (Modèles)

**Colonnes:**
- `MODELE_ID` (PK)
- `MODELE_MARQUE_ID` - FK AUTO_MARQUE
- `MODELE_NAME` - Nom modèle
- `MODELE_ALIAS` - Slug URL
- `MODELE_DISPLAY` - Actif (0/1)
- `MODELE_SORT` - Ordre tri

### 4.18 CATALOG_GAMME_FAMILY (Familles)

**Colonnes:**
- `MF_ID` (PK)
- `MF_NAME` - Nom famille ("Direction", "Freinage"...)
- `MF_ALIAS` - Slug URL

### 4.19 CATALOG_GAMME (Catalogue gammes)

**Colonnes:**
- `MC_ID` (PK)
- `MC_MF_PRIME` - FK famille primaire
- `MC_PG_ID` - FK PIECES_GAMME
- `MC_SORT` - Ordre tri

### 4.20 PIECES_GAMME_CROSS (Cross-reference gammes)

**Colonnes:**
- `PGC_ID` (PK)
- `PGC_PG_ID` - FK PIECES_GAMME (source)
- `PGC_PG_CROSS` - FK PIECES_GAMME (liée)
- `PGC_LEVEL` - Niveau relation

---

## 5. RÈGLES MÉTIER

### 5.1 Calcul Prix

**Formule:**
```
Prix final = PRI_VENTE_TTC × PIECE_QTY_SALE
Consigne = PRI_CONSIGNE_TTC × PIECE_QTY_SALE
Total TTC = Prix final + Consigne
```

**Exemple:**
- `PRI_VENTE_TTC` = 61.72 €
- `PIECE_QTY_SALE` = 2
- `PRI_CONSIGNE_TTC` = 25.00 €

**Résultat:**
- Prix final = 61.72 × 2 = 123.44 €
- Consigne = 25.00 × 2 = 50.00 €
- Total = 173.44 €

### 5.2 Qualité Produit

**Logique:**
```php
if ($PRI_CONSIGNE_TTC > 0) {
    $qualite = "Echange Standard";
} else if ($PM_OES == 'A') {
    $qualite = "AFTERMARKET";
} else if ($PM_OES == 'O') {
    $qualite = "OES";
}
```

**Signification:**
- **AFTERMARKET:** Pièce de rechange de qualité équivalente
- **OES:** Qualité équivalent origine (Original Equipment Supplier)
- **Echange Standard:** Pièce reconditionnée avec consigne

### 5.3 Affichage Étoiles

**Code:**
```php
$istars = 0;
// Étoiles pleines
while($istars < $PM_NB_STARS) { 
    echo '*'; 
    $istars++; 
}
// Étoiles vides
if($istars < 6) {
    echo "<u>";
    while($istars < 6) { 
        echo '*'; 
        $istars++; 
    }
    echo "</u>";
}
```

**Exemples:**
- 4 étoiles: `****<u>**</u>`
- 6 étoiles: `******`
- 1 étoile: `*<u>*****</u>`

### 5.4 Validation Affichage

**Conditions pour afficher un produit:**
1. `PIECE_DISPLAY = 1`
2. `PM_DISPLAY = 1` (marque active)
3. Relation existe dans `PIECES_RELATION_TYPE` pour le véhicule
4. `TYPE_DISPLAY = 1` (véhicule actif)
5. `PG_DISPLAY = 1` et `PG_LEVEL IN (1,2)` (gamme active)

### 5.5 Gestion Images

**Format selon device:**
```php
if($isMacVersion == false) {
    // Desktop/Mobile: WebP
    $image = "photo.webp";
} else {
    // Mac: JPG/PNG
    $image = str_replace(".webp", ".jpg", "photo.webp");
}
```

**Lazy loading:**
- `src="/upload/loading-min.gif"` → Image placeholder
- `data-src="vraie-url.jpg"` → Image réelle chargée au scroll

### 5.6 Construction Nom Complet Produit

**Formule:**
```php
$nom_complet = $PIECE_NAME . " " . 
               $PIECE_NAME_SIDE . " " . 
               $PIECE_NAME_COMP . " " . 
               $PM_NAME . " " . 
               $PIECE_REF;
```

**Exemple:**
```
"Rotule de suspension Avant gauche avec rotule de direction TRW JBJ123"
```

---

## RÉSUMÉ EXTRACTION

### Fichiers Analysés
1. `v7.products.car.gamme.php` (88 KB) - Page listing
2. `v7.products.fiche.php` (20 KB) - Page fiche
3. `products.car.gamme.fiche.php` (19 KB) - Fiche alternative
4. `config_v7.model.pg.php` (2.2 KB) - Fonctions helper
5. `v7.products.fiche.call.php` (1.2 KB) - Modal AJAX
6. `products.car.gamme.fiche.call.php` (1.2 KB) - Modal fiche

### Fonctionnalités Documentées

**Page Listing:**
- ✅ Validation URL (gamme + véhicule)
- ✅ Comptage articles disponibles
- ✅ Calcul prix minimum
- ✅ Récupération données gamme et véhicule
- ✅ Système filtrage 4 niveaux (côté, qualité, étoiles, équipementiers)
- ✅ Listing produits groupés par sous-catégorie
- ✅ Calcul prix avec consigne
- ✅ Gestion images lazy loading
- ✅ Attributs filtrage JavaScript
- ✅ Cross-selling (même famille + à contrôler)
- ✅ Sélecteur véhicule cascade AJAX

**Page Fiche:**
- ✅ Validation produit
- ✅ Image principale
- ✅ Critères techniques (génériques + spécifiques véhicule)
- ✅ Composition kits
- ✅ Références OEM
- ✅ Références équipementiers
- ✅ Compatibilité véhicules (marques/modèles/types)
- ✅ Modal iframe AJAX

**Base de Données:**
- ✅ 20 tables documentées avec colonnes
- ✅ Requêtes SQL complètes
- ✅ Relations entre tables

**Règles Métier:**
- ✅ Calcul prix (vente + consigne)
- ✅ Logique qualité (Aftermarket/OES/Echange Standard)
- ✅ Affichage étoiles performance
- ✅ Validation affichage
- ✅ Gestion images (WebP/JPG)
- ✅ Construction noms produits

---

**FIN DE L'EXTRACTION**

*Document généré le 22 novembre 2025*  
*Extraction logique métier produits Automecanik*  
*Documentation technique complète du système existant*
