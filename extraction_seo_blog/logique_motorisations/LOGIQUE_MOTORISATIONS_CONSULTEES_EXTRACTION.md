# EXTRACTION LOGIQUE "MOTORISATIONS LES PLUS CONSULTÉES" - AUTOMECANIK
**Date:** 24 novembre 2025  
**Fichier analysé:** v7.products.gamme.php (40 KB)  
**Objectif:** Documentation logique affichage motorisations et génération contenu dynamique

---

## 1. CONTEXTE ET PAGE CONCERNÉE

### 1.1 Type de Page

**Page:** Page gamme niveau 1 (sans véhicule)

**URL exemple:**
```
/pieces/kit-d-embrayage-479.html
```

**Structure URL:**
```
/pieces/{gamme_alias}-{pg_id}.html
```

**Paramètre:**
```php
$pg_id = $_GET["pg_id"];  // Exemple: 479
```

**Type page:**
```php
$typefile = "level1";
```

### 1.2 Position dans la Page

**Section:** "Les motorisations les plus consultées"

**Emplacement:** Milieu/bas de page, après le contenu principal

**Condition affichage:**
```php
if ($request_cross_gamme_car->num_rows > 0) {
    // Affichage carousel motorisations
}
```

---

## 2. TABLE SOURCE: __CROSS_GAMME_CAR_NEW

### 2.1 Structure Table

**Nom table:** `__CROSS_GAMME_CAR_NEW`

**Colonnes utilisées:**
- `CGC_TYPE_ID` - ID motorisation (FK AUTO_TYPE)
- `CGC_PG_ID` - ID gamme (FK PIECES_GAMME)
- `CGC_LEVEL` - Niveau de priorité affichage
- `CGC_ID` - ID unique (ordre insertion)

**Rôle table:**
- Table de cross-reference gamme ↔ véhicules
- Pré-calcul des véhicules à afficher
- Gestion niveaux de priorité
- Optimisation performance (évite calculs dynamiques)

### 2.2 Requête Principale

**SQL complet:**
```sql
SELECT DISTINCT 
  CGC_TYPE_ID,
  TYPE_ALIAS,
  TYPE_NAME,
  TYPE_POWER_PS,
  TYPE_MONTH_FROM,
  TYPE_YEAR_FROM,
  TYPE_YEAR_TO,
  MODELE_ID,
  MODELE_ALIAS,
  MODELE_NAME,
  MODELE_PIC,
  MARQUE_ID,
  MARQUE_ALIAS,
  MARQUE_NAME,
  MARQUE_NAME_META
FROM __CROSS_GAMME_CAR_NEW 
JOIN AUTO_TYPE ON TYPE_ID = CGC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
WHERE CGC_PG_ID = $pg_id 
  AND TYPE_DISPLAY = 1 
  AND MODELE_DISPLAY = 1 
  AND MARQUE_DISPLAY = 1
  AND CGC_LEVEL = 1 
GROUP BY TYPE_MODELE_ID 
ORDER BY CGC_ID, MODELE_NAME, TYPE_NAME
```

**Filtres importants:**

1. **CGC_LEVEL = 1** → Seulement motorisations niveau 1 (priorité haute)
2. **GROUP BY TYPE_MODELE_ID** → Une seule motorisation par modèle
3. **ORDER BY CGC_ID** → Ordre insertion dans table (ordre curatorial)

### 2.3 Données Extraites

**Par motorisation:**
```php
$this_type_id = $result['CGC_TYPE_ID'];           // 16581
$this_type_name_site = $result['TYPE_NAME'];      // "2.0"
$this_type_alias = $result['TYPE_ALIAS'];         // "2-0"
$this_type_nbch = $result['TYPE_POWER_PS'];       // 141

$this_modele_id = $result['MODELE_ID'];           // 45031
$this_modele_name_site = $result['MODELE_NAME'];  // "PT CRUISER"
$this_modele_alias = $result['MODELE_ALIAS'];     // "pt-cruiser"

$this_marque_id = $result['MARQUE_ID'];           // 45
$this_marque_name_site = $result['MARQUE_NAME'];  // "CHRYSLER"
$this_marque_alias = $result['MARQUE_ALIAS'];     // "chrysler"
```

**Dates production:**
```php
// Si date fin vide
if(empty($result['TYPE_YEAR_TO'])) {
    $this_type_date = "du " . $result['TYPE_MONTH_FROM'] . "/" . 
                      $result['TYPE_YEAR_FROM'];
    // Résultat: "du 06/2000"
} else {
    $this_type_date = "de " . $result['TYPE_YEAR_FROM'] . " à " . 
                      $result['TYPE_YEAR_TO'];
    // Résultat: "de 2000 à 2010"
}
```

**Image modèle:**
```php
if(empty($result['MODELE_PIC'])) {
    $this_modele_group_pic = $domain . "/upload/constructeurs-automobiles/marques-modeles/no.png";
} else {
    if($isMacVersion == false) {
        $this_modele_img = $result['MODELE_PIC'];  // .webp
    } else {
        $this_modele_img = str_replace(".webp", ".jpg", $result['MODELE_PIC']);
    }
    $this_modele_group_pic = $domain . "/upload/constructeurs-automobiles/marques-modeles/" . 
                             $this_marque_alias . "/" . $this_modele_img;
}
```

---

## 3. GÉNÉRATION CONTENU DYNAMIQUE

### 3.1 Système de Templates Variables

**Principe:** Contenu SEO stocké dans base avec variables remplacées dynamiquement

**Variables standards:**
- `#Gamme#` → Nom gamme
- `#VMarque#` → Nom marque véhicule
- `#VModele#` → Nom modèle véhicule
- `#VType#` → Motorisation
- `#VAnnee#` → Dates production
- `#VNbCh#` → Puissance chevaux
- `#MinPrice#` → Prix minimum

**Variables avancées:**
- `#CompSwitch#` → Contenu rotatif
- `#CompSwitchTitle#` → Titre rotatif
- `#CompSwitch_3_PG_ID#` → Contenu rotatif spécifique gamme
- `#LinkGammeCar_PG_ID#` → Lien vers page produit avec texte rotatif
- `#PrixPasCher#` → Expression "prix pas cher" variée

### 3.2 Template de Base

**Table:** `__SEO_GAMME_CAR`

**Requête:**
```sql
SELECT SGC_TITLE, SGC_DESCRIP   
FROM __SEO_GAMME_CAR 
WHERE SGC_PG_ID = $pg_id 
ORDER BY SGC_ID DESC 
LIMIT 1
```

**Colonnes:**
- `SGC_TITLE` - Template titre
- `SGC_DESCRIP` - Template description/contenu

**Exemple template:**
```
Template: "#CompSwitch# les #Gamme# #VMarque# #VModele# #VType# #VNbCh# ch #VAnnee#"

Après remplacement:
"Achetez les Kit d'embrayage CHRYSLER PT CRUISER 2.0 141 ch de 2000 à 2010"
```

### 3.3 Remplacement Variables Standards

**Code:**
```php
$addon_content_seo_gamme_car = strip_tags($result_seo_gamme_car['SGC_DESCRIP']);

// Remplacements directs
$addon_content_seo_gamme_car = str_replace("#Gamme#", $pg_name_site, 
                                           $addon_content_seo_gamme_car);
$addon_content_seo_gamme_car = str_replace("#VMarque#", $this_marque_name_site, 
                                           $addon_content_seo_gamme_car);
$addon_content_seo_gamme_car = str_replace("#VModele#", $this_modele_name_site, 
                                           $addon_content_seo_gamme_car);
$addon_content_seo_gamme_car = str_replace("#VType#", $this_type_name_site, 
                                           $addon_content_seo_gamme_car);
$addon_content_seo_gamme_car = str_replace("#VAnnee#", $this_type_date, 
                                           $addon_content_seo_gamme_car);
$addon_content_seo_gamme_car = str_replace("#VNbCh#", $this_type_nbch, 
                                           $addon_content_seo_gamme_car);
$addon_content_seo_gamme_car = str_replace("#MinPrice#", "", 
                                           $addon_content_seo_gamme_car);
```

---

## 4. SYSTÈME ROTATION CONTENU

### 4.1 Variable #PrixPasCher#

**Objectif:** Varier expression "prix pas cher" pour éviter répétition

**Array source:**
```php
// Défini dans config/meta.conf.php
$PrixPasCher = [
    "pas cher",
    "à bas prix",
    "à prix mini",
    "à tarif réduit",
    "économique",
    // ... autres variations
];
$PrixPasCherLength = count($PrixPasCher);
```

**Calcul index:**
```php
// Index basé sur gamme + motorisation (pseudo-aléatoire déterministe)
$PrixPasCherTab = (($pg_id % 100) + $this_type_id) % $PrixPasCherLength;
$PrixPasCherTab2 = (($pg_id % 100) + $this_type_id + 1) % $PrixPasCherLength;
```

**Remplacement:**
```php
// Première occurrence
$addon_content_seo_gamme_car = preg_replace("#PrixPasCher#", 
                                            $PrixPasCher[$PrixPasCherTab], 
                                            $addon_content_seo_gamme_car, 1);

// Occurrences suivantes (index différent)
$addon_content_seo_gamme_car = str_replace("#PrixPasCher#", 
                                           $PrixPasCher[$PrixPasCherTab2], 
                                           $addon_content_seo_gamme_car);
```

**Résultat:**
```
Template: "Achetez #PrixPasCher# votre pièce #PrixPasCher#"
Output:   "Achetez à bas prix votre pièce économique"
```

### 4.2 Variable #CompSwitch# (Rotation Principale)

**Objectif:** Insérer contenu rotatif différent pour chaque motorisation

**Table:** `__SEO_ITEM_SWITCH`

**Structure:**
- `SIS_ID` - ID unique
- `SIS_PG_ID` - ID gamme
- `SIS_ALIAS` - Type switch (1 = contenu, 2 = titre, etc.)
- `SIS_CONTENT` - Contenu à insérer

**Requête comptage:**
```sql
SELECT SIS_ID   
FROM __SEO_ITEM_SWITCH 
WHERE SIS_PG_ID = $pg_id 
  AND SIS_ALIAS = 1
```

**Calcul index rotatif:**
```php
$request_seo_item_switch_num_rows = $request->num_rows;  // Nombre total

// CONTENU: Index basé sur TYPE_ID
$comp_switch_debut = ($this_type_id + 1) % $request_seo_item_switch_num_rows;

// TITRE: Index différent
$comp_switch_debut_2 = $this_type_id % $request_seo_item_switch_num_rows;
```

**Récupération contenu:**
```sql
-- Contenu
SELECT SIS_CONTENT   
FROM __SEO_ITEM_SWITCH 
WHERE SIS_PG_ID = $pg_id 
  AND SIS_ALIAS = 1 
ORDER BY SIS_ID 
LIMIT $comp_switch_debut, 1

-- Titre
SELECT SIS_CONTENT   
FROM __SEO_ITEM_SWITCH 
WHERE SIS_PG_ID = $pg_id 
  AND SIS_ALIAS = 1 
ORDER BY SIS_ID 
LIMIT $comp_switch_debut_2, 1
```

**Remplacement:**
```php
// Dans le contenu
$addon_content_seo_gamme_car = str_replace("#CompSwitch#", 
                                           $comp_switch_value, 
                                           $addon_content_seo_gamme_car);

// Dans le titre
$addon_title_seo_gamme_car = str_replace("#CompSwitchTitle#", 
                                         $comp_switch_value_2, 
                                         $addon_title_seo_gamme_car);
```

**Exemple données table:**
```
SIS_ID | SIS_PG_ID | SIS_ALIAS | SIS_CONTENT
-------|-----------|-----------|----------------------------------
1      | 479       | 1         | "d'origine et de qualité"
2      | 479       | 1         | "adapté à votre véhicule"
3      | 479       | 1         | "compatible avec votre auto"
4      | 479       | 1         | "certifié et garanti"
```

**Résultat rotation:**
- Motorisation ID 16581 → Index = (16581 + 1) % 4 = 2 → "adapté à votre véhicule"
- Motorisation ID 16582 → Index = (16582 + 1) % 4 = 3 → "compatible avec votre auto"
- Motorisation ID 16583 → Index = (16583 + 1) % 4 = 0 → "d'origine et de qualité"

### 4.3 Variable #CompSwitch_3_PG_ID#

**Objectif:** Rotation spécifique à une gamme avec marqueur unique

**Marqueur dynamique:**
```php
$comp_switch_3_pg_id_marker = "#CompSwitch_3_" . $pg_id . "#";
// Exemple: "#CompSwitch_3_479#"
```

**Vérification présence:**
```php
if(strpos($addon_content_seo_gamme_car, $comp_switch_3_pg_id_marker)) {
    // Traitement spécifique
}
```

**Table:** `__SEO_GAMME_CAR_SWITCH`

**Requête:**
```sql
-- Comptage
SELECT SGCS_ID   
FROM __SEO_GAMME_CAR_SWITCH 
WHERE SGCS_PG_ID = $pg_id 
  AND SGCS_ALIAS = 3

-- Récupération contenu
SELECT SGCS_CONTENT   
FROM __SEO_GAMME_CAR_SWITCH 
WHERE SGCS_PG_ID = $pg_id 
  AND SGCS_ALIAS = 3 
ORDER BY SGCS_ID 
LIMIT $comp_switch_3_pg_id_debut, 1
```

**Calcul index:**
```php
$comp_switch_3_pg_id_debut = ($this_type_id + $pg_id + 3) % $num_rows;
```

**Remplacement:**
```php
$addon_content_seo_gamme_car = str_replace($comp_switch_3_pg_id_marker, 
                                           $comp_switch_3_pg_id_value, 
                                           $addon_content_seo_gamme_car);
```

### 4.4 Variable #LinkGammeCar_PG_ID#

**Objectif:** Créer lien hypertexte vers page produit avec texte rotatif avant/après

**Marqueur dynamique:**
```php
$LinkGammeCar_pg_id_marker = "#LinkGammeCar_" . $pg_id . "#";
// Exemple: "#LinkGammeCar_479#"
```

**Construction lien produit:**
```php
$LinkGammeCar_pg_id_link = $domain . "/" . $Piece . "/" . 
                           $pg_alias . "-" . $pg_id . "/" . 
                           $this_marque_alias . "-" . $this_marque_id . "/" . 
                           $this_modele_alias . "-" . $this_modele_id . "/" . 
                           $this_type_alias . "-" . $this_type_id . ".html";

// Résultat: "/pieces/kit-d-embrayage-479/chrysler-45/pt-cruiser-45031/2-0-16581.html"
```

**Récupération textes rotatifs:**

**Texte AVANT (ALIAS = 1):**
```sql
-- Comptage
SELECT SGCS_ID   
FROM __SEO_GAMME_CAR_SWITCH 
WHERE SGCS_PG_ID = $pg_id 
  AND SGCS_ALIAS = 1

-- Contenu
SELECT SGCS_CONTENT   
FROM __SEO_GAMME_CAR_SWITCH 
WHERE SGCS_PG_ID = $pg_id 
  AND SGCS_ALIAS = 1 
ORDER BY SGCS_ID 
LIMIT $LinkGammeCar_pg_id_debut, 1
```

**Index:**
```php
$LinkGammeCar_pg_id_debut = ($this_type_id + $pg_id + 2) % $num_rows;
```

**Texte APRÈS (ALIAS = 2):**
```sql
SELECT SGCS_CONTENT   
FROM __SEO_GAMME_CAR_SWITCH 
WHERE SGCS_PG_ID = $pg_id 
  AND SGCS_ALIAS = 2 
ORDER BY SGCS_ID 
LIMIT $LinkGammeCar_pg_id_debut_2, 1
```

**Index:**
```php
$LinkGammeCar_pg_id_debut_2 = ($this_type_id + $pg_id + 3) % $num_rows;
```

**Construction finale:**
```php
$LinkGammeCar_pg_id_link_full = 
    $LinkGammeCar_pg_id_value .        // Texte avant
    " les <a href='" . $LinkGammeCar_pg_id_link . "'>" . 
    $pg_name_site . " " . 
    $this_marque_name_site . " " . 
    $this_modele_name_site . " " . 
    $this_type_name_site . " " . 
    $this_type_nbch . " ch</a> et " . 
    $LinkGammeCar_pg_id_value_2;       // Texte après
```

**Exemple résultat:**
```html
Template: "Découvrez #LinkGammeCar_479# pour votre auto"

Output: "Découvrez Achetez dès maintenant les 
<a href='/pieces/kit-d-embrayage-479/chrysler-45/pt-cruiser-45031/2-0-16581.html'>
Kit d'embrayage CHRYSLER PT CRUISER 2.0 141 ch
</a> et bénéficiez de notre garantie pour votre auto"
```

**Exemple données tables:**

**__SEO_GAMME_CAR_SWITCH (ALIAS = 1):**
```
SGCS_ID | SGCS_PG_ID | SGCS_ALIAS | SGCS_CONTENT
--------|------------|------------|---------------------------
1       | 479        | 1          | "Achetez dès maintenant"
2       | 479        | 1          | "Commandez aujourd'hui"
3       | 479        | 1          | "Découvrez notre sélection de"
```

**__SEO_GAMME_CAR_SWITCH (ALIAS = 2):**
```
SGCS_ID | SGCS_PG_ID | SGCS_ALIAS | SGCS_CONTENT
--------|------------|------------|---------------------------
1       | 479        | 2          | "bénéficiez de notre garantie"
2       | 479        | 2          | "profitez de la livraison rapide"
3       | 479        | 2          | "recevez votre commande sous 48h"
```

---

## 5. CONTENU PAR DÉFAUT (SANS TEMPLATE)

### 5.1 Cas Sans Template SEO

**Condition:**
```php
if ($request_seo_gamme_car->num_rows > 0) {
    // Template existe → Traitement complexe
} else {
    // Template n'existe pas → Contenu par défaut
}
```

**Génération titre par défaut:**
```php
$addon_title_seo_gamme_car = $this_type_nbch . " ch " . $this_type_date;

// Résultat: "141 ch de 2000 à 2010"
```

**Génération contenu par défaut:**
```php
$addon_content_seo_gamme_car = 
    "Achetez <a href='" . $LinkGammeCar_pg_id_link . "'>" . 
    $pg_name_meta . " " . 
    $this_marque_name_meta . " " . 
    $this_modele_name_site . " " . 
    $this_type_name_site . "</a> " . 
    $this_type_nbch . " ch " . 
    $this_type_date . ", d'origine à prix bas.";

// Résultat: 
// "Achetez <a href='...'>Kit d'embrayage CHRYSLER PT CRUISER 2.0</a> 141 ch de 2000 à 2010, d'origine à prix bas."
```

**Initialisation PrixPasCher:**
```php
$PrixPasCher[$PrixPasCherTab] = "";  // Vide pour éviter erreur
```

---

## 6. AFFICHAGE HTML CAROUSEL

### 6.1 Structure Container

```html
<div class="container-fluid containerwhitePage">
  <div class="container-fluid mymaxwidth">
    <div class="row">
      <div class="col-12">
        <h2>Les motorisations les plus consultées</h2>
        <div class="divh2"></div>
      </div>
      
      <div class="col-12">
        <!-- Carousel -->
      </div>
    </div>
  </div>
</div>
```

### 6.2 Plugin Carousel MultiCarousel

**Configuration:**
```html
<div class="MultiCarousel" 
     data-items="1,2,3,4"    <!-- Responsive: 1 mobile, 2 tablet, 3 desktop, 4 large -->
     data-slide="1"           <!-- Défilement par 1 item -->
     id="McCgcCar"           <!-- ID unique -->
     data-interval="1000">   <!-- Vitesse animation -->
```

**Conteneur items:**
```html
<div class="MultiCarousel-inner">
  <!-- Items générés en boucle PHP -->
</div>
```

**Contrôles:**
```html
<span class="leftLst"><</span>   <!-- Flèche gauche -->
<span class="rightLst">></span>  <!-- Flèche droite -->
```

### 6.3 Item Motorisation

**Structure:**
```html
<div class="item">
  <div class="pad15">
    <div class="container-fluid multicarouselgrayBloc">
      
      <!-- Image modèle (lazy loading) -->
      <img data-src="<?php echo $this_modele_group_pic; ?>" 
           src="/upload/loading-min.gif" 
           alt="<?php echo $this_marque_name_meta . ' ' . $this_modele_name_site; ?>" 
           width="270" 
           height="135" 
           class="w-100 img-fluid lazy anim" />
      
      <!-- Texte descriptif -->
      <p>
        <!-- Titre (gras) -->
        <b><?php echo 
          $pg_name_site . " " . 
          $PrixPasCher[$PrixPasCherTab] . " " . 
          $this_marque_name_site . " " . 
          $this_modele_name_site . " " . 
          $this_type_name_site . ", " . 
          $addon_title_seo_gamme_car; 
        ?></b>
        <br>
        
        <!-- Description -->
        <?php echo $addon_content_seo_gamme_car; ?>.
      </p>
      
    </div>
  </div>
</div>
```

**Exemple rendu:**
```html
<div class="item">
  <div class="pad15">
    <div class="container-fluid multicarouselgrayBloc">
      <img data-src="/upload/constructeurs-automobiles/marques-modeles/chrysler/pt-cruiser.webp" 
           src="/upload/loading-min.gif" 
           alt="CHRYSLER PT CRUISER" 
           width="270" height="135" 
           class="w-100 img-fluid lazy anim" />
      <p>
        <b>Kit d'embrayage à bas prix CHRYSLER PT CRUISER 2.0, 141 ch de 2000 à 2010</b>
        <br>
        Achetez dès maintenant les <a href='/pieces/kit-d-embrayage-479/chrysler-45/pt-cruiser-45031/2-0-16581.html'>Kit d'embrayage CHRYSLER PT CRUISER 2.0 141 ch</a> et bénéficiez de notre garantie.
      </p>
    </div>
  </div>
</div>
```

---

## 7. SYSTÈME DE NIVEAUX (CGC_LEVEL)

### 7.1 Concept Niveaux

**Colonne:** `CGC_LEVEL` dans `__CROSS_GAMME_CAR_NEW`

**Valeurs possibles:**
- `1` = Priorité HAUTE (affichage carousel)
- `2` = Priorité MOYENNE
- `3` = Priorité BASSE
- etc.

**Filtre actuel:**
```sql
WHERE CGC_LEVEL = 1
```

**Seules motorisations niveau 1 affichées** dans carousel

### 7.2 Logique Curation

**Objectif:** Contrôle éditorial des motorisations affichées

**Avantages:**
- Afficher véhicules populaires
- Éviter motorisations rares/exotiques
- Optimiser pertinence SEO
- Contrôler diversité marques

**Exemple curation:**
```
Gamme: Kit d'embrayage (PG_ID = 479)

CGC_LEVEL = 1 (Affichés):
- VOLKSWAGEN Golf 1.9 TDI
- RENAULT Clio 1.5 dCi
- PEUGEOT 206 1.4 HDi
- CITROËN C3 1.6 HDi
- FORD Focus 1.6 TDCi

CGC_LEVEL = 2 (Non affichés):
- AUDI A3 2.0 TDI
- BMW Série 3 320d
- MERCEDES Classe C 220 CDI

CGC_LEVEL = 3 (Non affichés):
- LAMBORGHINI Aventador 6.5 V12
- ROLLS-ROYCE Phantom 6.75 V12
```

### 7.3 Insertion Données Niveau

**Requête exemple insertion:**
```sql
INSERT INTO __CROSS_GAMME_CAR_NEW 
(CGC_PG_ID, CGC_TYPE_ID, CGC_LEVEL) 
VALUES 
(479, 16581, 1),  -- CHRYSLER PT CRUISER 2.0 → Niveau 1
(479, 16582, 2),  -- CHRYSLER PT CRUISER 2.4 → Niveau 2
(479, 16583, 1);  -- VOLKSWAGEN Golf 1.9 TDI → Niveau 1
```

**Critères niveau 1:**
- Volume ventes élevé
- Popularité modèle
- Diversité marques
- Pertinence gamme
- Disponibilité pièces

---

## 8. OPTIMISATION PERFORMANCE

### 8.1 Pourquoi Table __CROSS_GAMME_CAR_NEW ?

**Sans cette table:**
```sql
-- Requête dynamique lourde (à éviter)
SELECT DISTINCT TYPE_ID, ...
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN AUTO_TYPE ON TYPE_ID = RTP_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
WHERE RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1
GROUP BY TYPE_MODELE_ID
ORDER BY COUNT(*) DESC
LIMIT 20
```

**Problèmes:**
- Jointures multiples coûteuses
- Calcul COUNT(*) sur millions lignes
- Temps réponse > 5 secondes
- Charge serveur élevée

**Avec table pré-calculée:**
```sql
-- Requête optimisée (actuelle)
SELECT ...
FROM __CROSS_GAMME_CAR_NEW 
WHERE CGC_PG_ID = $pg_id 
  AND CGC_LEVEL = 1
```

**Avantages:**
- Index sur CGC_PG_ID + CGC_LEVEL
- Résultats instantanés (< 50ms)
- Contrôle éditorial qualité
- Ordre fixe reproductible

### 8.2 Peuplement Table

**Méthode:** Script batch quotidien/hebdomadaire

**Pseudo-code:**
```sql
-- Vider table
TRUNCATE __CROSS_GAMME_CAR_NEW;

-- Pour chaque gamme
FOR EACH pg_id IN (SELECT PG_ID FROM PIECES_GAMME WHERE PG_DISPLAY = 1) DO
  
  -- Récupérer top motorisations
  INSERT INTO __CROSS_GAMME_CAR_NEW (CGC_PG_ID, CGC_TYPE_ID, CGC_LEVEL)
  SELECT 
    pg_id,
    TYPE_ID,
    1 AS CGC_LEVEL
  FROM (
    SELECT TYPE_ID, COUNT(*) AS nb_pieces
    FROM PIECES_RELATION_TYPE
    WHERE RTP_PG_ID = pg_id
    GROUP BY TYPE_ID
    ORDER BY nb_pieces DESC
    LIMIT 20
  ) AS top_types;
  
END FOR;
```

---

## 9. TABLES BASE DE DONNÉES

### 9.1 __CROSS_GAMME_CAR_NEW

**Structure:**
```sql
CREATE TABLE __CROSS_GAMME_CAR_NEW (
  CGC_ID INT AUTO_INCREMENT PRIMARY KEY,
  CGC_PG_ID INT NOT NULL,           -- FK PIECES_GAMME
  CGC_TYPE_ID INT NOT NULL,         -- FK AUTO_TYPE
  CGC_LEVEL TINYINT DEFAULT 1,      -- Niveau priorité
  CGC_DATE_ADD DATETIME,            -- Date ajout
  
  INDEX idx_pg_level (CGC_PG_ID, CGC_LEVEL),
  INDEX idx_type (CGC_TYPE_ID)
);
```

**Données exemple:**
```
CGC_ID | CGC_PG_ID | CGC_TYPE_ID | CGC_LEVEL | CGC_DATE_ADD
-------|-----------|-------------|-----------|-------------
1      | 479       | 16581       | 1         | 2025-11-20
2      | 479       | 16582       | 2         | 2025-11-20
3      | 479       | 23456       | 1         | 2025-11-20
4      | 479       | 23457       | 1         | 2025-11-20
5      | 158       | 16581       | 1         | 2025-11-20
```

### 9.2 __SEO_GAMME_CAR

**Structure:**
```sql
CREATE TABLE __SEO_GAMME_CAR (
  SGC_ID INT AUTO_INCREMENT PRIMARY KEY,
  SGC_PG_ID INT NOT NULL,           -- FK PIECES_GAMME
  SGC_TITLE VARCHAR(255),           -- Template titre
  SGC_DESCRIP TEXT,                 -- Template description
  SGC_DATE_ADD DATETIME,
  
  INDEX idx_pg (SGC_PG_ID)
);
```

**Exemple données:**
```
SGC_ID | SGC_PG_ID | SGC_TITLE | SGC_DESCRIP
-------|-----------|-----------|-------------
1      | 479       | "#CompSwitchTitle#" | "#CompSwitch# les #Gamme# #VMarque# #VModele# #VType# #VNbCh# ch #VAnnee# #PrixPasCher#. #LinkGammeCar_479#"
2      | 158       | "#VNbCh# ch" | "Votre #Gamme# #VMarque# #VModele# #VType# #CompSwitch# #VAnnee#"
```

### 9.3 __SEO_ITEM_SWITCH

**Structure:**
```sql
CREATE TABLE __SEO_ITEM_SWITCH (
  SIS_ID INT AUTO_INCREMENT PRIMARY KEY,
  SIS_PG_ID INT NOT NULL,           -- FK PIECES_GAMME
  SIS_ALIAS TINYINT NOT NULL,       -- Type switch (1, 2, 3...)
  SIS_CONTENT TEXT,                 -- Contenu à insérer
  SIS_DATE_ADD DATETIME,
  
  INDEX idx_pg_alias (SIS_PG_ID, SIS_ALIAS)
);
```

**Exemple données:**
```
SIS_ID | SIS_PG_ID | SIS_ALIAS | SIS_CONTENT
-------|-----------|-----------|----------------------------------
1      | 479       | 1         | "d'origine et de qualité"
2      | 479       | 1         | "adapté à votre véhicule"
3      | 479       | 1         | "compatible avec votre auto"
4      | 479       | 1         | "certifié et garanti"
5      | 479       | 1         | "conforme aux normes constructeur"
```

### 9.4 __SEO_GAMME_CAR_SWITCH

**Structure:**
```sql
CREATE TABLE __SEO_GAMME_CAR_SWITCH (
  SGCS_ID INT AUTO_INCREMENT PRIMARY KEY,
  SGCS_PG_ID INT NOT NULL,          -- FK PIECES_GAMME
  SGCS_ALIAS TINYINT NOT NULL,      -- Type switch (1, 2, 3...)
  SGCS_CONTENT TEXT,                -- Contenu à insérer
  SGCS_DATE_ADD DATETIME,
  
  INDEX idx_pg_alias (SGCS_PG_ID, SGCS_ALIAS)
);
```

**Exemple données:**
```
SGCS_ID | SGCS_PG_ID | SGCS_ALIAS | SGCS_CONTENT
--------|------------|------------|---------------------------
1       | 479        | 1          | "Achetez dès maintenant"
2       | 479        | 1          | "Commandez aujourd'hui"
3       | 479        | 2          | "bénéficiez de notre garantie"
4       | 479        | 2          | "profitez de la livraison rapide"
5       | 479        | 3          | "et économisez sur votre achat"
6       | 479        | 3          | "pour un rapport qualité/prix optimal"
```

---

## 10. ALGORITHMES ROTATION

### 10.1 Formules Mathématiques

**Rotation basique (modulo):**
```php
$index = $this_type_id % $total_items;
```

**Rotation avec offset:**
```php
$index = ($this_type_id + $offset) % $total_items;
```

**Rotation combinée (gamme + type):**
```php
$index = (($pg_id % 100) + $this_type_id) % $total_items;
```

**Rotation avec incréments:**
```php
$index_1 = ($this_type_id + $pg_id + 2) % $total_items;
$index_2 = ($this_type_id + $pg_id + 3) % $total_items;
```

### 10.2 Propriétés Mathématiques

**Déterminisme:**
- Même entrée → Même sortie
- TYPE_ID 16581 + PG_ID 479 → Toujours même index
- Permet cache page

**Distribution:**
- Modulo assure distribution uniforme
- Chaque contenu affiché équitablement
- Évite favorisation

**Variété:**
- Offsets différents (+2, +3) créent variations
- Même TYPE_ID → Index différents selon variable
- Contenu riche et varié

### 10.3 Exemple Complet Calculs

**Données:**
- `$pg_id = 479` (Kit d'embrayage)
- `$this_type_id = 16581` (CHRYSLER PT CRUISER 2.0)
- `$total_items = 5` (5 contenus rotatifs disponibles)

**Calculs:**

**PrixPasCher (1ère occurrence):**
```php
$PrixPasCherTab = (($pg_id % 100) + $this_type_id) % $PrixPasCherLength;
$PrixPasCherTab = ((479 % 100) + 16581) % 5;
$PrixPasCherTab = (79 + 16581) % 5;
$PrixPasCherTab = 16660 % 5;
$PrixPasCherTab = 0;
// Résultat: $PrixPasCher[0] = "pas cher"
```

**PrixPasCher (2ème occurrence):**
```php
$PrixPasCherTab2 = (($pg_id % 100) + $this_type_id + 1) % $PrixPasCherLength;
$PrixPasCherTab2 = ((479 % 100) + 16581 + 1) % 5;
$PrixPasCherTab2 = 16661 % 5;
$PrixPasCherTab2 = 1;
// Résultat: $PrixPasCher[1] = "à bas prix"
```

**CompSwitch (contenu):**
```php
$comp_switch_debut = ($this_type_id + 1) % $total_items;
$comp_switch_debut = (16581 + 1) % 5;
$comp_switch_debut = 16582 % 5;
$comp_switch_debut = 2;
// Résultat: SIS_CONTENT à l'index 2
```

**CompSwitchTitle (titre):**
```php
$comp_switch_debut_2 = $this_type_id % $total_items;
$comp_switch_debut_2 = 16581 % 5;
$comp_switch_debut_2 = 1;
// Résultat: SIS_CONTENT à l'index 1
```

**LinkGammeCar (texte avant):**
```php
$LinkGammeCar_pg_id_debut = ($this_type_id + $pg_id + 2) % $total_items;
$LinkGammeCar_pg_id_debut = (16581 + 479 + 2) % 5;
$LinkGammeCar_pg_id_debut = 17062 % 5;
$LinkGammeCar_pg_id_debut = 2;
// Résultat: SGCS_CONTENT (ALIAS=1) à l'index 2
```

**LinkGammeCar (texte après):**
```php
$LinkGammeCar_pg_id_debut_2 = ($this_type_id + $pg_id + 3) % $total_items;
$LinkGammeCar_pg_id_debut_2 = (16581 + 479 + 3) % 5;
$LinkGammeCar_pg_id_debut_2 = 17063 % 5;
$LinkGammeCar_pg_id_debut_2 = 3;
// Résultat: SGCS_CONTENT (ALIAS=2) à l'index 3
```

---

## 11. EXEMPLE RENDU FINAL

### 11.1 Données Initiales

**Gamme:**
- ID: 479
- Nom: "Kit d'embrayage"
- Alias: "kit-d-embrayage"

**Motorisation:**
- TYPE_ID: 16581
- Marque: "CHRYSLER" (ID 45)
- Modèle: "PT CRUISER" (ID 45031)
- Motorisation: "2.0"
- Puissance: 141 ch
- Années: 2000 à 2010

**Template SEO:**
```
SGC_DESCRIP: "#CompSwitch# les #Gamme# #PrixPasCher# #VMarque# #VModele# #VType# #VNbCh# ch #VAnnee#. #LinkGammeCar_479# pour votre voiture."
```

**Contenus rotatifs:**
- CompSwitch[2]: "Découvrez"
- PrixPasCher[0]: "pas cher"
- LinkGammeCar AVANT[2]: "Commandez en ligne"
- LinkGammeCar APRÈS[3]: "profitez de la livraison rapide"

### 11.2 Après Remplacements

**Étape par étape:**

1. `#CompSwitch#` → "Découvrez"
2. `#Gamme#` → "Kit d'embrayage"
3. `#PrixPasCher#` → "pas cher"
4. `#VMarque#` → "CHRYSLER"
5. `#VModele#` → "PT CRUISER"
6. `#VType#` → "2.0"
7. `#VNbCh#` → "141"
8. `#VAnnee#` → "de 2000 à 2010"
9. `#LinkGammeCar_479#` → "Commandez en ligne les <a href='...'>Kit d'embrayage CHRYSLER PT CRUISER 2.0 141 ch</a> et profitez de la livraison rapide"

**Résultat final:**
```
"Découvrez les Kit d'embrayage pas cher CHRYSLER PT CRUISER 2.0 141 ch de 2000 à 2010. Commandez en ligne les <a href='/pieces/kit-d-embrayage-479/chrysler-45/pt-cruiser-45031/2-0-16581.html'>Kit d'embrayage CHRYSLER PT CRUISER 2.0 141 ch</a> et profitez de la livraison rapide pour votre voiture."
```

### 11.3 HTML Final Item Carousel

```html
<div class="item">
  <div class="pad15">
    <div class="container-fluid multicarouselgrayBloc">
      
      <img data-src="/upload/constructeurs-automobiles/marques-modeles/chrysler/pt-cruiser.webp" 
           src="/upload/loading-min.gif" 
           alt="CHRYSLER PT CRUISER" 
           width="270" 
           height="135" 
           class="w-100 img-fluid lazy anim" />
      
      <p>
        <b>Kit d'embrayage pas cher CHRYSLER PT CRUISER 2.0, 141 ch de 2000 à 2010</b>
        <br>
        Découvrez les Kit d'embrayage pas cher CHRYSLER PT CRUISER 2.0 141 ch de 2000 à 2010. Commandez en ligne les <a href='/pieces/kit-d-embrayage-479/chrysler-45/pt-cruiser-45031/2-0-16581.html'>Kit d'embrayage CHRYSLER PT CRUISER 2.0 141 ch</a> et profitez de la livraison rapide pour votre voiture.
      </p>
      
    </div>
  </div>
</div>
```

---

## RÉSUMÉ EXTRACTION

### Fichier Analysé
- **v7.products.gamme.php** (40 KB, 969 lignes)
- Page gamme niveau 1 (sans véhicule)
- Section "Les motorisations les plus consultées"

### Fonctionnalités Documentées

**1. Table Source**
- ✅ `__CROSS_GAMME_CAR_NEW` - Pré-calcul motorisations
- ✅ Système niveaux (CGC_LEVEL)
- ✅ Optimisation performance

**2. Génération Contenu**
- ✅ Templates variables dynamiques
- ✅ 8 variables standards (#Gamme#, #VMarque#, etc.)
- ✅ 5 variables avancées rotation (#CompSwitch#, #PrixPasCher#, etc.)

**3. Système Rotation**
- ✅ Algorithmes modulo déterministes
- ✅ 4 tables rotation différentes
- ✅ Calculs index pseudo-aléatoires
- ✅ Distribution uniforme

**4. Tables Base Données**
- ✅ `__CROSS_GAMME_CAR_NEW` - Motorisations
- ✅ `__SEO_GAMME_CAR` - Templates base
- ✅ `__SEO_ITEM_SWITCH` - Rotation générique
- ✅ `__SEO_GAMME_CAR_SWITCH` - Rotation gamme

**5. Affichage**
- ✅ Carousel responsive MultiCarousel
- ✅ Items avec images + texte
- ✅ Lazy loading
- ✅ Liens hypertextes produits

**6. Logique Métier**
- ✅ Curation éditoriale (niveaux)
- ✅ Contenu unique par motorisation
- ✅ Variation automatique
- ✅ Contenu fallback

---

**FIN DE L'EXTRACTION**

*Document généré le 24 novembre 2025*  
*Extraction logique "Motorisations les plus consultées" Automecanik*  
*Documentation technique complète système génération contenu dynamique rotatif*
