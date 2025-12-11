# RAPPORT COMPLET - LOGIQUE MÉTIER PRODUITS AUTOMECANIK
**Date:** 22 novembre 2025  
**Fichiers analysés:** 6 fichiers PHP (144 KB)  
**Objectif:** Documentation complète pour migration vers NestJS/Supabase

---

## 1. ARCHITECTURE GÉNÉRALE

### 1.1 Structure des Pages Produits

**Deux types de pages principales:**

1. **Page Listing (v7.products.car.gamme.php)** - 88 KB, 1,965 lignes
   - URL: `/pieces/{gamme}-{pg_id}/{marque}-{marque_id}/{modele}-{modele_id}/type-{type_id}.html`
   - Type: `composit` (combine gamme + véhicule)
   - Fonction: Liste des produits filtrés par gamme et véhicule

2. **Page Fiche Produit (v7.products.fiche.php)** - 20 KB, 498 lignes
   - URL: `/fiche/{piece_id}/{type_id}`
   - Type: `fiche`
   - Fonction: Détails d'un produit spécifique

---

## 2. PAGE LISTING PRODUITS (v7.products.car.gamme.php)

### 2.1 Paramètres URL Requis

```php
$pg_id = $_GET['pg_id'];        // ID gamme (ex: 2462 = rotule suspension)
$marque_id = $_GET['marque_id']; // ID marque (ex: 45 = Chrysler)
$modele_id = $_GET['modele_id']; // ID modèle (ex: 45031 = PT Cruiser)
$type_id = $_GET['type_id'];     // ID type (ex: 16581 = version spécifique)
```

### 2.2 Validation Initiale

**Vérification gamme:**
```sql
SELECT PG_ID FROM PIECES_GAMME 
WHERE PG_ID = $pg_id AND PG_DISPLAY = 1 AND PG_LEVEL IN (1,2)
```

**Vérification véhicule:**
```sql
SELECT TYPE_ID FROM AUTO_TYPE 
WHERE TYPE_ID = $type_id AND TYPE_MARQUE_ID = $marque_id 
AND TYPE_MODELE_ID = $modele_id AND TYPE_DISPLAY = 1
```

**Si invalide:** Retourne page 410 (Gone)

### 2.3 Comptage Articles

**Requête principale:**
```sql
SELECT DISTINCT PIECE_ID 
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id 
  AND PIECE_DISPLAY = 1
```

**Si aucun article:** Retourne page 412 (Precondition Failed)

### 2.4 Prix Minimum

```sql
SELECT MIN(PRI_VENTE_TTC * PIECE_QTY_SALE) as MinPrice
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_PRICE ON PRI_PIECE_ID = PIECE_ID
WHERE RTP_TYPE_ID = $type_id AND RTP_PG_ID = $pg_id
```

### 2.5 Données Gamme

```sql
SELECT PG_NAME, PG_ALIAS, PG_IMG, PG_NAME_URL, PG_NAME_META,
       MF_ID, MF_NAME, MF_ALIAS
FROM PIECES_GAMME
JOIN CATALOG_GAMME_FAMILY ON MF_ID = PG_MF_ID
WHERE PG_ID = $pg_id
```

**Champs utilisés:**
- `PG_NAME`: Nom complet (ex: "Rotule de suspension")
- `PG_ALIAS`: URL slug
- `PG_IMG`: Image gamme (format WebP/JPG)
- `MF_NAME`: Famille (ex: "Direction")

### 2.6 Données Véhicule

```sql
SELECT MARQUE_NAME, MARQUE_ALIAS, MARQUE_LOGO,
       MODELE_NAME, MODELE_ALIAS,
       TYPE_NAME, TYPE_ALIAS, TYPE_FUEL, TYPE_POWER_PS,
       TYPE_DATE_START, TYPE_DATE_END, TYPE_CAROSSERIE, TYPE_CODE_MOTEUR
FROM AUTO_TYPE
JOIN AUTO_MARQUE ON MARQUE_ID = TYPE_MARQUE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
WHERE TYPE_ID = $type_id
```

### 2.7 Système de Filtrage

#### A. Filtre Côté (Essieu)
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

**Valeurs:** Avant, Arrière, Gauche, Droite

#### B. Filtre Qualité
```sql
SELECT DISTINCT PM_OES
FROM PIECES_MARQUE
JOIN PIECES_RELATION_TYPE ON RTP_PM_ID = PM_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE PM_DISPLAY = 1 
  AND RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id
ORDER BY PM_OES
```

**Valeurs:**
- `PM_OES = 'A'` → "AFTERMARKET"
- `PM_OES = 'O'` → "OES"
- Prix consigne > 0 → "Echange Standard"

#### C. Filtre Performance (Étoiles)
```sql
SELECT DISTINCT PM_NB_STARS
FROM PIECES_MARQUE
JOIN PIECES_RELATION_TYPE ON RTP_PM_ID = PM_ID
WHERE PM_DISPLAY = 1 
  AND RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id
  AND PM_NB_STARS > 0
ORDER BY PM_NB_STARS DESC
```

**Affichage:** 1 à 6 étoiles

#### D. Filtre Équipementier
```sql
SELECT DISTINCT PM_ID, PM_NAME, PM_ALIAS
FROM PIECES_MARQUE
JOIN PIECES_RELATION_TYPE ON RTP_PM_ID = PM_ID
WHERE PM_DISPLAY = 1 
  AND RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID = $pg_id
ORDER BY PM_SORT
```

### 2.8 Listing Produits (Regroupés)

**Regroupement par sous-catégorie:**
```sql
SELECT DISTINCT PIECE_FIL_ID, PSF_ID, PIECE_FIL_NAME, PSF_SIDE
FROM PIECES_RELATION_TYPE
JOIN PIECES_SIDE_FILTRE ON PSF_ID = RTP_PSF_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
WHERE RTP_TYPE_ID = $type_id AND RTP_PG_ID = $pg_id
```

**Pour chaque groupe, requête produits:**
```sql
SELECT DISTINCT 
  PIECE_ID, PIECE_REF, PIECE_REF_CLEAN, PIECE_DES, 
  PIECE_NAME, PIECE_HAS_IMG, PIECE_HAS_OEM, 
  PIECE_QTY_SALE, PIECE_QTY_PACK,
  COALESCE(PSF_SIDE, PIECE_NAME_SIDE) AS PIECE_NAME_SIDE,
  PIECE_NAME_COMP,
  PM_ID, PM_NAME, PM_ALIAS, PM_LOGO, 
  COALESCE(PIECE_DES, PM_QUALITY) AS PM_QUALITY,
  PM_OES, PM_NB_STARS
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

### 2.9 Calcul Prix par Produit

```sql
SELECT PRI_CONSIGNE_TTC, PRI_VENTE_HT, PRI_VENTE_TTC 
FROM PIECES_PRICE 
WHERE PRI_PIECE_ID = $piece_id 
ORDER BY PRI_TYPE DESC
```

**Calcul:**
```php
$price_PV_TTC = $PRI_VENTE_TTC * $PIECE_QTY_SALE;
$price_CS_TTC = $PRI_CONSIGNE_TTC * $PIECE_QTY_SALE;
```

**Affichage:**
- Prix vente: `123.45 €`
- Si consigne > 0: `Consigne 50.00 € (Total 173.45 € TTC)`

### 2.10 Images Produits

```sql
SELECT CONCAT('rack/', PMI_FOLDER, '/', PMI_NAME) AS PIECE_IMG 
FROM PIECES_MEDIA_IMG 
WHERE PMI_PIECE_ID = $piece_id AND PMI_DISPLAY = 1
```

**Fallback:** `upload/articles/no.png` si pas d'image

### 2.11 Attributs Produit (data-category)

**Utilisé pour filtrage JavaScript:**
```html
data-category="<?php echo $filter_pg_alias; ?> 
               <?php echo $filter_psf_alias; ?> 
               <?php echo $filter_pm_quality_alias; ?> 
               <?php echo $filter_pm_stars_alias; ?> 
               <?php echo $filter_pm_alias; ?>"
```

**Exemple:**
```html
data-category="rotule-de-suspension avant aftermarket st4ars trw"
```

### 2.12 Cross-Selling (Gammes Liées)

**Gammes de même famille:**
```sql
SELECT DISTINCT PG_ID, PG_NAME, PG_ALIAS
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
WHERE RTP_TYPE_ID = $type_id 
  AND RTP_PG_ID != $pg_id
  AND MC_MF_PRIME = $mc_mf_prime 
  AND MC_PG_ID != $pg_id
ORDER BY MC_SORT
```

**Gammes à contrôler (cross-reference):**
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

### 2.13 Sélecteur Véhicule

**Requête constructeurs:**
```sql
SELECT MARQUE_ID, MARQUE_NAME, MARQUE_TOP   
FROM AUTO_MARQUE 
WHERE MARQUE_DISPLAY = 1 
ORDER BY MARQUE_SORT
```

**AJAX Cascade:**
1. Sélection marque → appel `_form.get.car.year.php`
2. Sélection année → appel `_form.get.car.modele.php`
3. Sélection modèle → appel `_form.get.car.type.php`
4. Sélection motorisation → redirection vers page produit

---

## 3. PAGE FICHE PRODUIT (v7.products.fiche.php)

### 3.1 Paramètres

```php
$this_piece_id = $_GET['piece_id'];
$this_type_id = $_GET['type_id'];
```

### 3.2 Données Produit

```sql
SELECT 
  PIECE_REF, PIECE_DES, PIECE_NAME, PIECE_NAME_COMP, 
  COALESCE(PSF_SIDE, PIECE_NAME_SIDE) AS PIECE_NAME_SIDE,
  PIECE_DISPLAY, PIECE_HAS_IMG,  
  PM_NAME, PM_LOGO, 
  COALESCE(PIECE_DES, PM_QUALITY) AS PM_QUALITY
FROM PIECES_RELATION_TYPE
JOIN PIECES_SIDE_FILTRE ON PSF_ID = RTP_PSF_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID
JOIN PIECES_MARQUE ON PM_ID = PIECE_PM_ID
WHERE RTP_TYPE_ID = $this_type_id 
  AND RTP_PIECE_ID = $this_piece_id
```

### 3.3 Critères Techniques

**Critères génériques + spécifiques véhicule:**
```sql
SELECT DISTINCT 
  PCL_CRI_ID, PCL_CRI_CRITERIA, PC_CRI_VALUE AS PCL_VALUE,
  PCL_CRI_UNIT, PCL_SORT, PCL_LEVEL
FROM PIECES_CRITERIA
JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = PC_CRI_ID 
  AND PCL_PG_PID = PC_PG_PID AND PC_DISPLAY = 1
WHERE PC_PIECE_ID = $this_piece_id AND PCL_DISPLAY = 1 

UNION 

SELECT DISTINCT 
  PCL_CRI_ID, PCL_CRI_CRITERIA, RCP_CRI_VALUE AS PCL_VALUE, 
  PCL_CRI_UNIT, PCL_SORT, PCL_LEVEL
FROM PIECES_RELATION_CRITERIA
JOIN PIECES_CRITERIA_LINK ON PCL_CRI_ID = RCP_CRI_ID 
  AND PCL_PG_PID = RCP_PG_PID AND RCP_DISPLAY = 1
WHERE RCP_TYPE_ID = $this_type_id 
  AND RCP_PIECE_ID = $this_piece_id 
  AND PCL_DISPLAY = 1 

ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
```

**Exemple critères:**
- Diamètre: 28 mm
- Longueur: 350 mm
- Filetage: M14x1.5
- Côté: Avant gauche

### 3.4 Composition (Kits)

```sql
SELECT DISTINCT PLI_QUANTITY, PIECE_NAME  
FROM PIECES_LIST
JOIN PIECES ON PIECE_ID = PLI_PIECE_COMPONENT
WHERE PLI_PIECE_ID = $this_piece_id 
ORDER BY PLI_SORT
```

**Exemple:**
- 2 x Rotule de suspension
- 2 x Écrou
- 2 x Graisse

### 3.5 Références OEM

```sql
SELECT DISTINCT PRB_ID, PRB_NAME 
FROM PIECES_REF_OEM
JOIN PIECES_REF_BRAND ON PRB_ID = PRO_PRB_ID
WHERE PRO_PIECE_ID = $this_piece_id 
ORDER BY PRB_NAME
```

**Pour chaque marque:**
```sql
SELECT PRO_OEM 
FROM PIECES_REF_OEM
WHERE PRO_PIECE_ID = $this_piece_id 
  AND PRO_PRB_ID = $prb_id
```

**Exemple:**
- **CHRYSLER:** 04782769AA, 4782769AA
- **DODGE:** 04782769AA

### 3.6 Références Équipementiers

```sql
SELECT DISTINCT PRB_ID, PRB_NAME
FROM PIECES_REF_SEARCH
JOIN PIECES_REF_BRAND ON PRB_ID = PRS_PRB_ID 
  AND PRS_KIND IN (4,2)
WHERE PRS_PIECE_ID = $this_piece_id 
ORDER BY PRB_NAME
```

**Pour chaque équipementier:**
```sql
SELECT PRS_REF
FROM PIECES_REF_SEARCH
WHERE PRS_PIECE_ID = $this_piece_id 
  AND PRS_PRB_ID = $prb_id
```

### 3.7 Compatibilité Véhicules

**Marques compatibles:**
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

**Modèles par marque:**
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

**Types par modèle:**
```sql
SELECT DISTINCT TYPE_ID, TYPE_NAME, TYPE_FUEL, TYPE_POWER_PS 
FROM PIECES_RELATION_TYPE
JOIN AUTO_TYPE ON TYPE_ID = RTP_TYPE_ID
WHERE RTP_PIECE_ID = $this_piece_id 
  AND TYPE_DISPLAY = 1 
  AND TYPE_MODELE_ID = $modele_id
ORDER BY TYPE_SORT
```

### 3.8 SEO Fiche Produit

```php
$pageRobots = "noindex, nofollow";  // Fiches non indexées
$relfollow = 0;
```

---

## 4. APPELS AJAX/MODAL

### 4.1 Modal Fiche Produit (v7.products.fiche.call.php)

**Déclenchement:**
```html
<button data-toggle="modal" 
        data-target="#pieceTechnicalModal" 
        data-whatever="{piece_id}/{type_id}">
```

**JavaScript:**
```javascript
$('#pieceTechnicalModal').on('show.bs.modal', function (event) {
  var recipient = button.data('whatever');
  var url = domain + "/fiche/" + recipient;
  $(".modal-body").html('<iframe src="'+url+'"></iframe>');
});
```

### 4.2 Modal Panier

**Inclusion:** `global.mycart.call.inpage.php`

---

## 5. TABLES BASE DE DONNÉES

### 5.1 Tables Principales

#### PIECES
```
Colonnes clés:
- PIECE_ID (PK)
- PIECE_REF (référence)
- PIECE_REF_CLEAN (ref nettoyée)
- PIECE_NAME (nom)
- PIECE_NAME_SIDE (côté)
- PIECE_NAME_COMP (complément)
- PIECE_DES (description)
- PIECE_PG_ID (FK gamme)
- PIECE_PM_ID (FK marque)
- PIECE_FIL_ID (FK filtre)
- PIECE_DISPLAY (0/1)
- PIECE_HAS_IMG (0/1)
- PIECE_HAS_OEM (0/1)
- PIECE_QTY_SALE (quantité vente)
- PIECE_QTY_PACK (quantité pack)
```

#### PIECES_RELATION_TYPE (Table pivot produit-véhicule)
```
Colonnes:
- RTP_ID (PK)
- RTP_PIECE_ID (FK PIECES)
- RTP_TYPE_ID (FK AUTO_TYPE)
- RTP_PG_ID (FK PIECES_GAMME)
- RTP_PM_ID (FK PIECES_MARQUE)
- RTP_PSF_ID (FK PIECES_SIDE_FILTRE)
```

#### PIECES_PRICE
```
Colonnes:
- PRI_ID (PK)
- PRI_PIECE_ID (FK)
- PRI_VENTE_HT (prix HT)
- PRI_VENTE_TTC (prix TTC)
- PRI_CONSIGNE_TTC (consigne)
- PRI_DISPO (disponibilité)
- PRI_TYPE (type prix: 0=normal, 1=promo)
```

#### PIECES_GAMME
```
Colonnes:
- PG_ID (PK)
- PG_NAME (nom complet)
- PG_ALIAS (URL slug)
- PG_NAME_URL (nom URL)
- PG_NAME_META (nom meta)
- PG_IMG (image)
- PG_WALL (wallpaper)
- PG_MF_ID (FK famille)
- PG_LEVEL (1 ou 2)
- PG_DISPLAY (0/1)
- PG_SORT (tri)
```

#### PIECES_MARQUE (Équipementiers)
```
Colonnes:
- PM_ID (PK)
- PM_NAME (nom)
- PM_ALIAS (URL slug)
- PM_LOGO (logo)
- PM_QUALITY (qualité)
- PM_OES ('A'=Aftermarket, 'O'=OES)
- PM_NB_STARS (1-6 étoiles)
- PM_DISPLAY (0/1)
- PM_SORT (tri)
```

#### PIECES_SIDE_FILTRE
```
Colonnes:
- PSF_ID (PK)
- PSF_SIDE (Avant/Arrière/Gauche/Droite)
- PSF_SORT (tri)
```

#### PIECES_MEDIA_IMG
```
Colonnes:
- PMI_ID (PK)
- PMI_PIECE_ID (FK)
- PMI_FOLDER (dossier rack)
- PMI_NAME (nom fichier)
- PMI_DISPLAY (0/1)
```

### 5.2 Tables Critères Techniques

#### PIECES_CRITERIA
```
Colonnes:
- PC_ID (PK)
- PC_PIECE_ID (FK)
- PC_PG_PID (gamme parent)
- PC_CRI_ID (FK critère)
- PC_CRI_VALUE (valeur)
- PC_DISPLAY (0/1)
```

#### PIECES_RELATION_CRITERIA
```
Colonnes:
- RCP_ID (PK)
- RCP_PIECE_ID (FK)
- RCP_TYPE_ID (FK véhicule)
- RCP_PG_PID (gamme parent)
- RCP_CRI_ID (FK critère)
- RCP_CRI_VALUE (valeur spécifique)
- RCP_DISPLAY (0/1)
```

#### PIECES_CRITERIA_LINK
```
Colonnes:
- PCL_ID (PK)
- PCL_CRI_ID (FK)
- PCL_PG_PID (gamme parent)
- PCL_CRI_CRITERIA (nom critère)
- PCL_CRI_UNIT (unité)
- PCL_LEVEL (1 ou 2)
- PCL_SORT (tri)
- PCL_DISPLAY (0/1)
```

### 5.3 Tables Références

#### PIECES_REF_OEM (Références origine)
```
Colonnes:
- PRO_ID (PK)
- PRO_PIECE_ID (FK)
- PRO_PRB_ID (FK marque)
- PRO_OEM (référence)
```

#### PIECES_REF_SEARCH (Références équipementiers)
```
Colonnes:
- PRS_ID (PK)
- PRS_PIECE_ID (FK)
- PRS_PRB_ID (FK marque)
- PRS_REF (référence)
- PRS_KIND (2=équip, 4=OEM)
```

#### PIECES_REF_BRAND
```
Colonnes:
- PRB_ID (PK)
- PRB_NAME (nom marque)
```

### 5.4 Tables Véhicules

#### AUTO_TYPE
```
Colonnes:
- TYPE_ID (PK)
- TYPE_MARQUE_ID (FK)
- TYPE_MODELE_ID (FK)
- TYPE_NAME (nom)
- TYPE_ALIAS (URL slug)
- TYPE_FUEL (essence/diesel)
- TYPE_POWER_PS (puissance ch)
- TYPE_POWER_KW (puissance kW)
- TYPE_DATE_START (année début)
- TYPE_DATE_END (année fin)
- TYPE_CAROSSERIE (berline/break...)
- TYPE_CODE_MOTEUR (code)
- TYPE_DISPLAY (0/1)
- TYPE_SORT (tri)
```

#### AUTO_MARQUE
```
Colonnes:
- MARQUE_ID (PK)
- MARQUE_NAME (nom)
- MARQUE_ALIAS (URL slug)
- MARQUE_LOGO (logo)
- MARQUE_TOP (constructeur populaire)
- MARQUE_DISPLAY (0/1)
- MARQUE_SORT (tri)
```

#### AUTO_MODELE
```
Colonnes:
- MODELE_ID (PK)
- MODELE_MARQUE_ID (FK)
- MODELE_NAME (nom)
- MODELE_ALIAS (URL slug)
- MODELE_DISPLAY (0/1)
- MODELE_SORT (tri)
```

### 5.5 Tables Catalogue

#### CATALOG_GAMME_FAMILY
```
Colonnes:
- MF_ID (PK)
- MF_NAME (nom famille: Direction, Freinage...)
- MF_ALIAS (URL slug)
```

#### CATALOG_GAMME
```
Colonnes:
- MC_ID (PK)
- MC_MF_PRIME (FK famille primaire)
- MC_PG_ID (FK gamme)
- MC_SORT (tri)
```

#### PIECES_GAMME_CROSS
```
Colonnes:
- PGC_ID (PK)
- PGC_PG_ID (FK gamme source)
- PGC_PG_CROSS (FK gamme liée)
- PGC_LEVEL (niveau)
```

### 5.6 Tables Composition

#### PIECES_LIST (Kits)
```
Colonnes:
- PLI_ID (PK)
- PLI_PIECE_ID (FK produit parent)
- PLI_PIECE_COMPONENT (FK composant)
- PLI_QUANTITY (quantité)
- PLI_SORT (tri)
```

---

## 6. RÈGLES MÉTIER

### 6.1 Calcul Prix

1. **Prix de base:** `PRI_VENTE_TTC` (table PIECES_PRICE)
2. **Quantité:** `PIECE_QTY_SALE` (table PIECES)
3. **Prix final:** `PRI_VENTE_TTC * PIECE_QTY_SALE`
4. **Consigne:** `PRI_CONSIGNE_TTC * PIECE_QTY_SALE`
5. **Total TTC:** `(PRI_VENTE_TTC + PRI_CONSIGNE_TTC) * PIECE_QTY_SALE`

**Type prix:**
- `PRI_TYPE = 0`: Prix normal
- `PRI_TYPE = 1`: Prix promotionnel

### 6.2 Qualité Produit

**Logique:**
```php
if ($PRI_CONSIGNE_TTC > 0) {
    $qualite = "Echange Standard";
} else if ($PM_OES == 'A') {
    $qualite = "AFTERMARKET";
} else {
    $qualite = "OES";  // Qualité équivalent origine
}
```

### 6.3 Performance (Étoiles)

- **PM_NB_STARS:** 1 à 6 étoiles
- Affichage: `***` (pleines) + `<u>***</u>` (vides)
- Filtre: `st1ars`, `st2ars`, ..., `st6ars`

### 6.4 Disponibilité

**Champs:**
- `PIECE_DISPLAY = 1`: Produit actif
- `PM_DISPLAY = 1`: Marque active
- `TYPE_DISPLAY = 1`: Véhicule actif
- `PRI_DISPO`: Statut stock (non utilisé dans pages extraites)

### 6.5 Images

**Format:**
- Desktop: WebP (`isMacVersion = false`)
- Mac: JPG/PNG (`isMacVersion = true`)

**Lazy loading:** `data-src` + `src="/upload/loading-min.gif"`

### 6.6 Filtrage JavaScript

**Système OR dans chaque groupe:**
```javascript
// Si filtre PM sélectionné: afficher tous produits de ces marques
// Si filtre qualité: afficher tous produits de ces qualités
// Si filtre étoiles: afficher tous produits avec ces notes
// Combinaison: intersection des groupes
```

**Attribut data-category:**
```
"rotule-de-suspension avant aftermarket st4ars trw"
```

### 6.7 Validation Véhicule

**Étapes:**
1. Vérifier `TYPE_DISPLAY = 1`
2. Vérifier `TYPE_MARQUE_ID` correspond
3. Vérifier `TYPE_MODELE_ID` correspond
4. Vérifier gamme `PG_DISPLAY = 1` et `PG_LEVEL IN (1,2)`

**Si échec:** Retour 410

---

## 7. FLUX UTILISATEUR

### 7.1 Parcours Produit Typique

1. **Sélection véhicule** (homepage ou header)
   - Marque → Année → Modèle → Motorisation
   
2. **Choix gamme** (ex: Rotule de suspension)
   - Depuis catalogue ou recherche
   
3. **Page listing produits**
   - URL: `/pieces/rotule-de-suspension-2462/chrysler-45/pt-cruiser-45031/type-16581.html`
   - Application filtres (côté, qualité, marque)
   - Tri produits (prix, performance)
   
4. **Clic "Voir fiche"**
   - Modal AJAX avec iframe
   - URL iframe: `/fiche/{piece_id}/{type_id}`
   
5. **Ajout panier**
   - Modal confirmation
   - AJAX vers `global.mycart.call.inpage.php`

### 7.2 Changement Véhicule

**Depuis page produit:**
1. Clic "modifier véhicule"
2. Formulaire cascade AJAX
3. Sélection nouveau type
4. Redirection: `/pieces/{gamme}-{pg_id}/{marque}-{marque_id}/{modele}-{modele_id}/type-{new_type_id}.html`

---

## 8. SEO PRODUITS

### 8.1 Meta-Tags

**Page listing:**
```php
$pagetitle = "Variables dynamiques depuis __SEO_GAMME_CAR";
$pagedescription = "Contenu rotatif avec #CompSwitch#";
$pagekeywords = "Gamme + Marque + Modèle + Type";
$pageRobots = "index, follow";  // Indexé
```

**Page fiche:**
```php
$pagetitle = $PIECE_NAME . " " . $PM_NAME . " " . $PIECE_REF;
$pageRobots = "noindex, nofollow";  // NON indexé
```

### 8.2 Variables SEO Dynamiques

**Liste complète:**
- `#Gamme#` → Nom gamme
- `#VMarque#` → Nom marque
- `#VModele#` → Nom modèle
- `#VType#` → Nom type
- `#VAnnee#` → Dates (2000-2010)
- `#VNbCh#` → Puissance ch
- `#VCarosserie#` → Berline/Break...
- `#VMotorisation#` → Essence/Diesel
- `#VCodeMoteur#` → Code moteur
- `#MinPrice#` → Prix minimum
- `#PrixPasCher#` → Texte rotatif prix
- `#VousPropose#` → Texte rotatif proposition
- `#CompSwitch#`, `#CompSwitch_1_X#`, `#CompSwitch_2_X#`, `#CompSwitch_3_X#` → Contenus rotatifs
- `#LinkCar#`, `#LinkCarAll#` → Liens véhicule
- `#LinkGamme_X#`, `#LinkGammeCar_X#` → Liens gammes

### 8.3 Tables SEO

#### __SEO_GAMME_CAR
```
Colonnes:
- SGC_ID, SGC_PG_ID
- SGC_TITLE (template titre)
- SGC_DESCRIP (template description)
- SGC_PREV (prévisualisation)
- SGC_CONTENT (contenu long)
```

#### __SEO_GAMME_CAR_SWITCH
```
Colonnes:
- SGCS_ID
- SGCS_PG_ID (FK gamme)
- SGCS_ALIAS (1/2/3)
- SGCS_CONTENT (texte rotatif)
```

#### __SEO_FAMILY_GAMME_CAR_SWITCH
```
Colonnes:
- SFGCS_ID
- SFGCS_MF_ID (FK famille)
- SFGCS_PG_ID (FK gamme)
- SFGCS_ALIAS (11-16)
- SFGCS_CONTENT (texte famille)
```

---

## 9. PERFORMANCE & OPTIMISATION

### 9.1 Techniques Utilisées

**Lazy Loading:**
```javascript
// Images chargées au scroll
<img data-src="real-url.jpg" src="loading.gif" class="lazy" />
```

**Carousel Multi-Items:**
- Bibliothèque custom `MultiCarousel`
- 1/2/3/4 items selon breakpoint

**Filtres Client-Side:**
- Checkboxes JavaScript
- Pas de rechargement page

**Modal Iframe:**
- Fiche produit en iframe
- Chargement à la demande

### 9.2 Requêtes Répétées

**À optimiser:**

1. **Gammes externes** (boucle)
   - Requête répétée pour chaque gamme
   - Solution: Single query avec JOIN

2. **Prix produit** (pour chaque listing)
   - Une requête par produit
   - Solution: LEFT JOIN dans requête principale

3. **Images produit**
   - Une requête par produit
   - Solution: LEFT JOIN PIECES_MEDIA_IMG

4. **Switch SEO**
   - Multiples requêtes pour variables
   - Solution: Pré-charger en mémoire

### 9.3 Index Recommandés

```sql
-- Performance listing produits
CREATE INDEX idx_rtp_type_pg ON PIECES_RELATION_TYPE(RTP_TYPE_ID, RTP_PG_ID);
CREATE INDEX idx_piece_display ON PIECES(PIECE_DISPLAY, PIECE_PG_ID);
CREATE INDEX idx_price_piece ON PIECES_PRICE(PRI_PIECE_ID, PRI_TYPE);

-- Performance filtres
CREATE INDEX idx_rtp_psf ON PIECES_RELATION_TYPE(RTP_PSF_ID, RTP_TYPE_ID);
CREATE INDEX idx_pm_oes ON PIECES_MARQUE(PM_OES, PM_DISPLAY);

-- Performance images
CREATE INDEX idx_pmi_piece ON PIECES_MEDIA_IMG(PMI_PIECE_ID, PMI_DISPLAY);

-- Performance véhicules
CREATE INDEX idx_type_marque_modele ON AUTO_TYPE(TYPE_MARQUE_ID, TYPE_MODELE_ID, TYPE_DISPLAY);
```

---

## 10. MIGRATION NESTJS/SUPABASE

### 10.1 Architecture Proposée

**Backend NestJS:**

```
src/
├── products/
│   ├── controllers/
│   │   ├── products-listing.controller.ts
│   │   └── products-detail.controller.ts
│   ├── services/
│   │   ├── products.service.ts
│   │   ├── filters.service.ts
│   │   └── pricing.service.ts
│   ├── entities/
│   │   ├── piece.entity.ts
│   │   ├── piece-relation-type.entity.ts
│   │   └── piece-price.entity.ts
│   └── dto/
│       ├── product-filter.dto.ts
│       └── product-listing.dto.ts
├── vehicles/
│   ├── services/
│   │   └── vehicles.service.ts
│   └── entities/
│       ├── auto-type.entity.ts
│       ├── auto-marque.entity.ts
│       └── auto-modele.entity.ts
└── seo/
    ├── services/
    │   └── seo-content.service.ts
    └── entities/
        └── seo-gamme-car.entity.ts
```

### 10.2 Endpoints API

#### GET /api/products/listing
```typescript
Query params:
{
  pg_id: number;
  type_id: number;
  filters?: {
    side?: string[];      // ['avant', 'gauche']
    quality?: string[];   // ['oes', 'aftermarket']
    stars?: number[];     // [4, 5, 6]
    brands?: number[];    // [12, 45, 78]
  };
  sort?: 'price_asc' | 'price_desc' | 'stars_desc';
  page?: number;
  limit?: number;
}

Response:
{
  vehicle: { marque, modele, type, specs },
  gamme: { name, family, image },
  filters: {
    sides: [...],
    qualities: [...],
    stars: [...],
    brands: [...]
  },
  products: [
    {
      id, ref, name, side, comp,
      brand: { id, name, logo, quality, stars },
      price: { sale, consigne, total },
      image: string,
      hasOem: boolean
    }
  ],
  crossSelling: { sameFamily: [...], toCheck: [...] },
  seo: { title, description, content },
  pagination: { total, page, pages }
}
```

#### GET /api/products/:pieceId/:typeId
```typescript
Response:
{
  product: {
    id, ref, name, side, comp,
    brand: { name, logo, quality },
    price: { sale, consigne, total, available },
    images: string[],
    criteria: [
      { name: "Diamètre", value: "28", unit: "mm" }
    ],
    composition: [
      { quantity: 2, name: "Rotule" }
    ],
    referencesOem: {
      "CHRYSLER": ["04782769AA", "4782769AA"],
      "DODGE": ["04782769AA"]
    },
    referencesEq: {
      "TRW": ["JBJ123"],
      "LEMFORDER": ["12345"]
    },
    compatibility: [
      {
        marque: "CHRYSLER",
        modeles: [
          {
            name: "PT CRUISER",
            types: [
              { name: "2.0", fuel: "Essence", power: 141 }
            ]
          }
        ]
      }
    ]
  }
}
```

#### GET /api/products/filters
```typescript
Query: { pg_id, type_id }

Response:
{
  sides: [{ id, name, alias }],
  qualities: [{ code, name, alias }],
  stars: [1, 2, 3, 4, 5, 6],
  brands: [{ id, name, alias, logo }]
}
```

#### GET /api/vehicles/cascade
```typescript
// Endpoint 1: GET /api/vehicles/marques
Response: [{ id, name, alias, logo, isTop }]

// Endpoint 2: GET /api/vehicles/years?marqueId=45
Response: [2000, 2001, ..., 2010]

// Endpoint 3: GET /api/vehicles/modeles?marqueId=45&year=2005
Response: [{ id, name, alias }]

// Endpoint 4: GET /api/vehicles/types?modeleId=45031
Response: [
  {
    id, name, alias, fuel, powerPs,
    dateStart, dateEnd, carosserie, codeMoteur
  }
]
```

### 10.3 Schéma Supabase

**Migrations principales:**

```sql
-- RLS Policies
ALTER TABLE pieces ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Public read pieces" ON pieces FOR SELECT USING (piece_display = true);

ALTER TABLE pieces_relation_type ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Public read relations" ON pieces_relation_type FOR SELECT USING (true);

ALTER TABLE pieces_price ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Public read prices" ON pieces_price FOR SELECT USING (true);

-- Functions utiles
CREATE OR REPLACE FUNCTION get_product_listing(
  p_pg_id INT,
  p_type_id INT
)
RETURNS TABLE (
  piece_id INT,
  piece_ref VARCHAR,
  piece_name VARCHAR,
  pm_name VARCHAR,
  price_ttc DECIMAL,
  -- ...
) AS $$
BEGIN
  RETURN QUERY
  SELECT DISTINCT 
    p.piece_id,
    p.piece_ref,
    p.piece_name,
    pm.pm_name,
    (pri.pri_vente_ttc * p.piece_qty_sale) as price_ttc
  FROM pieces_relation_type rtp
  JOIN pieces p ON p.piece_id = rtp.rtp_piece_id
  JOIN pieces_marque pm ON pm.pm_id = p.piece_pm_id
  JOIN pieces_price pri ON pri.pri_piece_id = p.piece_id
  WHERE rtp.rtp_type_id = p_type_id
    AND rtp.rtp_pg_id = p_pg_id
    AND p.piece_display = true
    AND pm.pm_display = true
  ORDER BY price_ttc;
END;
$$ LANGUAGE plpgsql;

-- Vues matérialisées pour performance
CREATE MATERIALIZED VIEW mv_product_counts AS
SELECT 
  rtp_pg_id,
  rtp_type_id,
  COUNT(DISTINCT rtp_piece_id) as count_products,
  MIN(pri.pri_vente_ttc * p.piece_qty_sale) as min_price
FROM pieces_relation_type rtp
JOIN pieces p ON p.piece_id = rtp.rtp_piece_id
JOIN pieces_price pri ON pri.pri_piece_id = p.piece_id
WHERE p.piece_display = true
GROUP BY rtp_pg_id, rtp_type_id;

CREATE INDEX idx_mv_product_counts ON mv_product_counts(rtp_pg_id, rtp_type_id);
```

### 10.4 Frontend (Next.js/React)

**Pages:**

```typescript
// app/pieces/[gammeSlug]/[marqueSlug]/[modeleSlug]/[typeSlug]/page.tsx
export default async function ProductListingPage({ params, searchParams }) {
  const { pgId, typeId } = parseParams(params);
  const filters = parseFilters(searchParams);
  
  const data = await fetchProductListing(pgId, typeId, filters);
  
  return (
    <ProductListingTemplate 
      vehicle={data.vehicle}
      gamme={data.gamme}
      products={data.products}
      filters={data.filters}
      seo={data.seo}
    />
  );
}
```

**Composants:**

```typescript
// components/ProductCard.tsx
export function ProductCard({ product }) {
  return (
    <div className="product-card" data-category={product.filterTags}>
      <Image src={product.brand.logo} alt={product.brand.name} />
      <Quality value={product.brand.quality} />
      <Stars count={product.brand.stars} />
      <Image src={product.image} alt={product.name} />
      <h3>{product.name} {product.brand.name} {product.ref}</h3>
      <Price value={product.price.sale} consigne={product.price.consigne} />
      <Button onClick={() => openModal(product.id)}>Voir fiche</Button>
      <Button onClick={() => addToCart(product.id)}>Ajouter</Button>
    </div>
  );
}

// components/ProductFilters.tsx
export function ProductFilters({ filters, onChange }) {
  return (
    <div className="filters">
      <FilterGroup label="Côté" options={filters.sides} name="side" />
      <FilterGroup label="Qualité" options={filters.qualities} name="quality" />
      <FilterGroup label="Performance" options={filters.stars} name="stars" />
      <FilterGroup label="Équipementiers" options={filters.brands} name="brands" />
    </div>
  );
}
```

### 10.5 État Global (Zustand/Redux)

```typescript
// stores/vehicleStore.ts
interface VehicleState {
  selectedMarque: Marque | null;
  selectedYear: number | null;
  selectedModele: Modele | null;
  selectedType: Type | null;
  setMarque: (marque: Marque) => void;
  setYear: (year: number) => void;
  setModele: (modele: Modele) => void;
  setType: (type: Type) => void;
  reset: () => void;
}

export const useVehicleStore = create<VehicleState>((set) => ({
  selectedMarque: null,
  selectedYear: null,
  selectedModele: null,
  selectedType: null,
  setMarque: (marque) => set({ selectedMarque: marque }),
  setYear: (year) => set({ selectedYear: year }),
  setModele: (modele) => set({ selectedModele: modele }),
  setType: (type) => set({ selectedType: type }),
  reset: () => set({ 
    selectedMarque: null, 
    selectedYear: null, 
    selectedModele: null, 
    selectedType: null 
  }),
}));

// stores/cartStore.ts
interface CartState {
  items: CartItem[];
  addItem: (pieceId: number, quantity: number) => void;
  removeItem: (pieceId: number) => void;
  updateQuantity: (pieceId: number, quantity: number) => void;
  clear: () => void;
  total: () => number;
}
```

### 10.6 Cache & Performance

**Redis/Upstash pour cache:**

```typescript
// utils/cache.ts
import { Redis } from '@upstash/redis';

const redis = Redis.fromEnv();

export async function getCachedProductListing(pgId: number, typeId: number) {
  const key = `listing:${pgId}:${typeId}`;
  const cached = await redis.get(key);
  
  if (cached) return cached;
  
  const data = await fetchFromDatabase(pgId, typeId);
  await redis.setex(key, 3600, data); // 1h TTL
  
  return data;
}
```

**React Query pour client:**

```typescript
// hooks/useProductListing.ts
export function useProductListing(pgId: number, typeId: number, filters: Filters) {
  return useQuery({
    queryKey: ['products', pgId, typeId, filters],
    queryFn: () => fetchProductListing(pgId, typeId, filters),
    staleTime: 5 * 60 * 1000, // 5 min
    cacheTime: 10 * 60 * 1000, // 10 min
  });
}
```

### 10.7 Images (Cloudflare R2/S3)

**Migration images rack:**

```bash
# Copier 2.5M images vers R2
aws s3 sync /var/www/html/rack/ s3://automecanik-images/rack/ \
  --endpoint-url https://xxx.r2.cloudflarestorage.com

# CDN URLs
https://images.automecanik.com/rack/{folder}/{name}.webp
```

**Composant Image:**

```typescript
// components/OptimizedImage.tsx
export function OptimizedImage({ folder, name, alt, width, height }) {
  const baseUrl = process.env.NEXT_PUBLIC_CDN_URL;
  
  return (
    <Image
      src={`${baseUrl}/rack/${folder}/${name}.webp`}
      alt={alt}
      width={width}
      height={height}
      loading="lazy"
      placeholder="blur"
      blurDataURL="/images/loading.gif"
    />
  );
}
```

---

## 11. POINTS D'ATTENTION MIGRATION

### 11.1 Données Critiques

✅ **À conserver absolument:**
- Relations produit-véhicule (PIECES_RELATION_TYPE)
- Prix avec consignes (PIECES_PRICE)
- Références OEM et équipementiers
- Critères techniques spécifiques véhicule
- Structure SEO dynamique

⚠️ **À valider:**
- Intégrité référentielle
- Unicité références produits
- Cohérence prix (HT/TTC/Consigne)
- Images manquantes (PIECE_HAS_IMG vs reality)

### 11.2 Fonctionnalités Complexes

**Filtrage JavaScript:**
- Réécrire en React avec state management
- Alternative: Server-side avec query params

**SEO Dynamique:**
- Variables `#Gamme#`, `#VMarque#`, etc.
- Switch rotatifs (modulo type_id)
- Prévoir système template Supabase

**Cross-Selling:**
- Logique `PIECES_GAMME_CROSS`
- Requêtes complexes à optimiser

### 11.3 Tests Essentiels

```typescript
// tests/products.e2e.spec.ts
describe('Product Listing', () => {
  it('should display products for valid vehicle+gamme', async () => {
    const response = await request(app)
      .get('/api/products/listing')
      .query({ pg_id: 2462, type_id: 16581 });
    
    expect(response.status).toBe(200);
    expect(response.body.products).toHaveLength(gt(0));
  });
  
  it('should return 410 for invalid vehicle', async () => {
    const response = await request(app)
      .get('/api/products/listing')
      .query({ pg_id: 2462, type_id: 99999 });
    
    expect(response.status).toBe(410);
  });
  
  it('should filter by side correctly', async () => {
    const response = await request(app)
      .get('/api/products/listing')
      .query({ pg_id: 2462, type_id: 16581, 'filters[side][]': 'avant' });
    
    expect(response.body.products.every(p => 
      p.side.includes('Avant')
    )).toBe(true);
  });
});
```

---

## 12. CHECKLIST MIGRATION

### Phase 1: Préparation (1-2 semaines)
- [ ] Audit tables MySQL complètes
- [ ] Validation intégrité données
- [ ] Schéma Supabase final
- [ ] Scripts migration données
- [ ] Setup environnement dev

### Phase 2: Backend API (2-3 semaines)
- [ ] Entities TypeORM/Prisma
- [ ] Services métier (products, vehicles, pricing)
- [ ] Controllers REST API
- [ ] Tests unitaires services
- [ ] Tests E2E endpoints
- [ ] Documentation Swagger

### Phase 3: Migration Données (1 semaine)
- [ ] Export MySQL → JSON
- [ ] Import Supabase avec validation
- [ ] Migration images vers R2/S3
- [ ] Vérification comptages (produits, véhicules)
- [ ] Tests requêtes performance

### Phase 4: Frontend (3-4 semaines)
- [ ] Composants UI (ProductCard, Filters, Modal)
- [ ] Pages Next.js (listing, fiche)
- [ ] State management (Zustand/Redux)
- [ ] Intégration API
- [ ] SEO (meta-tags, sitemap)
- [ ] Tests Playwright/Cypress

### Phase 5: Optimisation (1-2 semaines)
- [ ] Cache Redis/Upstash
- [ ] Index Supabase
- [ ] CDN images
- [ ] Lazy loading
- [ ] SSR/ISR Next.js
- [ ] Monitoring performances

### Phase 6: Déploiement (1 semaine)
- [ ] Environnement staging
- [ ] Tests charge
- [ ] Migration DNS
- [ ] Surveillance erreurs
- [ ] Rollback plan

---

## 13. RESSOURCES & CONTACTS

**Fichiers sources:**
- `v7.products.car.gamme.php` - 88 KB
- `v7.products.fiche.php` - 20 KB
- `products.car.gamme.fiche.php` - 19 KB
- `config_v7.model.pg.php` - 2.2 KB
- `v7.products.fiche.call.php` - 1.2 KB
- `products.car.gamme.fiche.call.php` - 1.2 KB

**Documentation connexe:**
- `RAPPORT_EXTRACTION_SEO_BLOG.md` - SEO blog et génération contenu
- `RAPPORT_COMPLET_SEO_TOUTES_PAGES.md` - SEO toutes pages site

**VPS Production:**
- IP: 195.154.82.222
- User: massdocuser
- Path: /var/www/html/
- Database: massdoc_db

---

**FIN DU RAPPORT**

*Document généré le 22 novembre 2025*  
*Analyse complète de la logique métier produits Automecanik*  
*Pour migration vers architecture NestJS/Supabase/Next.js*
