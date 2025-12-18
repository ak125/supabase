# EXTRACTION LOGIQUE RECHERCHE - AUTOMECANIK
**Date:** 22 novembre 2025  
**Fichiers analysés:** 4 fichiers PHP (52 KB)  
**Objectif:** Documentation de la logique métier recherche existante

---

## 1. ARCHITECTURE SYSTÈME RECHERCHE

### 1.1 Deux Types de Recherche

**A. Recherche par Référence** (`v7.search.php`, `v8.search.php`)
- Recherche par numéro de pièce/référence
- Table utilisée: `PIECES_REF_SEARCH`
- Champ recherche: `PRS_SEARCH`
- URL: `/search/?questCleaned={reference}`

**B. Recherche Type Mine** (`search.mine.php`, `v7.search.mine.php`)
- Recherche véhicule par code CNIT
- Table utilisée: `AUTO_TYPE_NUMBER_CODE`
- Champ recherche: `TNC_CNIT`
- URL: `/searchmine/` (POST)

---

## 2. RECHERCHE PAR RÉFÉRENCE (v7.search.php)

### 2.1 URL et Paramètres

**URL Structure:**
```
/search/?questCleaned={reference}

Exemple:
/search/?questCleaned=JBJ123
```

**Récupération paramètres:**
```php
if(isset($_GET['questCleaned'])) {
    $quest = $_GET["questCleaned"];
    $questCleaned = ClearSearchQuest($quest);
} else {
    $quest = $_POST["quest"];
    $questCleaned = ClearSearchQuest($quest);
}
```

**Type page:** `search`

### 2.2 Fonction Nettoyage Requête

**Fonction:** `ClearSearchQuest($quest)`

**Rôle:**
- Nettoie la requête de recherche
- Supprime espaces, caractères spéciaux
- Uniformise format pour correspondance base de données

**Usage:**
```php
$questCleaned = ClearSearchQuest($quest);
// Entrée: "JBJ 123" → Sortie: "JBJ123"
```

### 2.3 Comptage Résultats

**Requête:**
```sql
SELECT DISTINCT PIECE_ID
FROM PIECES_REF_SEARCH
INNER JOIN PIECES ON PIECE_ID = PRS_PIECE_ID
WHERE PRS_SEARCH = '$questCleaned' 
  AND PIECE_DISPLAY = 1
```

**Variable résultat:**
```php
$GammeCarCountArticle = $request_item_count->num_rows;
```

**Affichage:**
```html
<b>42</b> produits disponibles
```

### 2.4 Meta-Tags et SEO

**Configuration:**
```php
$pagetitle = "Pièce détachée auto prix pas cher réf : " . $quest;
$pagedescription = "Votre résultat de recherche pour : " . $quest;
$pagekeywords = $quest;
$pageh1 = "Résultat de recherche pour : " . $quest;

// Nettoyage
$pagetitle = content_cleaner($pagetitle);
$pagedescription = content_cleaner($pagedescription);
$pagekeywords = content_cleaner($pagekeywords);
$pageh1 = content_cleaner($pageh1);

// Robots
$pageRobots = "noindex, nofollow";
$relfollow = 0;
```

**Important:** Pages recherche NON indexées par Google

### 2.5 Fil d'Ariane

**Configuration:**
```php
$arianefile = "search";
$arianetitle = $quest;
```

**Affichage:**
```html
Accueil > Recherche > JBJ123
```

### 2.6 Système de Filtrage

#### Filtre A: Gamme de Produit (PG_ID)

**Requête:**
```sql
SELECT DISTINCT PG_ID, PG_NAME, PG_ALIAS, COUNT(PIECE_ID) AS NBP 
FROM PIECES_REF_SEARCH
INNER JOIN PIECES ON PIECE_ID = PRS_PIECE_ID  
INNER JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
WHERE PRS_SEARCH = '$questCleaned' 
  AND PIECE_DISPLAY = 1 
  AND PG_DISPLAY = 1
GROUP BY PIECE_PG_ID
ORDER BY PIECE_PG_ID, PIECE_SORT
```

**Affichage HTML:**
```html
<form>
  <div></div>
  <b>Gamme de produit</b>
  <label>
    <input type="checkbox" name="fl-pgselect" 
           value="rotule-de-suspension" 
           id="rotule-de-suspension" />
    Rotule de suspension (15)
  </label>
  <label>
    <input type="checkbox" name="fl-pgselect" 
           value="rotule-de-direction" 
           id="rotule-de-direction" />
    Rotule de direction (8)
  </label>
</form>
```

**Condition affichage:** Seulement si `num_rows > 1`

**Format:** `{nom_gamme} ({nombre_produits})`

#### Filtre B: Qualité (PM_OES)

**Requête:**
```sql
SELECT DISTINCT PM_OES
FROM PIECES_REF_SEARCH
INNER JOIN PIECES_REF_BRAND ON PRB_ID = PRS_PRB_ID
INNER JOIN PIECES ON PIECE_ID = PRS_PIECE_ID 
INNER JOIN PIECES_PRICE ON PRI_PIECE_ID = PIECE_ID 		
INNER JOIN PIECES_MARQUE ON PM_ID = PRI_PM_ID
WHERE PRS_SEARCH = '$questCleaned' 
  AND PIECE_DISPLAY = 1 
  AND PM_DISPLAY = 1 
  AND PRI_DISPO = 1 
  AND PM_OES IS NOT NULL
ORDER BY PM_OES
```

**Logique conversion:**
```php
if($this_pm_quality == 'A') {
    $this_pm_quality = "AFTERMARKET";
} else {
    $this_pm_quality = "OES";
}
```

**Valeurs affichées:**
- AFTERMARKET
- OES
- Echange Standard (ajouté manuellement)

**Affichage HTML:**
```html
<form>
  <div></div>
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

#### Filtre C: Étoiles (PM_NB_STARS)

**Requête:**
```sql
SELECT DISTINCT PM_NB_STARS 
FROM PIECES_REF_SEARCH
INNER JOIN PIECES_REF_BRAND ON PRB_ID = PRS_PRB_ID
INNER JOIN PIECES ON PIECE_ID = PRS_PIECE_ID 
INNER JOIN PIECES_PRICE ON PRI_PIECE_ID = PIECE_ID 		
INNER JOIN PIECES_MARQUE ON PM_ID = PRI_PM_ID
WHERE PRS_SEARCH = '$questCleaned' 
  AND PIECE_DISPLAY = 1 
  AND PM_DISPLAY = 1 
  AND PRI_DISPO = 1 
  AND PM_NB_STARS > 0
ORDER BY PM_NB_STARS DESC
```

**Affichage étoiles:**
```php
$istars = 0;
while($istars < $this_pm_stars) { 
    echo '*'; 
    $istars++; 
}
if($istars < 6) {
    echo "<u>";
    while($istars < 6) { 
        echo '*'; 
        $istars++; 
    }
    echo "</u>";
}
```

**Alias filtres:**
- `st1ars` → 1 étoile
- `st2ars` → 2 étoiles
- `st3ars` → 3 étoiles
- `st4ars` → 4 étoiles
- `st5ars` → 5 étoiles
- `st6ars` → 6 étoiles

**Affichage HTML:**
```html
<form>
  <div></div>
  <b>Etoiles</b>
  <label class="stars">
    <input type="checkbox" name="fl-starsselect" 
           value="st4ars" id="st4ars" />
    ****<u>**</u>
  </label>
  <label class="stars">
    <input type="checkbox" name="fl-starsselect" 
           value="st5ars" id="st5ars" />
    *****<u>*</u>
  </label>
</form>
```

#### Filtre D: Équipementiers (PM_ID)

**Requête:**
```sql
SELECT DISTINCT PM_ID, PM_NAME, PM_ALIAS  
FROM PIECES_REF_SEARCH
INNER JOIN PIECES ON PIECE_ID = PRS_PIECE_ID
INNER JOIN PIECES_MARQUE ON PM_ID = PIECE_PM_ID
WHERE PRS_SEARCH = '$questCleaned' 
  AND PIECE_DISPLAY = 1 
  AND PM_DISPLAY = 1
ORDER BY PM_SORT
```

**Affichage HTML:**
```html
<form>
  <div></div>
  <b>Equipementiers</b>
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

### 2.7 Listing Résultats (v7)

#### Étape 1: Groupement par Gamme

**Requête:**
```sql
SELECT DISTINCT PG_ID, PG_NAME, PG_ALIAS 
FROM PIECES_REF_SEARCH
INNER JOIN PIECES ON PIECE_ID = PRS_PIECE_ID  
INNER JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
WHERE PRS_SEARCH = '$questCleaned' 
  AND PIECE_DISPLAY = 1 
  AND PG_DISPLAY = 1
GROUP BY PIECE_PG_ID
ORDER BY PIECE_PG_ID, PIECE_SORT
```

**Pour chaque gamme:**
```html
<div class="flower itemsTitle" 
     data-id="rotule-de-suspension" 
     data-category="rotule-de-suspension">
  <h2>Rotule de suspension</h2>
  <div></div>
</div>
```

#### Étape 2: Produits de la Gamme

**Requête:**
```sql
SELECT DISTINCT 
  PIECE_ID,
  PIECE_REF,
  PIECE_NAME,
  PIECE_NAME_COMP,
  PIECE_NAME_SIDE,
  PRS_REF,
  PIECE_HAS_IMG,
  PIECE_HAS_OEM,
  PIECE_QTY_SALE,
  PIECE_QTY_PACK,
  PIECE_WEIGHT_KGM,
  PM_ID,
  PM_NAME,
  PM_LOGO,
  COALESCE(PIECE_DES, PM_QUALITY) AS PM_QUALITY,
  PM_OES,
  PM_NB_STARS,
  PRB_NAME
FROM PIECES_REF_SEARCH
INNER JOIN PIECES_REF_BRAND ON PRB_ID = PRS_PRB_ID
INNER JOIN PIECES ON PIECE_ID = PRS_PIECE_ID 
INNER JOIN PIECES_PRICE ON PRI_PIECE_ID = PIECE_ID 		
INNER JOIN PIECES_MARQUE ON PM_ID = PRI_PM_ID
WHERE PRS_SEARCH = '$questCleaned' 
  AND PIECE_PG_ID = $filter_pg_id 
  AND PIECE_DISPLAY = 1 
  AND PM_DISPLAY = 1 
  AND PRI_DISPO = 1 
ORDER BY PRS_KIND, PIECE_QTY_SALE * PRI_VENTE_TTC
```

**Tri résultats:**
1. `PRS_KIND` → Type référence (OEM prioritaire)
2. `PIECE_QTY_SALE * PRI_VENTE_TTC` → Prix total croissant

### 2.8 Calcul Prix par Produit

**Étape 1: Récupération prix**
```sql
SELECT 
  PRI_CONSIGNE_TTC,
  PRI_VENTE_HT,
  PRI_VENTE_TTC
FROM PIECES_PRICE 
WHERE PRI_PIECE_ID = $piece_id 
ORDER BY PRI_TYPE DESC
```

**Étape 2: Calcul**
```php
$price_PV_TTC = $PRI_VENTE_TTC * $PIECE_QTY_SALE;
$price_CS_TTC = $PRI_CONSIGNE_TTC * $PIECE_QTY_SALE;
```

**Étape 3: Détection Echange Standard**
```php
if($price_CS_TTC > 0) {
    $this_pm_quality = "Echange Standard";
    $filter_pm_quality_alias = url_title($this_pm_quality);
}
```

### 2.9 Images Produits

**Si PIECE_HAS_IMG = 1:**
```sql
SELECT CONCAT('rack/', PMI_FOLDER, '/', PMI_NAME) AS PIECE_IMG 
FROM PIECES_MEDIA_IMG 
WHERE PMI_PIECE_ID = $piece_id 
  AND PMI_DISPLAY = 1
```

**Si pas d'image:**
```php
$photo_link = "upload/articles/no.png";
$photo_alt = "";
$photo_title = "";
```

**Alt et Title:**
```php
$photo_alt = $PIECE_NAME . " " . $PIECE_NAME_SIDE . " " . 
             $PIECE_NAME_COMP . " " . $PM_NAME . " " . $PIECE_REF;

$photo_title = $PIECE_NAME . " " . $PIECE_NAME_SIDE . " " . 
               $PIECE_NAME_COMP . " " . $marque_name_site . " " . 
               $modele_name_site . " " . $PM_NAME . " " . $PIECE_REF;
```

### 2.10 Attributs Filtrage JavaScript

**Construction data-category:**
```php
$filter_pg_alias = $PG_ALIAS;                            // "rotule-de-suspension"
$filter_pm_quality_alias = url_title($this_pm_quality); // "aftermarket"
$filter_pm_stars_alias = "st" . $PM_NB_STARS . "ars";   // "st4ars"
$filter_pm_alias = $PM_ALIAS;                            // "trw"
```

**Affichage produit:**
```html
<div class="flower" 
     data-id="ref12345" 
     data-category="rotule-de-suspension aftermarket st4ars trw">
  
  <div class="itemsBloc">
    
    <!-- Logo équipementier -->
    <img data-src="/upload/equipementiers-automobiles/trw.webp" 
         src="/upload/loading-min.gif" 
         alt="TRW" 
         width="75" height="60" 
         class="pm lazy" />
    
    <!-- Qualité + Étoiles -->
    <div class="pm">
      AFTERMARKET<br>
      <b>****<u>**</u></b>
    </div>
    
    <!-- Image produit -->
    <img data-src="/rack/12/12345.webp" 
         src="/upload/loading-min.gif" 
         alt="Rotule de suspension TRW JBJ123" 
         width="360" height="360" 
         class="tech lazy" />
    
    <!-- Nom + Référence -->
    <b>Rotule de suspension<br>TRW JBJ123</b>
    
    <!-- Prix -->
    <span class="price">
      61<strong>.72 €</strong>
      <br>
      <u>Prix TTC</u>
    </span>
    
    <!-- Boutons -->
    <button type="button" class="btn view" 
            data-toggle="modal" 
            data-target="#pieceTechnicalModal" 
            data-whatever="12345/0">
      <i class="pe-7s-look"></i>
    </button>
    <button type="button" class="btn cart" 
            data-toggle="modal" 
            data-target="#addtomyCart" 
            data-whatever="12345">
      <i class="pe-7s-cart"></i>
    </button>
  </div>
  
</div>
```

### 2.11 JavaScript Filtrage Client-Side

**Code complet:**
```javascript
var $filterCheckboxes = $('input[type="checkbox"]');

$filterCheckboxes.on('change', function() {
  
  var selectedFilters = {};
  
  // Grouper filtres par name
  $filterCheckboxes.filter(':checked').each(function() {
    if (!selectedFilters.hasOwnProperty(this.name)) {
      selectedFilters[this.name] = [];
    }
    selectedFilters[this.name].push(this.value);
  });
  
  // Tous les produits
  var $filteredResults = $('.flower');
  
  // Pour chaque groupe de filtres
  $.each(selectedFilters, function(name, filterValues) {
    
    // Filtrer produits
    $filteredResults = $filteredResults.filter(function() {
      
      var matched = false;
      var currentFilterValues = $(this).data('category').split(' ');
      
      // OR dans le groupe
      $.each(currentFilterValues, function(_, currentFilterValue) {
        if ($.inArray(currentFilterValue, filterValues) != -1) {
          matched = true;
          return false;  // break
        }
      });
      
      return matched;
    });
  });
  
  // Afficher uniquement produits filtrés
  $('.flower').hide().filter($filteredResults).show();
});
```

**Logique:**
- **OR dans un groupe:** Cocher "Avant" + "Arrière" → Affiche Avant OU Arrière
- **AND entre groupes:** Cocher "Avant" dans côté + "TRW" dans équipementier → Affiche Avant ET TRW uniquement

### 2.12 Lazy Loading Images

**JavaScript:**
```javascript
!function(e){
  function t(e,t){
    var n=new Image,r=e.getAttribute("data-src");
    n.onload=function(){
      e.parent?e.parent.replaceChild(n,e):e.src=r,t&&t()
    },
    n.src=r
  }
  
  for(var n=new Array,r=function(e,t){
    if(document.querySelectorAll)
      t=document.querySelectorAll(e);
    return t
  }("img.lazy"),l=function(){
    for(var r=0;r<n.length;r++)
      l=n[r],o=void 0,
      (o=l.getBoundingClientRect()).top>=0&&
      o.left>=0&&
      o.top<=(e.innerHeight||document.documentElement.clientHeight)&&
      t(n[r],function(){n.splice(r,r)});
  },o=0;o<r.length;o++)
    n.push(r[o]);
  
  l(),
  function(t,n){
    e.addEventListener?this.addEventListener(t,n,!1):
    e.attachEvent?this.attachEvent("on"+t,n):
    this["on"+t]=n
  }("scroll",l)
}(this);
```

**Fonctionnement:**
1. Toutes images ont `src="/upload/loading-min.gif"` au chargement
2. URL réelle dans `data-src`
3. Quand image entre dans viewport → Chargement réel
4. Remplace placeholder par image réelle

### 2.13 Sticky Filtres Mobile

**JavaScript:**
```javascript
$(function() {
  $(window).scroll(function() {
    var scroll = $(window).scrollTop();
    if (scroll >= 197) {
      $(".containerfiltersmobile").addClass('sticky');
    } else {
      $(".containerfiltersmobile").removeClass("sticky");
    }
  });
});
```

**Comportement:**
- Scroll > 197px → Barre filtres devient sticky (reste visible)
- Scroll < 197px → Barre filtres normale

### 2.14 Modal Fiche Produit

**Bouton "Voir fiche":**
```html
<button type="button" class="btn view" 
        data-toggle="modal" 
        data-target="#pieceTechnicalModal" 
        data-whatever="12345/0">
  <i class="pe-7s-look"></i>
</button>
```

**JavaScript modal:**
```javascript
$('#pieceTechnicalModal').on('show.bs.modal', function (event) {
  var button = $(event.relatedTarget);
  var recipient = button.data('whatever');  // "12345/0"
  var modal = $(this);
  
  var url = "<?php echo $domain; ?>/fiche/" + recipient;
  
  $(".modal-body").html(
    '<iframe width="100%" height="497" frameborder="0" src="'+url+'"></iframe>'
  );
});
```

**Fichier inclus:**
```php
include('v7.products.fiche.call.php');
```

---

## 3. RECHERCHE PAR RÉFÉRENCE (v8.search.php)

### 3.1 Différences avec v7

**Principale différence:** Utilisation d'un modèle centralisé

**Fichier modèle:**
```php
require_once('v8model/items.php');
```

**Fonction modèle:**
```php
$result_items_list_array = get_search_items_list_array($questCleaned);
```

### 3.2 Comptage Résultats v8

**Méthode:**
```php
$GammeCarCountArticle = 0;
$GammeCarCountArticle = count(array_unique(array_column($result_items_list_array, 'PIECE_ID')));
```

**Différence v7:**
```php
// v7: Requête SQL directe
$query_item_count = "SELECT DISTINCT PIECE_ID FROM ...";
$request_item_count = $conn->query($query_item_count);
$GammeCarCountArticle = $request_item_count->num_rows;

// v8: Fonction modèle retourne array
$result_items_list_array = get_search_items_list_array($questCleaned);
$GammeCarCountArticle = count(array_unique(...));
```

### 3.3 Listing Résultats v8

**Méthode:**
```php
// Extraction IDs uniques
$result_bloc_listing = array_unique(array_column($result_items_list_array, 'PIECE_ID'));

// Parcours direct array
foreach ($result_bloc_listing as $result_row => $result_value) {
    $row_to_print = $result_row;
    
    // Extraction données
    $filter_pg_id = $result_items_list_array[$row_to_print]['PG_ID'];
    $filter_pg_name = $result_items_list_array[$row_to_print]['PG_NAME'];
    $this_piece_name = $result_items_list_array[$row_to_print]['PIECE_NAME'];
    $price_PV_TTC = $result_items_list_array[$row_to_print]['PRI_VENTE_TTC'] * 
                    $result_items_list_array[$row_to_print]['PIECE_QTY_SALE'];
    
    // Affichage produit
}
```

**Différence v7:**
```php
// v7: Double requête SQL (gammes puis produits)
$query_bloc_listing = "SELECT DISTINCT PG_ID, PG_NAME FROM ...";
$request_bloc_listing = $conn->query($query_bloc_listing);

while ($result_bloc_listing = $request_bloc_listing->fetch_assoc()) {
    $query_listing = "SELECT ... WHERE PIECE_PG_ID = $filter_pg_id";
    $request_listing = $conn->query($query_listing);
    
    while ($result_listing = $request_listing->fetch_assoc()) {
        // Affichage produit
    }
}
```

### 3.4 Critères Techniques v8

**Affichage:**
```php
$count_criteria = 0;
foreach ($result_items_list_array as $result_row_attribute) {
    if(($result_row_attribute['PIECE_ID'] == $piece_id_this) && ($count_criteria < 3)) {
        echo $result_row_attribute["PCL_CRI_CRITERIA"] . " : " . 
             "<span>" . $result_row_attribute["PCL_VALUE"] . " " . 
             $result_row_attribute["PCL_CRI_UNIT"] . "</span><br>";
        $count_criteria++;
    }
}
```

**HTML résultat:**
```html
<p>
  Diamètre : <span>28 mm</span><br>
  Longueur : <span>350 mm</span><br>
  Filetage : <span>M14x1.5</span><br>
</p>
```

**Différence v7:**
```php
// v7: Critères techniques commentés (non affichés)
/*$query_item_list_technical = "SELECT DISTINCT ...";
$request_item_list_technical = $conn->query($query_item_list_technical);
...*/
```

### 3.5 Logo Équipementier v8

**Image directement dans array:**
```php
$photo_link = $result_items_list_array[$row_to_print]['PIECE_IMG'];
```

**Différence v7:**
```php
// v7: Requête SQL séparée
$query_item_list_img = "SELECT CONCAT('rack/', ...) AS PIECE_IMG FROM ...";
$request_item_list_img = $conn->query($query_item_list_img);
$result_listing_img = $request_item_list_img->fetch_assoc();
$photo_link = $result_listing_img['PIECE_IMG'];
```

### 3.6 Comparaison v7 vs v8

| Aspect | v7 | v8 |
|--------|----|----|
| **Architecture** | Requêtes SQL directes | Modèle centralisé |
| **Comptage** | `$conn->query()` | `count(array_unique())` |
| **Listing** | Double boucle SQL | Foreach array |
| **Images** | Requête SQL séparée | Inclus dans array |
| **Critères** | Non affichés | Affichés (3 max) |
| **Performance** | Multiple queries | Single query + array |
| **Taille fichier** | 619 lignes (24 KB) | 547 lignes (22 KB) |

**Avantage v8:**
- Moins de requêtes SQL
- Code plus maintenable (logique centralisée)
- Affichage critères techniques

**Avantage v7:**
- Plus simple à comprendre
- Pas de dépendance modèle externe

---

## 4. RECHERCHE TYPE MINE (search.mine.php)

### 4.1 URL et Paramètres

**URL:**
```
/searchmine/ (POST uniquement)
```

**Paramètres POST:**
```php
$quest = $_POST['MINE'];          // Code CNIT (ex: "WVWZZZ3CZXE012345")
$ask2page = $_POST['ASK2PAGE'];   // 1 ou 2
$pg_id = $_POST['PGMINE'];        // ID gamme (mode 2 uniquement)
```

### 4.2 Mode 1: Recherche Véhicule Seul

**Objectif:** Trouver véhicule par code CNIT et rediriger vers page véhicule

**Paramètres:**
- `ASK2PAGE = 1`
- `MINE = {code_cnit}`

**Requête SQL:**
```sql
SELECT DISTINCT 
  TYPE_ID,
  TYPE_ALIAS,
  MODELE_ID,
  MODELE_ALIAS,
  MARQUE_ID,
  MARQUE_ALIAS
FROM AUTO_TYPE_NUMBER_CODE
JOIN AUTO_TYPE ON TYPE_ID = TNC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
WHERE TNC_CNIT LIKE '$quest' 
  AND TYPE_DISPLAY = 1
```

**Si véhicule trouvé:**
```php
$linktoCar = $domain . "/" . $Auto . "/" . 
             $MARQUE_ALIAS . "-" . $MARQUE_ID . "/" . 
             $MODELE_ALIAS . "-" . $MODELE_ID . "/" . 
             $TYPE_ALIAS . "-" . $TYPE_ID . ".html";
?>
<meta http-equiv="refresh" content="0; URL=<?php echo $linktoCar; ?>">
```

**Exemple redirection:**
```
/auto/chrysler-45/pt-cruiser-45031/2-0-16581.html
```

**Si véhicule non trouvé:**
```php
<meta http-equiv="refresh" content="0; URL=<?php echo $domain; ?>/type-mine.html">
```

### 4.3 Mode 2: Recherche Véhicule + Gamme

**Objectif:** Trouver véhicule par code CNIT ET vérifier si gamme disponible, rediriger vers page produits

**Paramètres:**
- `ASK2PAGE = 2`
- `MINE = {code_cnit}`
- `PGMINE = {gamme_id}`

**Étape 1: Vérifier gamme existe**
```sql
SELECT PG_ID, PG_ALIAS  
FROM PIECES_GAMME 
WHERE PG_ID = $pg_id
```

**Étape 2: Chercher véhicule avec produits de cette gamme**
```sql
SELECT DISTINCT 
  TYPE_ID,
  TYPE_ALIAS,
  MODELE_ID,
  MODELE_ALIAS,
  MARQUE_ID,
  MARQUE_ALIAS
FROM AUTO_TYPE_NUMBER_CODE
JOIN AUTO_TYPE ON TYPE_ID = TNC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
JOIN PIECES_RELATION_TYPE ON RTP_TYPE_ID = TYPE_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID 
  AND PIECE_PG_ID = RTP_PG_ID 
  AND PIECE_PM_ID = RTP_PM_ID
JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
WHERE TNC_CNIT LIKE '$quest' 
  AND RTP_PG_ID = '$pg_id' 
  AND TYPE_DISPLAY = 1 
  AND PIECE_DISPLAY = 1
```

**Si véhicule + gamme trouvés:**
```php
$linktoP = $domain . "/" . $Piece . "/" . 
           $PG_ALIAS . "-" . $PG_ID . "/" . 
           $MARQUE_ALIAS . "-" . $MARQUE_ID . "/" . 
           $MODELE_ALIAS . "-" . $MODELE_ID . "/" . 
           $TYPE_ALIAS . "-" . $TYPE_ID . ".html";
?>
<meta http-equiv="refresh" content="0; URL=<?php echo $linktoP; ?>">
```

**Exemple redirection:**
```
/pieces/rotule-de-suspension-2462/chrysler-45/pt-cruiser-45031/2-0-16581.html
```

**Si non trouvé:**
```php
<meta http-equiv="refresh" content="0; URL=<?php echo $domain; ?>/type-mine.html">
```

### 4.4 Format Code CNIT

**Exemple codes:**
- `WVWZZZ3CZXE012345` (17 caractères)
- `VF1234567890ABCDE`

**Table:** `AUTO_TYPE_NUMBER_CODE`

**Colonne:** `TNC_CNIT`

**Opérateur:** `LIKE` (permet recherche partielle)

### 4.5 Méthode Redirection

**Technique utilisée:** Meta refresh HTML

**Code:**
```html
<meta http-equiv="refresh" content="0; URL={url_destination}">
```

**Paramètre `content`:**
- `0` → Redirection immédiate
- Peut être `5` → Redirection après 5 secondes

**Avantage:**
- Simple à implémenter
- Pas de JavaScript requis

**Inconvénient:**
- Pas de code HTTP 301/302
- SEO moins optimal

---

## 5. RECHERCHE TYPE MINE (v7.search.mine.php)

### 5.1 Différences avec search.mine.php

**Structure identique** avec variations mineures:

**Identique:**
- Paramètres POST: `MINE`, `ASK2PAGE`, `PGMINE`
- Modes 1 et 2
- Requêtes SQL
- Redirections meta refresh

**Différences potentielles:**
- Noms variables légèrement différents
- Formatage URLs
- Gestion erreurs

**Note:** Les deux fichiers coexistent pour compatibilité versions

---

## 6. TABLES BASE DE DONNÉES

### 6.1 PIECES_REF_SEARCH (Index recherche)

**Colonnes:**
- `PRS_ID` (PK)
- `PRS_PIECE_ID` - FK PIECES
- `PRS_PRB_ID` - FK PIECES_REF_BRAND
- `PRS_REF` - Référence originale
- `PRS_SEARCH` - Référence nettoyée pour recherche
- `PRS_KIND` - Type référence:
  - `1` = Référence interne
  - `2` = Référence équipementier
  - `3` = Référence distributeur
  - `4` = Référence OEM

**Rôle:**
- Table d'index pour recherche rapide
- `PRS_SEARCH` contient référence normalisée (sans espaces, caractères spéciaux)
- Permet matching avec requêtes utilisateur nettoyées

**Exemple données:**
```
PRS_ID | PRS_PIECE_ID | PRS_SEARCH | PRS_REF  | PRS_KIND
-------|--------------|------------|----------|----------
1      | 12345        | JBJ123     | JBJ 123  | 2
2      | 12345        | JBJ124     | JBJ124   | 2
3      | 12345        | 04782769AA | 04782769AA | 4
```

### 6.2 AUTO_TYPE_NUMBER_CODE (Codes type mine)

**Colonnes:**
- `TNC_ID` (PK)
- `TNC_TYPE_ID` - FK AUTO_TYPE
- `TNC_CNIT` - Code CNIT (17 caractères)

**Rôle:**
- Stocke codes CNIT (type mine) pour chaque véhicule
- Permet recherche véhicule par numéro VIN/CNIT
- Un véhicule peut avoir plusieurs codes

**Exemple données:**
```
TNC_ID | TNC_TYPE_ID | TNC_CNIT
-------|-------------|------------------
1      | 16581       | WVWZZZ3CZXE012345
2      | 16581       | VF1234567890ABCDE
```

### 6.3 Relations Tables Recherche

**Recherche par référence:**
```
PIECES_REF_SEARCH
├── PRS_PIECE_ID → PIECES.PIECE_ID
├── PRS_PRB_ID → PIECES_REF_BRAND.PRB_ID
└── Jointures:
    ├── PIECES → PIECES_GAMME (PG_ID)
    ├── PIECES → PIECES_MARQUE (PM_ID)
    └── PIECES → PIECES_PRICE (PRI_PIECE_ID)
```

**Recherche type mine:**
```
AUTO_TYPE_NUMBER_CODE
└── TNC_TYPE_ID → AUTO_TYPE.TYPE_ID
    ├── TYPE_MARQUE_ID → AUTO_MARQUE.MARQUE_ID
    └── TYPE_MODELE_ID → AUTO_MODELE.MODELE_ID
```

---

## 7. RÈGLES MÉTIER RECHERCHE

### 7.1 Nettoyage Requête

**Fonction:** `ClearSearchQuest($quest)`

**Transformations supposées:**
- Suppression espaces: `"JBJ 123"` → `"JBJ123"`
- Majuscules: `"jbj123"` → `"JBJ123"`
- Suppression tirets: `"JBJ-123"` → `"JBJ123"`
- Suppression points: `"JBJ.123"` → `"JBJ123"`

**Objectif:** Correspondance avec `PRS_SEARCH` normalisé

### 7.2 Tri Résultats Recherche

**Ordre prioritaire:**

1. **PRS_KIND** (Type référence)
   - `4` = OEM (références origine) → PRIORITAIRE
   - `2` = Équipementier
   - `1` = Interne
   - `3` = Distributeur

2. **Prix total** (croissant)
   - `PIECE_QTY_SALE * PRI_VENTE_TTC`

**SQL:**
```sql
ORDER BY PRS_KIND, PIECE_QTY_SALE * PRI_VENTE_TTC
```

### 7.3 Disponibilité Produits Recherche

**Conditions affichage:**
- `PIECE_DISPLAY = 1`
- `PM_DISPLAY = 1`
- `PRI_DISPO = 1` (disponible en stock)
- `PG_DISPLAY = 1`

**Plus strict que page produits** (exige `PRI_DISPO = 1`)

### 7.4 Code CNIT

**Format:**
- 17 caractères alphanumériques
- Identifiant unique véhicule
- Équivalent VIN (Vehicle Identification Number)

**Usage:**
- Recherche exacte par code complet
- Opérateur `LIKE` permet recherche partielle

**Cas d'usage:**
- Client a code CNIT sur carte grise
- Recherche précise sans ambiguïté

### 7.5 Redirection Type Mine

**Logique décision:**

```
Mode 1 (ASK2PAGE=1):
  ├── Code CNIT trouvé
  │   └── Redirection: /auto/{marque}/{modele}/{type}.html
  └── Code CNIT non trouvé
      └── Redirection: /type-mine.html

Mode 2 (ASK2PAGE=2):
  ├── Code CNIT + Gamme avec produits
  │   └── Redirection: /pieces/{gamme}/{marque}/{modele}/{type}.html
  └── Code CNIT non trouvé OU Gamme sans produits
      └── Redirection: /type-mine.html
```

### 7.6 Pages SEO Recherche

**Meta robots:**
```php
$pageRobots = "noindex, nofollow";
```

**Raisons:**
- Éviter contenu dupliqué
- Résultats changent dynamiquement
- Pas de valeur SEO ajoutée
- Éviter indexation paramètres recherche

---

## 8. AFFICHAGE INTERFACE

### 8.1 Layout Responsive

**Structure HTML:**
```html
<div class="container-fluid containerPage">
  <div class="row">
    <!-- Filtres gauche (Desktop: 33%, Mobile: 100%) -->
    <div class="col-md-4 col-lg-3 containerfilters">
      <!-- Formulaires filtres -->
    </div>
    
    <!-- Résultats droite (Desktop: 67%, Mobile: 100%) -->
    <div class="col-md-8 col-lg-9">
      <!-- Header comptage -->
      <div class="headerlist">
        <b>42</b> produits disponibles
      </div>
      
      <!-- Listing produits -->
      <div class="flowers">
        <!-- Produits -->
      </div>
    </div>
  </div>
</div>
```

### 8.2 Barre Filtres Mobile

**HTML:**
```html
<div class="container-fluid containerfiltersmobile">
  <button class="showfilters" onclick="openMyFilters()">
    Afficher les filtres
  </button>
</div>
```

**Comportement:**
- Visible uniquement sur mobile
- Clic → Ouvre panel filtres en overlay
- Sticky au scroll

**Boutons application:**
```html
<div class="containerfiltersmobileapply">
  <button class="applyfilters" onclick="closeMyFilters()">
    appliquer
  </button>
  <button class="abortfilters" onclick="closeMyFilters()">
    annuler
  </button>
</div>
```

### 8.3 Card Produit

**Structure:**
```html
<div class="flower" data-id="ref12345" data-category="...">
  <div class="itemsBloc">
    
    <!-- Logo équipementier (75x60) -->
    <img class="pm lazy" />
    
    <!-- Qualité + Étoiles -->
    <div class="pm">
      AFTERMARKET<br>
      <b>****<u>**</u></b>
    </div>
    
    <!-- Image produit (360x360) -->
    <img class="tech lazy" />
    
    <!-- Nom + Ref -->
    <b>Nom produit<br>Marque Ref</b>
    
    <!-- Critères (v8 uniquement) -->
    <p>
      Critère : <span>Valeur</span><br>
    </p>
    
    <!-- Prix -->
    <span class="price">
      61<strong>.72 €</strong><br>
      <u>Prix TTC</u>
    </span>
    
    <!-- Actions -->
    <button class="btn view">👁</button>
    <button class="btn cart">🛒</button>
  </div>
</div>
```

### 8.4 CSS Classes

**Containers:**
- `.containerPage` → Page principale
- `.containerfilters` → Panel filtres
- `.containerfiltersmobile` → Barre filtres mobile
- `.flowers` → Conteneur produits

**Produits:**
- `.flower` → Card produit
- `.itemsBloc` → Contenu card
- `.itemsTitle` → Titre gamme (v7)

**Images:**
- `.lazy` → Image lazy loading
- `.pm` → Logo équipementier
- `.tech` → Photo produit technique

**Prix:**
- `.price` → Bloc prix
- `.price strong` → Décimales

**Boutons:**
- `.btn.view` → Voir fiche
- `.btn.cart` → Ajouter panier

---

## 9. FICHIERS INCLUS

### 9.1 Fichiers Configuration

**config/sql.conf.php**
- Connexion base de données
- Variable `$conn`

**config/meta.conf.php**
- Configuration site globale
- Variables meta-tags
- URLs canoniques

**config/ariane.conf.php**
- Génération fil d'Ariane
- Breadcrumbs

**config/v7.analytics.track.php**
- Tracking Google Analytics
- Code suivi conversions

### 9.2 Fichiers Composants

**v7.global.header.section.php**
- Header site
- Navigation principale
- Barre recherche

**v7.global.footer.section.php**
- Footer site
- Liens légaux
- Newsletter

**global.mycart.call.inpage.php**
- Modal panier
- Ajout produit panier
- AJAX

**v7.products.fiche.call.php**
- Modal fiche produit
- Iframe fiche détail

### 9.3 Modèle v8

**v8model/items.php**
- Fonction `get_search_items_list_array($questCleaned)`
- Retourne array complet avec tous les produits
- Inclut critères techniques
- Une seule requête SQL optimisée

---

## 10. ASSETS ET DÉPENDANCES

### 10.1 CSS

**Bootstrap:**
```html
<link href="/system/bootstrap/css/bootstrap.min.css" rel="stylesheet">
```

**Icons:**
```html
<link href="/system/pe-icon-7-stroke/css/pe-icon-7-stroke.css" rel="stylesheet">
```

**Custom:**
```html
<link href="/assets/css/v7.style.search.css" rel="stylesheet">
```

### 10.2 JavaScript

**jQuery:**
```html
<script src="https://ajax.googleapis.com/ajax/libs/jquery/3.3.1/jquery.min.js"></script>
```

**Popper:**
```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/popper.js/1.14.7/umd/popper.min.js"></script>
```

**Bootstrap JS:**
```html
<script src="/assets/bootstrap-4.3.1/js/bootstrap.min.js"></script>
```

### 10.3 Fonts

**Google Fonts:**
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@300;400;500;600;700&display=swap" rel="stylesheet">
```

---

## RÉSUMÉ EXTRACTION

### Fichiers Analysés

1. **v7.search.php** (24 KB, 619 lignes)
   - Recherche par référence version 7
   - Requêtes SQL directes
   - Sans critères techniques listing

2. **v8.search.php** (22 KB, 547 lignes)
   - Recherche par référence version 8
   - Modèle centralisé
   - Avec critères techniques (3 max)

3. **search.mine.php** (3 KB, 87 lignes)
   - Recherche type mine
   - 2 modes (véhicule seul / véhicule + gamme)
   - Redirections meta refresh

4. **v7.search.mine.php** (3 KB)
   - Variante v7 recherche type mine
   - Structure identique search.mine.php

### Fonctionnalités Documentées

**Recherche par Référence:**
- ✅ Nettoyage requête (`ClearSearchQuest`)
- ✅ Comptage résultats
- ✅ Meta-tags SEO (noindex/nofollow)
- ✅ Filtrage 4 niveaux (gamme, qualité, étoiles, équipementiers)
- ✅ Listing groupé par gamme (v7)
- ✅ Listing direct (v8)
- ✅ Calcul prix avec consigne
- ✅ Images lazy loading
- ✅ Attributs filtrage JavaScript
- ✅ Filtrage client-side jQuery
- ✅ Sticky filtres mobile
- ✅ Modal fiche produit

**Recherche Type Mine:**
- ✅ Mode 1: Recherche véhicule seul
- ✅ Mode 2: Recherche véhicule + gamme
- ✅ Validation code CNIT
- ✅ Redirections automatiques
- ✅ Gestion cas non trouvé

**Base de Données:**
- ✅ Table PIECES_REF_SEARCH documentée
- ✅ Table AUTO_TYPE_NUMBER_CODE documentée
- ✅ Requêtes SQL complètes
- ✅ Index et clés étrangères

**Règles Métier:**
- ✅ Nettoyage requête recherche
- ✅ Tri résultats (OEM prioritaire)
- ✅ Disponibilité stricte (`PRI_DISPO = 1`)
- ✅ Format code CNIT
- ✅ Logique redirection type mine
- ✅ SEO pages recherche

**Interface:**
- ✅ Layout responsive
- ✅ Barre filtres mobile sticky
- ✅ Card produit structure
- ✅ CSS classes
- ✅ Fichiers inclus
- ✅ Assets et dépendances

### Comparaison v7 vs v8

| Critère | v7 | v8 |
|---------|----|----|
| Architecture | SQL direct | Modèle |
| Performance | Multiple queries | Single query |
| Critères | Non affichés | 3 max affichés |
| Maintenabilité | Moyenne | Meilleure |
| Taille | 619 lignes | 547 lignes |

---

**FIN DE L'EXTRACTION**

*Document généré le 22 novembre 2025*  
*Extraction logique recherche Automecanik*  
*Documentation technique complète du système recherche existant*
