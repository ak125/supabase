# EXTRACTION LOGIQUE COMPLÈTE DONNÉES VÉHICULES - AUTOMECANIK
**Date:** 1er décembre 2025  
**Objectif:** Documentation exhaustive de toutes les données véhicules (marque, modèle, motorisation, code moteur, type mine, etc.)

---

## 1. ARCHITECTURE BASE DE DONNÉES VÉHICULES

### 1.1 Tables Principales

**3 tables hiérarchiques :**

```
AUTO_MARQUE (Constructeur)
    ↓
AUTO_MODELE (Modèle)
    ↓
AUTO_TYPE (Motorisation/Version)
```

**Relations :**
```sql
AUTO_MARQUE.MARQUE_ID ←→ AUTO_MODELE.MODELE_MARQUE_ID
AUTO_MODELE.MODELE_ID ←→ AUTO_TYPE.TYPE_MODELE_ID
```

### 1.2 Tables Complémentaires

**Données techniques supplémentaires :**
- `AUTO_TYPE_MOTOR_CODE` : Codes moteur
- `AUTO_TYPE_MINE` : Types mines
- Tables de compatibilité (selon besoin)

---

## 2. TABLE AUTO_MARQUE (Constructeur)

### 2.1 Structure Table

```sql
CREATE TABLE AUTO_MARQUE (
  MARQUE_ID INT PRIMARY KEY,                -- ID unique marque
  MARQUE_NAME VARCHAR(100),                 -- Nom commercial
  MARQUE_NAME_META VARCHAR(100),            -- Nom SEO meta
  MARQUE_NAME_META_TITLE VARCHAR(100),      -- Titre SEO
  MARQUE_ALIAS VARCHAR(100),                -- Slug URL
  MARQUE_LOGO VARCHAR(255),                 -- Fichier logo
  MARQUE_DISPLAY TINYINT,                   -- Actif (1) ou non (0)
  MARQUE_TOP TINYINT,                       -- Marque populaire homepage
  MARQUE_RELFOLLOW TINYINT,                 -- SEO: follow (1) ou nofollow (0)
  MARQUE_SORT INT                           -- Ordre affichage
);
```

### 2.2 Données Marque Extraites

**Requête type :**
```sql
SELECT 
  MARQUE_ID,
  MARQUE_NAME,                              -- "RENAULT"
  MARQUE_NAME_META,                         -- "Renault"
  MARQUE_NAME_META_TITLE,                   -- "RENAULT"
  MARQUE_ALIAS,                             -- "renault"
  MARQUE_LOGO,                              -- "renault.webp"
  MARQUE_RELFOLLOW,                         -- 1 (follow)
  MARQUE_DISPLAY,                           -- 1 (actif)
  MARQUE_TOP                                -- 1 (homepage)
FROM AUTO_MARQUE
WHERE MARQUE_ID = $marque_id
  AND MARQUE_DISPLAY = 1
```

**Variables PHP générées :**
```php
$marque_id = $_GET["marque_id"];                    // 5
$marque_name_site = $result['MARQUE_NAME'];         // "RENAULT"
$marque_name_meta = $result['MARQUE_NAME_META'];    // "Renault"
$marque_name_meta_title = $result['MARQUE_NAME_META_TITLE'];  // "RENAULT"
$marque_alias = $result['MARQUE_ALIAS'];            // "renault"
$marque_relfollow = $result['MARQUE_RELFOLLOW'];    // 1

// Gestion logo (WebP ou JPG selon browser)
if($isMacVersion == false) {
    $marque_logo = $result['MARQUE_LOGO'];          // "renault.webp"
} else {
    $marque_logo = str_replace(".webp", ".jpg", $result['MARQUE_LOGO']);  // "renault.jpg"
}
$marque_logo_url = $domain . "/upload/constructeurs-automobiles/marques/" . $marque_logo;
```

### 2.3 Exemples Marques

| MARQUE_ID | MARQUE_NAME | MARQUE_ALIAS | MARQUE_TOP | Description |
|-----------|-------------|--------------|------------|-------------|
| 5 | RENAULT | renault | 1 | Constructeur français |
| 4 | PEUGEOT | peugeot | 1 | Constructeur français |
| 22 | AUDI | audi | 1 | Constructeur allemand |
| 24 | BMW | bmw | 1 | Constructeur allemand |
| 45 | CHRYSLER | chrysler | 0 | Constructeur américain |

### 2.4 Usage MARQUE_TOP

**Filtre homepage :**
```sql
SELECT MARQUE_ID, MARQUE_NAME, MARQUE_ALIAS, MARQUE_LOGO
FROM AUTO_MARQUE
WHERE MARQUE_DISPLAY = 1
  AND MARQUE_TOP = 1                        -- ⭐ Marques populaires uniquement
ORDER BY MARQUE_SORT
LIMIT 20
```

**Affichage homepage :**
```html
<div class="popular-brands">
  <h2>Marques populaires</h2>
  <div class="row">
    <div class="col-md-2">
      <a href="/pieces-auto/renault-5.html">
        <img src="/upload/constructeurs-automobiles/marques/renault.webp" alt="RENAULT">
        <p>RENAULT</p>
      </a>
    </div>
    <div class="col-md-2">
      <a href="/pieces-auto/peugeot-4.html">
        <img src="/upload/constructeurs-automobiles/marques/peugeot.webp" alt="PEUGEOT">
        <p>PEUGEOT</p>
      </a>
    </div>
  </div>
</div>
```

---

## 3. TABLE AUTO_MODELE (Modèle Véhicule)

### 3.1 Structure Table

```sql
CREATE TABLE AUTO_MODELE (
  MODELE_ID INT PRIMARY KEY,                -- ID unique modèle
  MODELE_MARQUE_ID INT,                     -- FK → AUTO_MARQUE
  MODELE_NAME VARCHAR(100),                 -- Nom modèle
  MODELE_NAME_META VARCHAR(100),            -- Nom SEO
  MODELE_ALIAS VARCHAR(100),                -- Slug URL
  MODELE_PIC VARCHAR(255),                  -- Image modèle
  MODELE_DISPLAY TINYINT,                   -- Actif
  MODELE_RELFOLLOW TINYINT,                 -- SEO follow
  MODELE_SORT INT                           -- Ordre affichage
);
```

### 3.2 Données Modèle Extraites

**Requête type :**
```sql
SELECT 
  MODELE_ID,
  MODELE_MARQUE_ID,                         -- Lien vers marque
  MODELE_NAME,                              -- "Clio III"
  MODELE_NAME_META,                         -- "Clio 3"
  MODELE_ALIAS,                             -- "clio-iii"
  MODELE_PIC,                               -- "renault-clio-iii.webp"
  MODELE_RELFOLLOW,                         -- 1
  MODELE_DISPLAY                            -- 1
FROM AUTO_MODELE
WHERE MODELE_ID = $modele_id
  AND MODELE_MARQUE_ID = $marque_id
  AND MODELE_DISPLAY = 1
```

**Variables PHP générées :**
```php
$modele_id = $_GET["modele_id"];                    // 5010
$modele_name_site = $result['MODELE_NAME'];         // "Clio III"
$modele_name_meta = $result['MODELE_NAME_META'];    // "Clio 3"
$modele_alias = $result['MODELE_ALIAS'];            // "clio-iii"
$modele_relfollow = $result['MODELE_RELFOLLOW'];    // 1

// Gestion image modèle
if(empty($result['MODELE_PIC'])) {
    $modele_group_pic = $domain . "/upload/constructeurs-automobiles/marques-modeles/no.png";
} else {
    if($isMacVersion == false) {
        $modele_img = $result['MODELE_PIC'];        // "renault-clio-iii.webp"
    } else {
        $modele_img = str_replace(".webp", ".jpg", $result['MODELE_PIC']);
    }
    $modele_group_pic = $domain . "/upload/constructeurs-automobiles/marques-modeles/" . 
                        $marque_alias . "/" . $modele_img;
}
```

### 3.3 Exemples Modèles

| MODELE_ID | MODELE_MARQUE_ID | MODELE_NAME | MODELE_ALIAS | Description |
|-----------|------------------|-------------|--------------|-------------|
| 5010 | 5 | Clio III | clio-iii | RENAULT Clio 3ème génération |
| 5009 | 5 | Mégane II | megane-ii | RENAULT Mégane 2ème génération |
| 4028 | 4 | 206 | 206 | PEUGEOT 206 |
| 22044 | 22 | A4 IV (B8) | a4-iv-b8 | AUDI A4 génération B8 |
| 45031 | 45 | PT CRUISER | pt-cruiser | CHRYSLER PT Cruiser |

### 3.4 Hiérarchie Modèles

**Un modèle appartient à UNE marque :**
```
RENAULT (MARQUE_ID = 5)
  ├── Clio III (MODELE_ID = 5010)
  ├── Mégane II (MODELE_ID = 5009)
  ├── Scénic II (MODELE_ID = 5011)
  └── Kangoo (MODELE_ID = 5012)
```

---

## 4. TABLE AUTO_TYPE (Motorisation/Version)

### 4.1 Structure Table

```sql
CREATE TABLE AUTO_TYPE (
  TYPE_ID INT PRIMARY KEY,                  -- ID unique motorisation
  TYPE_MODELE_ID INT,                       -- FK → AUTO_MODELE
  TYPE_MARQUE_ID INT,                       -- FK → AUTO_MARQUE (redondance)
  
  -- Identification
  TYPE_NAME VARCHAR(100),                   -- Motorisation (ex: "1.5 dCi")
  TYPE_NAME_META VARCHAR(100),              -- Nom SEO
  TYPE_ALIAS VARCHAR(100),                  -- Slug URL (ex: "1-5-dci")
  
  -- Puissance
  TYPE_POWER_PS INT,                        -- Puissance chevaux (ex: 75)
  TYPE_POWER_KW INT,                        -- Puissance kilowatts (ex: 55)
  
  -- Dates production
  TYPE_MONTH_FROM VARCHAR(2),               -- Mois début (ex: "06")
  TYPE_YEAR_FROM VARCHAR(4),                -- Année début (ex: "2005")
  TYPE_MONTH_TO VARCHAR(2),                 -- Mois fin (ex: "12")
  TYPE_YEAR_TO VARCHAR(4),                  -- Année fin (ex: "2012")
  
  -- Caractéristiques techniques
  TYPE_BODY VARCHAR(50),                    -- Carrosserie (ex: "Berline")
  TYPE_FUEL VARCHAR(50),                    -- Carburant (ex: "Diesel")
  TYPE_CYLINDER INT,                        -- Cylindrée cm³ (ex: 1461)
  TYPE_VALVE INT,                           -- Nombre soupapes (ex: 8)
  TYPE_DOORS TINYINT,                       -- Nombre portes (ex: 5)
  
  -- Codes techniques
  TYPE_MOTOR_CODE VARCHAR(100),             -- Code(s) moteur (ex: "K9K 752")
  TYPE_MINE VARCHAR(50),                    -- Type mine
  
  -- Version/Variante
  TYPE_VERSION VARCHAR(100),                -- Version (ex: "Expression")
  TYPE_VARIANT VARCHAR(100),                -- Variante
  TYPE_PHASE TINYINT,                       -- Phase (1, 2, 3)
  
  -- SEO
  TYPE_RELFOLLOW TINYINT,                   -- Follow/nofollow
  TYPE_DISPLAY TINYINT,                     -- Actif
  TYPE_SORT INT                             -- Ordre affichage
);
```

### 4.2 Données Motorisation Extraites

**Requête complète :**
```sql
SELECT 
  TYPE_ID,
  TYPE_NAME,                                -- "1.5 dCi"
  TYPE_NAME_META,                           -- "1.5 dCi 75ch"
  TYPE_ALIAS,                               -- "1-5-dci"
  TYPE_POWER_PS,                            -- 75 (chevaux)
  TYPE_BODY,                                -- "Berline"
  TYPE_FUEL,                                -- "Diesel"
  TYPE_MONTH_FROM,                          -- "06"
  TYPE_YEAR_FROM,                           -- "2005"
  TYPE_MONTH_TO,                            -- "12"
  TYPE_YEAR_TO,                             -- "2012"
  TYPE_RELFOLLOW,                           -- 1
  TYPE_DISPLAY,                             -- 1
  MODELE_NAME,                              -- "Clio III"
  MODELE_NAME_META,                         -- "Clio 3"
  MODELE_ALIAS,                             -- "clio-iii"
  MARQUE_NAME,                              -- "RENAULT"
  MARQUE_NAME_META,                         -- "Renault"
  MARQUE_ALIAS                              -- "renault"
FROM AUTO_TYPE
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
WHERE TYPE_ID = $type_id
  AND TYPE_MODELE_ID = $modele_id
  AND TYPE_MARQUE_ID = $marque_id
  AND TYPE_DISPLAY = 1
  AND MODELE_DISPLAY = 1
  AND MARQUE_DISPLAY = 1
```

**Variables PHP générées :**
```php
$type_id = $_GET["type_id"];                        // 16789
$type_name_site = $result['TYPE_NAME'];             // "1.5 dCi"
$type_name_meta = $result['TYPE_NAME_META'];        // "1.5 dCi 75ch"
$type_alias = $result['TYPE_ALIAS'];                // "1-5-dci"
$type_nbch = $result['TYPE_POWER_PS'];              // 75
$type_carosserie = $result['TYPE_BODY'];            // "Berline"
$type_fuel = $result['TYPE_FUEL'];                  // "Diesel"
$type_relfollow = $result['TYPE_RELFOLLOW'];        // 1

// Dates production
if(empty($result['TYPE_YEAR_TO'])) {
    // Véhicule encore en production
    $type_date = "du " . $result['TYPE_MONTH_FROM'] . "/" . $result['TYPE_YEAR_FROM'];
    // Résultat: "du 06/2005"
} else {
    // Véhicule arrêté
    $type_date = "de " . $result['TYPE_YEAR_FROM'] . " à " . $result['TYPE_YEAR_TO'];
    // Résultat: "de 2005 à 2012"
}
```

### 4.3 Exemples Motorisations

| TYPE_ID | MODELE | TYPE_NAME | TYPE_POWER_PS | TYPE_FUEL | TYPE_YEAR_FROM | TYPE_YEAR_TO |
|---------|--------|-----------|---------------|-----------|----------------|--------------|
| 16789 | Clio III | 1.5 dCi | 75 | Diesel | 2005 | 2012 |
| 16790 | Clio III | 1.5 dCi | 85 | Diesel | 2005 | 2012 |
| 16791 | Clio III | 1.6 | 105 | Essence | 2005 | 2012 |
| 11234 | 206 | 1.4 HDi | 68 | Diesel | 2001 | 2009 |
| 25454 | A4 IV | 2.0 TDI | 143 | Diesel | 2008 | 2015 |

### 4.4 Hiérarchie Complète

**Exemple complet RENAULT Clio III 1.5 dCi :**
```
RENAULT (MARQUE_ID = 5)
  └── Clio III (MODELE_ID = 5010)
      ├── 1.5 dCi 75 ch (TYPE_ID = 16789)
      ├── 1.5 dCi 85 ch (TYPE_ID = 16790)
      ├── 1.5 dCi 105 ch (TYPE_ID = 16791)
      ├── 1.6 16V 105 ch (TYPE_ID = 16792)
      └── 2.0 16V 138 ch (TYPE_ID = 16793)
```

---

## 5. CODES MOTEUR (AUTO_TYPE_MOTOR_CODE)

### 5.1 Structure Table

```sql
CREATE TABLE AUTO_TYPE_MOTOR_CODE (
  TMC_ID INT PRIMARY KEY,                   -- ID unique
  TMC_TYPE_ID INT,                          -- FK → AUTO_TYPE
  TMC_CODE VARCHAR(50),                     -- Code moteur
  TMC_DISPLAY TINYINT                       -- Actif
);
```

**Relation :** Un véhicule peut avoir PLUSIEURS codes moteur.

### 5.2 Extraction Codes Moteur

**Requête :**
```sql
SELECT TMC_CODE
FROM AUTO_TYPE_MOTOR_CODE
WHERE TMC_TYPE_ID = $type_id
  AND TMC_DISPLAY = 1
ORDER BY TMC_ID
```

**Traitement PHP :**
```php
$type_code_moteur = "";
$query_code_moteur = "SELECT TMC_CODE 
                      FROM AUTO_TYPE_MOTOR_CODE 
                      WHERE TMC_TYPE_ID = $type_id";
$request_code_moteur = $conn->query($query_code_moteur);

if ($request_code_moteur->num_rows > 0) {
    $k = 0;
    while($result_code_moteur = $request_code_moteur->fetch_assoc()) {
        if($k == 0) {
            $type_code_moteur = $result_code_moteur['TMC_CODE'];
        } else {
            $type_code_moteur .= ", " . $result_code_moteur['TMC_CODE'];
        }
        $k++;
    }
}
// Résultat: "K9K 752, K9K 764, K9K 768"
```

### 5.3 Exemples Codes Moteur

| TYPE_ID | MODELE | TYPE_NAME | TMC_CODE | Description |
|---------|--------|-----------|----------|-------------|
| 16789 | Clio III | 1.5 dCi | K9K 752 | Code moteur Renault diesel |
| 16789 | Clio III | 1.5 dCi | K9K 764 | Variante même moteur |
| 16790 | Clio III | 1.5 dCi | K9K 766 | Code moteur 85ch |
| 11234 | 206 | 1.4 HDi | DV4TD | Code moteur Peugeot diesel |
| 25454 | A4 IV | 2.0 TDI | CAGA | Code moteur Audi diesel |

### 5.4 Usage Codes Moteur

**Affichage page produit :**
```html
<div class="vehicle-info">
  <h1>Kit d'embrayage pour RENAULT Clio III 1.5 dCi 75 ch</h1>
  <p>
    <strong>Période:</strong> de 2005 à 2012<br>
    <strong>Puissance:</strong> 75 ch / 55 kW<br>
    <strong>Carburant:</strong> Diesel<br>
    <strong>Carrosserie:</strong> Berline<br>
    <strong>Code(s) moteur:</strong> K9K 752, K9K 764, K9K 768
  </p>
</div>
```

**Recherche produits compatibles :**
```sql
-- Recherche par code moteur
SELECT PIECE_ID, PIECE_NAME
FROM PIECES
JOIN PIECES_RELATION_TYPE ON RTP_PIECE_ID = PIECE_ID
JOIN AUTO_TYPE_MOTOR_CODE ON TMC_TYPE_ID = RTP_TYPE_ID
WHERE TMC_CODE = 'K9K 752'
  AND PIECE_DISPLAY = 1
```

---

## 6. TYPE MINE (AUTO_TYPE_MINE)

### 6.1 Structure Table

```sql
CREATE TABLE AUTO_TYPE_MINE (
  TM_ID INT PRIMARY KEY,                    -- ID unique
  TM_TYPE_ID INT,                           -- FK → AUTO_TYPE
  TM_MINE VARCHAR(50),                      -- Type mine
  TM_DISPLAY TINYINT                        -- Actif
);
```

**Type mine :** Identifiant administratif français du véhicule (carte grise).

### 6.2 Extraction Type Mine

**Requête :**
```sql
SELECT TM_MINE
FROM AUTO_TYPE_MINE
WHERE TM_TYPE_ID = $type_id
  AND TM_DISPLAY = 1
ORDER BY TM_ID
```

**Traitement PHP :**
```php
$type_mine = "";
$query_type_mine = "SELECT TM_MINE 
                    FROM AUTO_TYPE_MINE 
                    WHERE TM_TYPE_ID = $type_id";
$request_type_mine = $conn->query($query_type_mine);

if ($request_type_mine->num_rows > 0) {
    $m = 0;
    while($result_type_mine = $request_type_mine->fetch_assoc()) {
        if($m == 0) {
            $type_mine = $result_type_mine['TM_MINE'];
        } else {
            $type_mine .= ", " . $result_type_mine['TM_MINE'];
        }
        $m++;
    }
}
// Résultat: "335AHR, 335AHS, 335AHT"
```

### 6.3 Exemples Type Mine

| TYPE_ID | MODELE | TYPE_NAME | TM_MINE | Description |
|---------|--------|-----------|---------|-------------|
| 16789 | Clio III | 1.5 dCi | 335AHR | Type mine France |
| 16789 | Clio III | 1.5 dCi | 335AHS | Variante |
| 11234 | 206 | 1.4 HDi | 7420AY | Type mine 206 diesel |
| 25454 | A4 IV | 2.0 TDI | 8E0BPW | Type mine Audi A4 |

### 6.4 Importance Type Mine

**Recherche pièces par type mine :**
- Utilisateur entre type mine de sa carte grise
- Système trouve véhicule exact
- Affiche pièces 100% compatibles

**Fonctionnalité recherche :**
```html
<form action="/recherche-type-mine.php">
  <label>Type mine (carte grise) :</label>
  <input type="text" name="mine" placeholder="Ex: 335AHR">
  <button type="submit">Rechercher</button>
</form>
```

```php
// Recherche véhicule par type mine
$mine = $_GET['mine'];
$query = "SELECT TYPE_ID, TYPE_NAME, MODELE_NAME, MARQUE_NAME
          FROM AUTO_TYPE_MINE
          JOIN AUTO_TYPE ON TYPE_ID = TM_TYPE_ID
          JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
          JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
          WHERE TM_MINE = '$mine'
          AND TM_DISPLAY = 1
          AND TYPE_DISPLAY = 1";
```

---

## 7. CARACTÉRISTIQUES TECHNIQUES DÉTAILLÉES

### 7.1 Carrosserie (TYPE_BODY)

**Valeurs possibles :**
- Berline
- Break
- Coupé
- Cabriolet
- SUV / 4x4
- Monospace
- Utilitaire
- Pick-up

**Usage :**
```php
$type_carosserie = $result['TYPE_BODY'];  // "Berline"
```

**Affichage :**
```html
<span class="badge badge-info">Berline</span>
```

### 7.2 Carburant (TYPE_FUEL)

**Valeurs possibles :**
- Diesel
- Essence
- GPL
- Électrique
- Hybride
- Hybride rechargeable
- GNV (Gaz Naturel Véhicule)

**Usage :**
```php
$type_fuel = $result['TYPE_FUEL'];  // "Diesel"
```

**Icône affichage :**
```html
<?php if($type_fuel == "Diesel") { ?>
    <i class="icon-diesel"></i> Diesel
<?php } elseif($type_fuel == "Essence") { ?>
    <i class="icon-essence"></i> Essence
<?php } ?>
```

### 7.3 Cylindrée (TYPE_CYLINDER)

**Valeur :** Cylindrée en cm³

**Exemples :**
- 1461 cm³ → 1.5 L
- 1997 cm³ → 2.0 L
- 2998 cm³ → 3.0 L

**Affichage :**
```php
$cylinder = $result['TYPE_CYLINDER'];  // 1461
$cylinder_liters = round($cylinder / 1000, 1);  // 1.5
echo $cylinder . " cm³ (" . $cylinder_liters . " L)";
```

### 7.4 Nombre de Soupapes (TYPE_VALVE)

**Valeurs courantes :**
- 8 soupapes → 2 par cylindre (4 cylindres)
- 16 soupapes → 4 par cylindre (4 cylindres)
- 24 soupapes → 4 par cylindre (6 cylindres)

**Affichage :**
```php
$valves = $result['TYPE_VALVE'];  // 8
echo $valves . "V";  // "8V"
```

### 7.5 Nombre de Portes (TYPE_DOORS)

**Valeurs possibles :**
- 3 portes
- 5 portes
- 2 portes (coupé)
- 4 portes (berline)

**Affichage :**
```php
$doors = $result['TYPE_DOORS'];  // 5
echo $doors . " portes";
```

### 7.6 Puissance

**Deux unités :**
- **TYPE_POWER_PS** : Chevaux (ch)
- **TYPE_POWER_KW** : Kilowatts (kW)

**Conversion :**
```php
$power_ps = $result['TYPE_POWER_PS'];  // 75
$power_kw = $result['TYPE_POWER_KW'];  // 55

// Si kW manquant, calculer
if(empty($power_kw)) {
    $power_kw = round($power_ps * 0.7355);
}

echo $power_ps . " ch / " . $power_kw . " kW";
// Résultat: "75 ch / 55 kW"
```

---

## 8. VERSION, VARIANTE, PHASE

### 8.1 Version (TYPE_VERSION)

**Définition :** Finition ou niveau d'équipement

**Exemples :**
- Expression
- Dynamique
- GT Line
- Limited
- Sport

**Usage :**
```php
$version = $result['TYPE_VERSION'];  // "Expression"
```

**Affichage nom complet :**
```
RENAULT Clio III 1.5 dCi 75 ch Expression
```

### 8.2 Variante (TYPE_VARIANT)

**Définition :** Variante technique ou commerciale

**Exemples :**
- FAP (Filtre à Particules)
- DPF (Diesel Particulate Filter)
- Start&Stop
- 4x4
- Quattro

**Usage :**
```php
$variant = $result['TYPE_VARIANT'];  // "FAP"
```

**Affichage :**
```
RENAULT Clio III 1.5 dCi 75 ch FAP
```

### 8.3 Phase (TYPE_PHASE)

**Définition :** Phase de commercialisation (restylage)

**Valeurs :**
- 1 = Phase 1 (lancement)
- 2 = Phase 2 (restylage)
- 3 = Phase 3 (2ème restylage, rare)

**Usage :**
```php
$phase = $result['TYPE_PHASE'];  // 2

if($phase == 1) {
    echo "Phase 1";
} elseif($phase == 2) {
    echo "Phase 2 (restylage)";
} elseif($phase == 3) {
    echo "Phase 3";
}
```

**Importance :**
- Phase 2 peut avoir pièces différentes Phase 1
- Exemple : Clio III Phase 1 (2005-2009), Phase 2 (2009-2012)

---

## 9. DATES DE PRODUCTION

### 9.1 Champs Disponibles

```sql
TYPE_MONTH_FROM VARCHAR(2)     -- "06" (juin)
TYPE_YEAR_FROM VARCHAR(4)      -- "2005"
TYPE_MONTH_TO VARCHAR(2)       -- "12" (décembre)
TYPE_YEAR_TO VARCHAR(4)        -- "2012"
```

### 9.2 Logique Affichage

**Cas 1 : Véhicule encore en production**
```php
if(empty($result['TYPE_YEAR_TO'])) {
    $type_date = "du " . $result['TYPE_MONTH_FROM'] . "/" . $result['TYPE_YEAR_FROM'];
}
// Résultat: "du 06/2005"
```

**Cas 2 : Véhicule production arrêtée**
```php
else {
    $type_date = "de " . $result['TYPE_YEAR_FROM'] . " à " . $result['TYPE_YEAR_TO'];
}
// Résultat: "de 2005 à 2012"
```

**Cas 3 : Affichage détaillé avec mois**
```php
$date_debut = $result['TYPE_MONTH_FROM'] . "/" . $result['TYPE_YEAR_FROM'];
$date_fin = $result['TYPE_MONTH_TO'] . "/" . $result['TYPE_YEAR_TO'];

if(!empty($date_fin)) {
    echo "Production: " . $date_debut . " → " . $date_fin;
} else {
    echo "Production: depuis " . $date_debut;
}
// Résultat: "Production: 06/2005 → 12/2012"
```

### 9.3 Filtrage par Année

**Recherche véhicules par année :**
```sql
-- Véhicules produits en 2008
SELECT TYPE_ID, TYPE_NAME, MODELE_NAME, MARQUE_NAME
FROM AUTO_TYPE
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
WHERE TYPE_YEAR_FROM <= '2008'
  AND (TYPE_YEAR_TO >= '2008' OR TYPE_YEAR_TO IS NULL)
  AND TYPE_DISPLAY = 1
```

**Recherche véhicules récents :**
```sql
-- Véhicules < 5 ans
WHERE TYPE_YEAR_FROM >= YEAR(CURDATE()) - 5
```

---

## 10. GÉNÉRATION URL VÉHICULE

### 10.1 Structure URL

**Pattern complet :**
```
/pieces/{gamme_alias}-{pg_id}/{marque_alias}-{marque_id}/{modele_alias}-{modele_id}/{type_alias}-{type_id}.html
```

**Exemple :**
```
/pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html
```

**Décomposition :**
- `kit-d-embrayage-479` : Gamme produit
- `renault-5` : Marque
- `clio-iii-5010` : Modèle
- `1-5-dci-16789` : Motorisation

### 10.2 Génération URL PHP

```php
// Construction URL produit véhicule
$url_gamme = $pg_alias . "-" . $pg_id;
$url_marque = $marque_alias . "-" . $marque_id;
$url_modele = $modele_alias . "-" . $modele_id;
$url_type = $type_alias . "-" . $type_id;

$product_url = "/pieces/" . $url_gamme . "/" . 
               $url_marque . "/" . 
               $url_modele . "/" . 
               $url_type . ".html";

// Résultat: /pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html
```

### 10.3 Breadcrumb Navigation

**Génération fil d'Ariane :**
```html
<nav aria-label="breadcrumb">
  <ol class="breadcrumb">
    <li class="breadcrumb-item">
      <a href="/">Accueil</a>
    </li>
    <li class="breadcrumb-item">
      <a href="/pieces/kit-d-embrayage-479.html">Kit d'embrayage</a>
    </li>
    <li class="breadcrumb-item">
      <a href="/pieces-auto/renault-5.html">RENAULT</a>
    </li>
    <li class="breadcrumb-item">
      <a href="/pieces-auto/renault-5/clio-iii-5010.html">Clio III</a>
    </li>
    <li class="breadcrumb-item active">1.5 dCi 75 ch</li>
  </ol>
</nav>
```

---

## 11. INTÉGRATION AVEC PRODUITS

### 11.1 Table de Relation

**Table :** `PIECES_RELATION_TYPE`

**Lien produit ↔ véhicule :**
```sql
CREATE TABLE PIECES_RELATION_TYPE (
  RTP_ID INT PRIMARY KEY,
  RTP_PIECE_ID INT,                         -- FK → PIECES
  RTP_TYPE_ID INT,                          -- FK → AUTO_TYPE
  RTP_PG_ID INT,                            -- FK → PIECES_GAMME
  RTP_PM_ID INT,                            -- FK → PIECES_MARQUE
  RTP_PSF_ID INT,                           -- FK → PIECES_SIDE_FILTRE
  RTP_DISPLAY TINYINT
);
```

### 11.2 Requête Produits pour Véhicule

```sql
-- Tous produits compatibles avec véhicule
SELECT 
  PIECE_ID,
  PIECE_NAME,
  PIECE_REF,
  PG_NAME,
  PM_NAME
FROM PIECES
JOIN PIECES_RELATION_TYPE ON RTP_PIECE_ID = PIECE_ID
JOIN PIECES_GAMME ON PG_ID = RTP_PG_ID
JOIN PIECES_MARQUE ON PM_ID = RTP_PM_ID
WHERE RTP_TYPE_ID = $type_id                -- ⭐ RENAULT Clio 1.5 dCi
  AND PIECE_DISPLAY = 1
  AND PG_DISPLAY = 1
  AND PM_DISPLAY = 1
ORDER BY PG_NAME, PM_NAME, PIECE_NAME
```

### 11.3 Comptage Produits par Gamme

```sql
-- Nombre produits par gamme pour ce véhicule
SELECT 
  PG_ID,
  PG_NAME,
  COUNT(DISTINCT PIECE_ID) AS NB_PIECES
FROM PIECES_GAMME
JOIN PIECES_RELATION_TYPE ON RTP_PG_ID = PG_ID
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID AND PIECE_DISPLAY = 1
WHERE RTP_TYPE_ID = $type_id
  AND PG_DISPLAY = 1
GROUP BY PG_ID
ORDER BY PG_NAME
```

**Affichage :**
```html
<h2>Pièces pour RENAULT Clio III 1.5 dCi 75 ch</h2>
<ul>
  <li><a href="...">Kit d'embrayage (142 pièces)</a></li>
  <li><a href="...">Plaquette de frein (89 pièces)</a></li>
  <li><a href="...">Disque de frein (67 pièces)</a></li>
  <li><a href="...">Filtre à huile (34 pièces)</a></li>
</ul>
```

---

## 12. SEO ET META DONNÉES

### 12.1 Balises Meta Véhicule

**Titre page :**
```php
$meta_title = "Pièces détachées " . 
              $marque_name_meta . " " . 
              $modele_name_meta . " " . 
              $type_name_meta . " " . 
              $type_nbch . " ch | Automecanik";

// Résultat: "Pièces détachées Renault Clio 3 1.5 dCi 75ch 75 ch | Automecanik"
```

**Description meta :**
```php
$meta_description = "Achetez vos pièces auto pour " . 
                    $marque_name_site . " " . 
                    $modele_name_site . " " . 
                    $type_name_site . " " . 
                    $type_nbch . " ch (" . 
                    $type_date . "). Livraison rapide. Garantie constructeur.";

// Résultat: "Achetez vos pièces auto pour RENAULT Clio III 1.5 dCi 75 ch (de 2005 à 2012). Livraison rapide. Garantie constructeur."
```

### 12.2 Données Structurées (Schema.org)

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Kit d'embrayage pour RENAULT Clio III 1.5 dCi 75 ch",
  "description": "Kit d'embrayage compatible RENAULT Clio III 1.5 dCi 75 ch (2005-2012)",
  "brand": {
    "@type": "Brand",
    "name": "RENAULT"
  },
  "model": {
    "@type": "ProductModel",
    "name": "Clio III",
    "vehicleEngine": {
      "@type": "EngineSpecification",
      "name": "1.5 dCi",
      "enginePower": {
        "@type": "QuantitativeValue",
        "value": "75",
        "unitCode": "BHP"
      },
      "fuelType": "Diesel"
    },
    "vehicleModelDate": "2005-2012"
  }
}
```

### 12.3 Balises Rel Follow/Nofollow

**Logique SEO :**
```php
// Marque populaire → follow
if($marque_relfollow == 1) {
    $rel_marque = "follow";
} else {
    $rel_marque = "nofollow";
}

// Modèle populaire → follow
if($modele_relfollow == 1) {
    $rel_modele = "follow";
} else {
    $rel_modele = "nofollow";
}

// Motorisation → follow si marque et modèle follow
if($type_relfollow == 1) {
    $rel_type = "follow";
} else {
    $rel_type = "nofollow";
}
```

**HTML liens :**
```html
<a href="/pieces-auto/renault-5.html" rel="<?php echo $rel_marque; ?>">RENAULT</a>
<a href="/pieces-auto/renault-5/clio-iii-5010.html" rel="<?php echo $rel_modele; ?>">Clio III</a>
```

---

## 13. EXEMPLES COMPLETS

### 13.1 Page Produit Véhicule Complet

**URL :** `/pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html`

**HTML généré :**
```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <title>Kit d'embrayage Renault Clio 3 1.5 dCi 75ch | Automecanik</title>
  <meta name="description" content="Achetez votre kit d'embrayage pour RENAULT Clio III 1.5 dCi 75 ch (de 2005 à 2012). Large choix d'équipementiers. Livraison rapide.">
</head>
<body>
  <nav aria-label="breadcrumb">
    <ol class="breadcrumb">
      <li><a href="/">Accueil</a></li>
      <li><a href="/pieces/kit-d-embrayage-479.html">Kit d'embrayage</a></li>
      <li><a href="/pieces-auto/renault-5.html">RENAULT</a></li>
      <li><a href="/pieces-auto/renault-5/clio-iii-5010.html">Clio III</a></li>
      <li class="active">1.5 dCi 75 ch</li>
    </ol>
  </nav>
  
  <div class="vehicle-header">
    <img src="/upload/constructeurs-automobiles/marques-modeles/renault/renault-clio-iii.webp" alt="RENAULT Clio III">
    <div class="vehicle-info">
      <h1>Kit d'embrayage pour RENAULT Clio III 1.5 dCi 75 ch</h1>
      <div class="specs">
        <span class="badge">Diesel</span>
        <span class="badge">75 ch / 55 kW</span>
        <span class="badge">Berline</span>
        <span class="badge">5 portes</span>
      </div>
      <p>
        <strong>Période de production:</strong> de 2005 à 2012<br>
        <strong>Code(s) moteur:</strong> K9K 752, K9K 764, K9K 768<br>
        <strong>Type mine:</strong> 335AHR, 335AHS<br>
        <strong>Cylindrée:</strong> 1461 cm³ (1.5 L)<br>
        <strong>Nombre de soupapes:</strong> 8V
      </p>
    </div>
  </div>
  
  <div class="products-list">
    <h2>142 kits d'embrayage disponibles</h2>
    <!-- Liste produits -->
  </div>
</body>
</html>
```

### 13.2 Fiche Véhicule Complète

**URL :** `/pieces-auto/renault-5/clio-iii-5010/1-5-dci-16789.html`

**Affichage toutes gammes compatibles :**
```html
<h1>RENAULT Clio III 1.5 dCi 75 ch (2005-2012)</h1>

<div class="vehicle-specifications">
  <h2>Caractéristiques techniques</h2>
  <table>
    <tr><td>Puissance</td><td>75 ch / 55 kW</td></tr>
    <tr><td>Carburant</td><td>Diesel</td></tr>
    <tr><td>Cylindrée</td><td>1461 cm³</td></tr>
    <tr><td>Soupapes</td><td>8V</td></tr>
    <tr><td>Carrosserie</td><td>Berline 5 portes</td></tr>
    <tr><td>Code moteur</td><td>K9K 752, K9K 764, K9K 768</td></tr>
    <tr><td>Type mine</td><td>335AHR, 335AHS, 335AHT</td></tr>
  </table>
</div>

<div class="parts-categories">
  <h2>Toutes les pièces compatibles</h2>
  <div class="row">
    <div class="col-md-3">
      <a href="/pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html">
        <img src="kit-embrayage.webp">
        <h3>Kit d'embrayage</h3>
        <p>142 pièces</p>
      </a>
    </div>
    <div class="col-md-3">
      <a href="/pieces/plaquette-de-frein-402/renault-5/clio-iii-5010/1-5-dci-16789.html">
        <img src="plaquette.webp">
        <h3>Plaquette de frein</h3>
        <p>89 pièces</p>
      </a>
    </div>
    <!-- ... 46 autres gammes ... -->
  </div>
</div>
```

---

## 14. RECOMMANDATIONS MIGRATION

### 14.1 Structure Base Données

**Conservation tables :**
```
✅ AUTO_MARQUE (essentiell)
✅ AUTO_MODELE (essentiell)
✅ AUTO_TYPE (essentiell)
✅ AUTO_TYPE_MOTOR_CODE (essentiel)
✅ AUTO_TYPE_MINE (essentiel)
```

**Index recommandés :**
```sql
-- AUTO_MARQUE
CREATE INDEX idx_marque_display_top ON AUTO_MARQUE (MARQUE_DISPLAY, MARQUE_TOP);
CREATE INDEX idx_marque_alias ON AUTO_MARQUE (MARQUE_ALIAS);

-- AUTO_MODELE
CREATE INDEX idx_modele_marque_display ON AUTO_MODELE (MODELE_MARQUE_ID, MODELE_DISPLAY);
CREATE INDEX idx_modele_alias ON AUTO_MODELE (MODELE_ALIAS);

-- AUTO_TYPE
CREATE INDEX idx_type_modele_display ON AUTO_TYPE (TYPE_MODELE_ID, TYPE_DISPLAY);
CREATE INDEX idx_type_marque_modele ON AUTO_TYPE (TYPE_MARQUE_ID, TYPE_MODELE_ID);
CREATE INDEX idx_type_year ON AUTO_TYPE (TYPE_YEAR_FROM, TYPE_YEAR_TO);
CREATE INDEX idx_type_alias ON AUTO_TYPE (TYPE_ALIAS);

-- AUTO_TYPE_MOTOR_CODE
CREATE INDEX idx_tmc_type_display ON AUTO_TYPE_MOTOR_CODE (TMC_TYPE_ID, TMC_DISPLAY);
CREATE INDEX idx_tmc_code ON AUTO_TYPE_MOTOR_CODE (TMC_CODE);

-- AUTO_TYPE_MINE
CREATE INDEX idx_tm_type_display ON AUTO_TYPE_MINE (TM_TYPE_ID, TM_DISPLAY);
CREATE INDEX idx_tm_mine ON AUTO_TYPE_MINE (TM_MINE);
```

### 14.2 API NestJS Recommandée

```typescript
// DTO Véhicule Complet
interface VehicleDTO {
  // Marque
  marqueId: number;
  marqueName: string;
  marqueAlias: string;
  marqueLogo: string;
  
  // Modèle
  modeleId: number;
  modeleName: string;
  modeleAlias: string;
  modelePic: string;
  
  // Motorisation
  typeId: number;
  typeName: string;
  typeAlias: string;
  powerPs: number;
  powerKw: number;
  fuel: string;
  body: string;
  
  // Dates
  monthFrom: string;
  yearFrom: string;
  monthTo?: string;
  yearTo?: string;
  dateFormatted: string;
  
  // Codes techniques
  motorCodes: string[];
  typeMines: string[];
  
  // Caractéristiques
  cylinder?: number;
  valves?: number;
  doors?: number;
  version?: string;
  variant?: string;
  phase?: number;
}

// Service Véhicule
@Injectable()
export class VehicleService {
  
  async getVehicleFull(typeId: number): Promise<VehicleDTO> {
    // Récupère toutes données en 1 requête
    const vehicle = await this.prisma.autoType.findUnique({
      where: { TYPE_ID: typeId },
      include: {
        modele: {
          include: {
            marque: true
          }
        },
        motorCodes: true,
        typeMines: true
      }
    });
    
    return this.mapToDTO(vehicle);
  }
  
  async searchByMine(mine: string): Promise<VehicleDTO[]> {
    // Recherche par type mine
    const vehicles = await this.prisma.autoTypeMine.findMany({
      where: { TM_MINE: mine },
      include: {
        type: {
          include: {
            modele: {
              include: { marque: true }
            }
          }
        }
      }
    });
    
    return vehicles.map(v => this.mapToDTO(v.type));
  }
}
```

### 14.3 Cache Stratégie

```typescript
// Cache différencié
const CACHE_CONFIG = {
  'marques': { ttl: 86400, key: 'vehicles:brands' },           // 1 jour
  'modeles': { ttl: 86400, key: 'vehicles:models:{marqueId}' }, // 1 jour
  'types': { ttl: 3600, key: 'vehicles:type:{typeId}' },       // 1 heure
  'search_mine': { ttl: 3600, key: 'vehicles:mine:{mine}' }    // 1 heure
};
```

---

## CONCLUSION

### Données Véhicules Documentées

**3 tables hiérarchiques :**
1. ✅ **AUTO_MARQUE** : Constructeurs (RENAULT, PEUGEOT, etc.)
2. ✅ **AUTO_MODELE** : Modèles (Clio III, 206, etc.)
3. ✅ **AUTO_TYPE** : Motorisations (1.5 dCi 75 ch, etc.)

**2 tables techniques :**
4. ✅ **AUTO_TYPE_MOTOR_CODE** : Codes moteur (K9K 752, etc.)
5. ✅ **AUTO_TYPE_MINE** : Types mines (335AHR, etc.)

**Champs essentiels extraits :**
- ✅ Puissance (ch et kW)
- ✅ Dates production (mois/année début et fin)
- ✅ Carburant (Diesel, Essence, etc.)
- ✅ Carrosserie (Berline, Break, etc.)
- ✅ Cylindrée (cm³)
- ✅ Nombre soupapes
- ✅ Nombre portes
- ✅ Version, variante, phase
- ✅ Codes moteur multiples
- ✅ Types mines multiples

**Conservation obligatoire pour migration ✅**

---

**FIN DE L'EXTRACTION**

*Document généré le 1er décembre 2025*  
*Extraction complète des données véhicules Automecanik*  
*Architecture marque → modèle → motorisation avec codes techniques*
