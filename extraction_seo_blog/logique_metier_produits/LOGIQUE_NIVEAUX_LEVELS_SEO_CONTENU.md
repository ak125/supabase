# EXTRACTION LOGIQUE NIVEAUX (LEVELS) - SEO & CONTENU - AUTOMECANIK
**Date:** 30 novembre 2025  
**Fichiers analysés:** v7.products.gamme.php, v7.constructeurs.type.php, v7.constructeurs.marque.php, index.php  
**Objectif:** Documentation système hiérarchie LEVELS pour pièces, SEO et contenu

---

## 1. CONTEXTE ET ARCHITECTURE

### 1.1 Vue d'Ensemble

**Système de niveaux (LEVELS)** utilisé pour 3 objectifs distincts :

1. **PG_LEVEL** → Importance/popularité gammes produits (affichage, SEO)
2. **CGC_LEVEL** → Priorité affichage motorisations (contenu éditorial)
3. **PCL_LEVEL** → Importance critères techniques (affichage produits)

### 1.2 Hiérarchie Générale

**Principe commun aux 3 LEVELS :**
```
LEVEL 1 = PRIORITÉ HAUTE (Important, populaire, essentiel)
LEVEL 2 = PRIORITÉ MOYENNE (Secondaire, moins populaire)
LEVEL 3 = PRIORITÉ BASSE (Rare, peu demandé, optionnel)
```

**Usage :**
- Filtrage contenu affiché (WHERE clause)
- Tri affichage (ORDER BY)
- Décisions SEO (robots meta tags)
- Priorisation catalogue

---

## 2. PG_LEVEL : NIVEAU GAMME PRODUIT

### 2.1 Table PIECES_GAMME

**Colonne :** `PG_LEVEL`

**Structure supposée :**
```sql
CREATE TABLE PIECES_GAMME (
  PG_ID INT PRIMARY KEY,
  PG_NAME VARCHAR(100),
  PG_ALIAS VARCHAR(100),
  PG_LEVEL INT,              -- 1, 2, ou 3
  PG_DISPLAY TINYINT,
  PG_TOP TINYINT,            -- Produits "TOP" page accueil
  ...
);
```

### 2.2 Signification PG_LEVEL

**PG_LEVEL = 1** → **GAMMES PRINCIPALES**
- Produits les plus demandés
- Volume ventes élevé
- Affichage prioritaire
- SEO indexé
- Exemples : Kit embrayage, Plaquettes de frein, Alternateur, Démarreur

**PG_LEVEL = 2** → **GAMMES SECONDAIRES**
- Produits moyennement demandés
- Volume ventes moyen
- Affichage conditionnel
- SEO selon volume produits
- Exemples : Rotule de direction, Support moteur, Câble frein à main

**PG_LEVEL = 3** → **GAMMES RARES** (si existe)
- Produits peu demandés
- Volume ventes faible
- Affichage limité
- SEO noindex probable
- Exemples : Pièces spécifiques anciens modèles

### 2.3 Usage Page d'Accueil

**Catalogue familles (index.php) :**
```sql
-- Afficher UNIQUEMENT gammes niveau 1
SELECT DISTINCT MF_ID, MF_NAME, MF_DESCRIPTION, MF_PIC 
FROM PIECES_GAMME 
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
JOIN CATALOG_FAMILY ON MF_ID = MC_MF_ID
WHERE PG_DISPLAY = 1 
  AND PG_LEVEL = 1           -- ⭐ UNIQUEMENT niveau 1
  AND MF_DISPLAY = 1
ORDER BY MF_SORT
```

**Résultat :**
- Page d'accueil allégée
- Affiche uniquement produits populaires
- Meilleure conversion

**Gammes niveau 1 par famille :**
```sql
SELECT DISTINCT PG_ID, PG_ALIAS, PG_NAME, PG_NAME_URL, PG_NAME_META, PG_PIC, PG_IMG
FROM PIECES_GAMME 
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
WHERE PG_DISPLAY = 1 
  AND PG_LEVEL = 1           -- ⭐ UNIQUEMENT niveau 1
  AND MC_MF_ID = $mf_id
ORDER BY MC_SORT
```

**Blocs "TOP" (carousel homepage) :**
```sql
SELECT PG_ID, PG_ALIAS, PG_NAME, PG_NAME_META, PG_PIC, 
       SG_TITLE, SG_DESCRIP, BA_PREVIEW 
FROM PIECES_GAMME 
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID 
JOIN __SEO_GAMME ON SG_PG_ID = PG_ID 
JOIN __BLOG_ADVICE ON BA_PG_ID = PG_ID
WHERE PG_DISPLAY = 1 
  AND PG_LEVEL = 1           -- ⭐ Niveau 1 requis
  AND PG_TOP = 1             -- + flag TOP
ORDER BY MC_MF_ID, MC_SORT
```

**Combinaison PG_LEVEL + PG_TOP :**
- `PG_LEVEL = 1` : Gamme importante
- `PG_TOP = 1` : Mise en avant spéciale
- Produits stratégiques (marge, volume, saisonnalité)

### 2.4 Usage Pages Véhicule

**Page type véhicule (v7.constructeurs.type.php) :**

**Filtrage catalogue :**
```sql
SELECT DISTINCT PG_ID, PG_ALIAS, PG_NAME, PG_NAME_URL, PG_NAME_META, PG_PIC, PG_IMG
FROM PIECES_RELATION_TYPE
JOIN PIECES ON PIECE_ID = RTP_PIECE_ID AND PIECE_PG_ID = RTP_PG_ID
JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
WHERE RTP_TYPE_ID = $type_id 
  AND PIECE_DISPLAY = 1 
  AND PG_DISPLAY = 1 
  AND PG_LEVEL IN (1,2)      -- ⭐ Niveaux 1 ET 2
  AND MC_MF_ID = $mf_id
ORDER BY MC_SORT
```

**Décisions SEO (robots meta) :**
```php
// Compter familles disponibles (niveau 1 et 2 uniquement)
$query_count_family = "SELECT DISTINCT MC_MF_ID 
  FROM PIECES_RELATION_TYPE
  JOIN PIECES ON PIECE_ID = RTP_PIECE_ID AND PIECE_DISPLAY = 1
  JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID 
    AND PG_DISPLAY = 1 
    AND PIECES_GAMME.PG_LEVEL IN (1,2)    -- ⭐ Critère SEO
  JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
  WHERE RTP_TYPE_ID = $type_id";

$request_count_family = $conn->query($query_count_family);

if ($request_count_family->num_rows < 3) {
    $pageRobots = "noindex, nofollow";  // ❌ Pas assez de contenu
    $relfollow = 0;
} else {
    // Vérifier nombre gammes
    $query_count_gamme = "SELECT DISTINCT PG_ID 
      FROM PIECES_RELATION_TYPE
      JOIN PIECES ON PIECE_ID = RTP_PIECE_ID AND PIECE_DISPLAY = 1
      JOIN PIECES_GAMME ON PG_ID = PIECE_PG_ID 
        AND PG_DISPLAY = 1 
        AND PIECES_GAMME.PG_LEVEL IN (1,2)  -- ⭐ Critère SEO
      WHERE RTP_TYPE_ID = $type_id";
    
    $request_count_gamme = $conn->query($query_count_gamme);
    
    if ($request_count_gamme->num_rows < 5) {
        $pageRobots = "noindex, nofollow";  // ❌ Pas assez de gammes
        $relfollow = 0;
    } else {
        $pageRobots = "index, follow";      // ✅ Page valide SEO
        $relfollow = 1;
    }
}
```

**Règles SEO :**
- **< 3 familles** (niveau 1-2) → `noindex, nofollow`
- **< 5 gammes** (niveau 1-2) → `noindex, nofollow`
- **≥ 5 gammes + ≥ 3 familles** → `index, follow`

**Justification :**
- Évite pages pauvres en contenu
- Concentre crawl budget sur pages riches
- Améliore qualité index Google
- Réduit duplicate content (véhicules avec peu de pièces)

### 2.5 Exemple Concret PG_LEVEL

**Véhicule : AUDI A4 2.0 TDI**

**Gammes PG_LEVEL = 1 disponibles (15 gammes) :**
```
- Kit embrayage
- Plaquettes de frein
- Disques de frein
- Alternateur
- Démarreur
- Amortisseur
- Rotule de suspension
- Filtre à huile
- Filtre à air
- Courroie distribution
- Pompe à eau
- Thermostat
- Triangle de suspension
- Bras de suspension
- Cardan
```

**Gammes PG_LEVEL = 2 disponibles (8 gammes) :**
```
- Support moteur
- Câble frein à main
- Rotule de direction
- Biellette de barre stabilisatrice
- Capteur ABS
- Contacteur de feu stop
- Vase d'expansion
- Durite de refroidissement
```

**Total niveaux 1+2 : 23 gammes**
**Familles représentées : 6 familles**

**Décision SEO :**
- ✅ 23 gammes > 5 → OK
- ✅ 6 familles > 3 → OK
- **Résultat : `index, follow`**

**Véhicule : DACIA SANDERO 1.2 (ancien modèle)**

**Gammes PG_LEVEL = 1 disponibles (3 gammes) :**
```
- Plaquettes de frein
- Filtre à huile
- Filtre à air
```

**Gammes PG_LEVEL = 2 disponibles (1 gamme) :**
```
- Balai d'essuie-glace
```

**Total niveaux 1+2 : 4 gammes**
**Familles représentées : 2 familles**

**Décision SEO :**
- ❌ 4 gammes < 5 → NOK
- ❌ 2 familles < 3 → NOK
- **Résultat : `noindex, nofollow`**

---

## 3. CGC_LEVEL : NIVEAU MOTORISATION/CONTENU

### 3.1 Table __CROSS_GAMME_CAR_NEW

**Colonne :** `CGC_LEVEL`

**Structure :**
```sql
CREATE TABLE __CROSS_GAMME_CAR_NEW (
  CGC_ID INT PRIMARY KEY,
  CGC_PG_ID INT,             -- ID gamme produit
  CGC_TYPE_ID INT,           -- ID véhicule
  CGC_MARQUE_ID INT,         -- ID marque (optionnel)
  CGC_LEVEL INT,             -- 1, 2, ou 3
  CGC_DATE_ADD DATETIME,
  ...
);
```

**Rôle :** Définit priorité affichage véhicules/motorisations dans contenu éditorial

### 3.2 Signification CGC_LEVEL

**CGC_LEVEL = 1** → **VÉHICULES PRIORITAIRES**
- Motorisations les plus consultées
- Volume recherches élevé
- Affichage carousel "Les plus consultées"
- Contenu éditorial premium
- Exemples : AUDI A4 2.0 TDI, RENAULT CLIO 1.5 DCI, BMW 320d

**CGC_LEVEL = 2** → **VÉHICULES SECONDAIRES**
- Motorisations moyennement consultées
- Volume recherches moyen
- Affichage listes complémentaires
- Contenu éditorial standard
- Exemples : AUDI A4 1.8 TFSI, RENAULT CLIO 1.2, BMW 318i

**CGC_LEVEL = 3** → **VÉHICULES CATALOGUE**
- Toutes motorisations restantes
- Volume recherches faible
- Affichage "Catalogue complet"
- Pas de contenu éditorial spécifique
- Exemples : Anciennes motorisations, versions rares

### 3.3 Usage Page Gamme (Carousel)

**Page gamme produit (v7.products.gamme.php) :**

**Section "Les motorisations les plus consultées" :**
```sql
SELECT DISTINCT 
  CGC_TYPE_ID, 
  TYPE_ALIAS, TYPE_NAME, TYPE_POWER_PS, 
  TYPE_MONTH_FROM, TYPE_YEAR_FROM, TYPE_YEAR_TO, 
  MODELE_ID, MODELE_ALIAS, MODELE_NAME, MODELE_PIC, 
  MARQUE_ID, MARQUE_ALIAS, MARQUE_NAME, MARQUE_NAME_META    
FROM __CROSS_GAMME_CAR_NEW 
JOIN AUTO_TYPE ON TYPE_ID = CGC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
WHERE CGC_PG_ID = $pg_id 
  AND TYPE_DISPLAY = 1 
  AND MODELE_DISPLAY = 1 
  AND MARQUE_DISPLAY = 1
  AND CGC_LEVEL = 1          -- ⭐ UNIQUEMENT niveau 1
GROUP BY TYPE_MODELE_ID 
ORDER BY CGC_ID, MODELE_NAME, TYPE_NAME
```

**Résultat :**
- Affiche véhicules les PLUS populaires pour cette gamme
- Carousel visuel attrayant
- Améliore engagement utilisateur
- Facilite navigation vers produits pertinents

**Exemple pour "Kit embrayage" (PG_ID = 479) :**
```
Motorisations CGC_LEVEL = 1 affichées :
- RENAULT CLIO II 1.5 DCI 65 ch
- PEUGEOT 206 1.4 HDI 68 ch
- CITROËN C3 1.4 HDI 68 ch
- FORD FIESTA 1.4 TDCI 68 ch
- VOLKSWAGEN GOLF IV 1.9 TDI 90 ch
- AUDI A3 1.9 TDI 105 ch
- BMW SÉRIE 3 (E90) 320d 163 ch
- MERCEDES CLASSE C (W204) 220 CDI 170 ch
```

### 3.4 Usage Page Marque

**Page marque constructeur (v7.constructeurs.marque.php) :**

**Section "Véhicules de la marque" :**
```sql
SELECT DISTINCT 
  CGC_TYPE_ID, 
  TYPE_ALIAS, TYPE_NAME, TYPE_POWER_PS, 
  TYPE_MONTH_FROM, TYPE_YEAR_FROM, TYPE_YEAR_TO, 
  MODELE_ID, MODELE_ALIAS, MODELE_NAME, MODELE_PIC, 
  MARQUE_ID, MARQUE_ALIAS, MARQUE_NAME, MARQUE_NAME_META, MARQUE_NAME_META_TITLE   
FROM __CROSS_GAMME_CAR_NEW 
JOIN AUTO_TYPE ON TYPE_ID = CGC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MODELE_GROUP ON MDG_ID = MODELE_MDG_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MDG_MARQUE_ID
WHERE CGC_MARQUE_ID = $marque_id 
  AND TYPE_DISPLAY = 1 
  AND MODELE_DISPLAY = 1 
  AND MDG_DISPLAY = 1 
  AND MARQUE_DISPLAY = 1 
  AND CGC_LEVEL = 2          -- ⭐ Niveau 2 pour page marque
GROUP BY TYPE_MODELE_ID 
ORDER BY CGC_ID, MODELE_NAME, TYPE_NAME
```

**Différence niveau 2 vs 1 :**
- **Niveau 1** : Très populaires (carousel gamme)
- **Niveau 2** : Populaires + moyens (liste marque complète)

**Exemple pour RENAULT :**
```
Véhicules CGC_LEVEL = 2 affichés :
- RENAULT CLIO II (tous niveaux 1 + 2)
- RENAULT CLIO III (tous niveaux 1 + 2)
- RENAULT MÉGANE II (tous niveaux 1 + 2)
- RENAULT MÉGANE III (tous niveaux 1 + 2)
- RENAULT SCÉNIC II (niveaux 2)
- RENAULT KANGOO (niveaux 2)
- RENAULT LAGUNA II (niveaux 2)
...
```

### 3.5 Usage Page Type Véhicule

**Page type véhicule (v7.constructeurs.type.php) :**

**Section "CATALOGUE PIÈCES AUTO [MARQUE] LES PLUS vendus" :**
```sql
SELECT DISTINCT 
  CGC_PG_ID, 
  PG_ALIAS, PG_NAME, PG_NAME_META, PG_PIC, PG_IMG 
FROM __CROSS_GAMME_CAR_NEW 
JOIN AUTO_TYPE ON TYPE_ID = CGC_TYPE_ID
JOIN AUTO_MODELE ON MODELE_ID = TYPE_MODELE_ID
JOIN AUTO_MARQUE ON MARQUE_ID = MODELE_MARQUE_ID
JOIN PIECES_GAMME ON PG_ID = CGC_PG_ID
JOIN CATALOG_GAMME ON MC_PG_ID = PG_ID
WHERE CGC_TYPE_ID = $type_id 
  AND PG_DISPLAY = 1 
  AND PG_LEVEL IN (1,2)      -- Gammes importantes
  AND TYPE_DISPLAY = 1 
  AND MODELE_DISPLAY = 1 
  AND MARQUE_DISPLAY = 1 
  AND CGC_LEVEL = 3          -- ⭐ Niveau 3 = Catalogue complet
ORDER BY MC_MF_ID, MC_SORT 
LIMIT 48
```

**Logique niveau 3 :**
- Affiche TOUTES gammes disponibles pour véhicule
- Pas seulement les plus populaires
- Catalogue exhaustif
- Limité à 48 résultats (performance)

**Combinaison filtres :**
- `PG_LEVEL IN (1,2)` : Gammes importantes uniquement
- `CGC_LEVEL = 3` : Tous véhicules compatibles

**Résultat :** Gammes populaires × Tous véhicules

### 3.6 Hiérarchie Affichage CGC_LEVEL

**Résumé usage par contexte :**

| Contexte                          | CGC_LEVEL | Objectif                          |
|-----------------------------------|-----------|-----------------------------------|
| Carousel gamme "Plus consultées"  | 1         | Véhicules ultra-populaires        |
| Page marque "Véhicules marque"    | 2         | Véhicules populaires + moyens     |
| Page véhicule "Catalogue complet" | 3         | Toutes gammes compatibles         |

**Principe cascade :**
```
CGC_LEVEL = 1 ⊂ CGC_LEVEL = 2 ⊂ CGC_LEVEL = 3

Niveau 1 : Top 10-15 motorisations par gamme
Niveau 2 : Niveau 1 + 20-30 motorisations supplémentaires
Niveau 3 : Niveau 1 + 2 + Toutes autres motorisations
```

---

## 4. PCL_LEVEL : NIVEAU CRITÈRE TECHNIQUE

### 4.1 Table PIECES_CRITERIA_LINK

**Colonne :** `PCL_LEVEL`

**Structure :**
```sql
CREATE TABLE PIECES_CRITERIA_LINK (
  PCL_CRI_ID INT,
  PCL_PG_PID INT,
  PCL_CRI_CRITERIA VARCHAR(100),
  PCL_CRI_UNIT VARCHAR(20),
  PCL_LEVEL INT,             -- 1, 2, ou 3+
  PCL_SORT INT,
  PCL_DISPLAY TINYINT
);
```

**Rôle :** Définit importance critères techniques affichés par produit

### 4.2 Signification PCL_LEVEL

**PCL_LEVEL = 1** → **CRITÈRES ESSENTIELS**
- Informations critiques pour choix produit
- Affichage prioritaire
- Exemples : Ampérage, Tension, Dimensions principales, Puissance

**PCL_LEVEL = 2** → **CRITÈRES SECONDAIRES**
- Informations complémentaires utiles
- Affichage conditionnel
- Exemples : Type fixation, Sens rotation, Couleur, Poids

**PCL_LEVEL = 3+** → **CRITÈRES OPTIONNELS**
- Détails techniques avancés
- Affichage fiche détaillée uniquement
- Exemples : Référence fabricant interne, Code EAN, Détails montage

### 4.3 Usage Listing Produits

**Versions anciennes (products.car.gamme.php, v7...19-10-2021.php) :**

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
  ON PCL_CRI_ID = PC_CRI_ID AND PCL_PG_PID = PC_PG_PID
WHERE PC_PIECE_ID = $piece_id 
  AND PCL_DISPLAY = 1 
  AND PCL_LEVEL IN (1,2)     -- ⭐ UNIQUEMENT niveaux 1 et 2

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
  ON PCL_CRI_ID = RCP_CRI_ID AND PCL_PG_PID = RCP_PG_PID
WHERE RCP_TYPE_ID = $type_id 
  AND RCP_PIECE_ID = $piece_id 
  AND PCL_DISPLAY = 1 
  AND PCL_LEVEL IN (1,2)     -- ⭐ UNIQUEMENT niveaux 1 et 2

ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA 
LIMIT 3                      -- Maximum 3 critères affichés
```

**Filtrage double :**
1. `PCL_LEVEL IN (1,2)` → Exclut critères optionnels (niveau 3+)
2. `LIMIT 3` → Limite affichage aux 3 critères les plus importants

**Tri :**
1. `PCL_LEVEL` → Niveau 1 avant niveau 2
2. `PCL_SORT` → Ordre manuel défini
3. `PCL_CRI_CRITERIA` → Ordre alphabétique

**Version actuelle v7 :**
- Code **COMMENTÉ** (performance)
- Critères techniques non affichés listing
- Visibles uniquement fiche détaillée (modal)

**Version v8 :**
- Critères inclus dans array centralisé
- Filtrage PHP `PCL_LEVEL IN (1,2)` + limite 3
- Performance optimale

### 4.4 Usage Fiche Détaillée

**Fiche produit complète (v7.products.fiche.php) :**

```sql
-- Si véhicule spécifié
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
-- ⭐ PAS de filtre PCL_LEVEL → Tous niveaux affichés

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
-- ⭐ PAS de filtre PCL_LEVEL → Tous niveaux affichés

ORDER BY PCL_LEVEL, PCL_SORT, PCL_CRI_CRITERIA
-- ⭐ PAS de LIMIT → Tous critères affichés
```

**Différence listing vs fiche détaillée :**

| Contexte          | Filtrage PCL_LEVEL | Limite | Critères affichés      |
|-------------------|--------------------|--------|------------------------|
| Listing produits  | IN (1,2)           | 3      | 3 critères essentiels  |
| Fiche détaillée   | Aucun              | Aucune | Tous critères (5-15)   |

### 4.5 Exemple Concret PCL_LEVEL

**Produit : Alternateur BOSCH 0986082100**

**Critères PCL_LEVEL = 1 (essentiels) :**
```
- Ampérage (A) : 120 A
- Tension (V) : 12 V
- Poulie - Ø (mm) : 54 mm
```

**Critères PCL_LEVEL = 2 (secondaires) :**
```
- Type de fixation : PAD
- Avec régulateur : Oui
- Direction : Sens horaire
- Nombre de gorges : 6
```

**Critères PCL_LEVEL = 3 (optionnels) :**
```
- Type de montage : 3 trous
- Poids (kg) : 4.2 kg
- Référence fabricant : 0 986 082 100
- Code EAN : 4047023153757
```

**Affichage listing (LIMIT 3, LEVEL 1-2) :**
```
Ampérage (A) : 120 A
Tension (V) : 12 V
Poulie - Ø (mm) : 54 mm
```

**Affichage fiche détaillée (tous niveaux) :**
```
Ampérage (A) : 120 A
Tension (V) : 12 V
Poulie - Ø (mm) : 54 mm
Type de fixation : PAD
Avec régulateur : Oui
Direction : Sens horaire
Nombre de gorges : 6
Type de montage : 3 trous
Poids (kg) : 4.2 kg
Référence fabricant : 0 986 082 100
Code EAN : 4047023153757
```

---

## 5. INTERACTIONS ENTRE LEVELS

### 5.1 Combinaisons Fréquentes

**Page type véhicule + catalogue :**
```sql
WHERE RTP_TYPE_ID = $type_id 
  AND PG_DISPLAY = 1 
  AND PG_LEVEL IN (1,2)      -- ⭐ Gammes importantes
  AND CGC_LEVEL = 3          -- ⭐ Toutes motorisations
```

**Logique :** 
- Afficher gammes populaires (`PG_LEVEL`)
- Pour toutes motorisations compatibles (`CGC_LEVEL = 3`)

**Page gamme + motorisations consultées :**
```sql
WHERE CGC_PG_ID = $pg_id 
  AND CGC_LEVEL = 1          -- ⭐ Motorisations ultra-populaires
```

**Ensuite listing produits (si activé) :**
```sql
WHERE PC_PIECE_ID = $piece_id 
  AND PCL_LEVEL IN (1,2)     -- ⭐ Critères essentiels
  LIMIT 3
```

**Logique :**
- Afficher véhicules populaires (`CGC_LEVEL = 1`)
- Avec critères techniques essentiels (`PCL_LEVEL = 1-2`)

### 5.2 Décisions SEO Multi-Niveaux

**Algorithme indexation page véhicule :**

```php
// Étape 1 : Compter familles (PG_LEVEL 1-2)
$nb_families = count_families_with_pg_level_1_2($type_id);

if ($nb_families < 3) {
    $seo = "noindex";  // ❌ Pas assez de familles
} else {
    // Étape 2 : Compter gammes (PG_LEVEL 1-2)
    $nb_gammes = count_gammes_with_pg_level_1_2($type_id);
    
    if ($nb_gammes < 5) {
        $seo = "noindex";  // ❌ Pas assez de gammes
    } else {
        $seo = "index";    // ✅ Page valide SEO
    }
}
```

**Critères cumulatifs :**
- Familles × Gammes niveau 1-2
- Si insuffisant → noindex
- Protège index Google pages pauvres

### 5.3 Priorité Affichage Cascade

**Homepage → Type véhicule → Gamme produit :**

1. **Homepage** : 
   - `PG_LEVEL = 1` uniquement
   - Familles principales

2. **Type véhicule** :
   - `PG_LEVEL IN (1,2)` avec `CGC_LEVEL = 3`
   - Gammes importantes × Tous véhicules

3. **Gamme produit** :
   - `CGC_LEVEL = 1` uniquement
   - Véhicules ultra-populaires

4. **Listing produits** :
   - `PCL_LEVEL IN (1,2)` LIMIT 3
   - Critères essentiels

**Principe entonnoir :**
```
Large (Homepage)
  ↓
Moyen (Page véhicule)
  ↓
Spécifique (Page gamme)
  ↓
Détaillé (Fiche produit)
```

---

## 6. GESTION ET MAINTENANCE LEVELS

### 6.1 Attribution PG_LEVEL

**Critères décision :**
- Volume ventes 12 derniers mois
- Nombre recherches site
- Marge commerciale
- Stratégie marketing
- Saisonnalité

**Processus :**
```sql
-- Analyser volumes
SELECT PG_ID, PG_NAME, 
       COUNT(DISTINCT RTP_TYPE_ID) AS NB_VEHICLES,
       SUM(ORDER_QUANTITY) AS TOTAL_SALES
FROM PIECES_GAMME
LEFT JOIN PIECES_RELATION_TYPE ON RTP_PG_ID = PG_ID
LEFT JOIN ORDERS_ITEMS ON OI_PIECE_ID = RTP_PIECE_ID
WHERE ORDER_DATE >= DATE_SUB(NOW(), INTERVAL 12 MONTH)
GROUP BY PG_ID
ORDER BY TOTAL_SALES DESC;

-- Attribuer niveaux
UPDATE PIECES_GAMME 
SET PG_LEVEL = 1 
WHERE PG_ID IN (/* Top 50 gammes */);

UPDATE PIECES_GAMME 
SET PG_LEVEL = 2 
WHERE PG_ID IN (/* Gammes 51-150 */);

UPDATE PIECES_GAMME 
SET PG_LEVEL = 3 
WHERE PG_LEVEL IS NULL OR PG_LEVEL > 2;
```

### 6.2 Attribution CGC_LEVEL

**Critères décision :**
- Volume recherches véhicule × gamme
- Compatibilité produits (nombre références)
- Popularité véhicule marché
- Pages vues historique

**Processus :**
```sql
-- Analyser popularité par gamme
SELECT CGC_PG_ID, CGC_TYPE_ID,
       COUNT(DISTINCT PAGE_VIEW_ID) AS NB_VIEWS,
       COUNT(DISTINCT RTP_PIECE_ID) AS NB_PRODUCTS
FROM __CROSS_GAMME_CAR_NEW
LEFT JOIN PAGE_VIEWS ON PV_TYPE_ID = CGC_TYPE_ID 
  AND PV_PG_ID = CGC_PG_ID
LEFT JOIN PIECES_RELATION_TYPE ON RTP_TYPE_ID = CGC_TYPE_ID 
  AND RTP_PG_ID = CGC_PG_ID
WHERE PV_DATE >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
GROUP BY CGC_PG_ID, CGC_TYPE_ID
ORDER BY CGC_PG_ID, NB_VIEWS DESC;

-- Attribuer niveaux par gamme
UPDATE __CROSS_GAMME_CAR_NEW 
SET CGC_LEVEL = 1 
WHERE (CGC_PG_ID, CGC_TYPE_ID) IN (
  /* Top 10-15 véhicules par gamme */
);

UPDATE __CROSS_GAMME_CAR_NEW 
SET CGC_LEVEL = 2 
WHERE (CGC_PG_ID, CGC_TYPE_ID) IN (
  /* Véhicules 16-50 par gamme */
);

UPDATE __CROSS_GAMME_CAR_NEW 
SET CGC_LEVEL = 3 
WHERE CGC_LEVEL IS NULL OR CGC_LEVEL > 2;
```

### 6.3 Attribution PCL_LEVEL

**Critères décision :**
- Importance technique critère
- Nécessité pour compatibilité
- Fréquence consultation
- Standard métier

**Processus manuel :**
```sql
-- Définir critères essentiels par gamme
-- Exemple : Alternateurs
INSERT INTO PIECES_CRITERIA_LINK 
(PCL_CRI_ID, PCL_PG_PID, PCL_CRI_CRITERIA, PCL_CRI_UNIT, PCL_LEVEL, PCL_SORT, PCL_DISPLAY)
VALUES
(1, 398, 'Ampérage (A)', 'A', 1, 1, 1),         -- Essentiel
(2, 398, 'Tension (V)', 'V', 1, 2, 1),          -- Essentiel
(3, 398, 'Poulie - Ø (mm)', 'mm', 1, 3, 1),     -- Essentiel
(4, 398, 'Type de fixation', '', 2, 4, 1),      -- Secondaire
(5, 398, 'Avec régulateur', '', 2, 5, 1),       -- Secondaire
(6, 398, 'Direction', '', 2, 6, 1),             -- Secondaire
(7, 398, 'Nombre de gorges', '', 2, 7, 1),      -- Secondaire
(8, 398, 'Type de montage', '', 3, 8, 1),       -- Optionnel
(9, 398, 'Poids (kg)', 'kg', 3, 9, 1);          -- Optionnel
```

### 6.4 Maintenance Régulière

**Fréquence recommandée :**
- **PG_LEVEL** : Trimestiel (saisons, tendances)
- **CGC_LEVEL** : Semestriel (évolution parc auto)
- **PCL_LEVEL** : Annuel (standards stables)

**Alertes automatiques :**
```sql
-- Gammes à réévaluer (volume changé significativement)
SELECT PG_ID, PG_NAME, PG_LEVEL,
       CURRENT_SALES,
       PREVIOUS_SALES,
       (CURRENT_SALES - PREVIOUS_SALES) / PREVIOUS_SALES * 100 AS VARIATION_PCT
FROM (
  SELECT PG_ID, PG_NAME, PG_LEVEL,
         SUM(CASE WHEN ORDER_DATE >= DATE_SUB(NOW(), INTERVAL 3 MONTH) 
             THEN OI_QUANTITY ELSE 0 END) AS CURRENT_SALES,
         SUM(CASE WHEN ORDER_DATE BETWEEN DATE_SUB(NOW(), INTERVAL 6 MONTH) 
                  AND DATE_SUB(NOW(), INTERVAL 3 MONTH) 
             THEN OI_QUANTITY ELSE 0 END) AS PREVIOUS_SALES
  FROM PIECES_GAMME
  LEFT JOIN PIECES ON PIECE_PG_ID = PG_ID
  LEFT JOIN ORDERS_ITEMS ON OI_PIECE_ID = PIECE_ID
  GROUP BY PG_ID
) AS stats
WHERE ABS((CURRENT_SALES - PREVIOUS_SALES) / PREVIOUS_SALES) > 0.5
ORDER BY VARIATION_PCT DESC;
```

---

## 7. IMPACTS MIGRATION SUPABASE/NESTJS

### 7.1 Tables à Migrer

**PIECES_GAMME :**
```sql
CREATE TABLE pieces_gamme (
  pg_id SERIAL PRIMARY KEY,
  pg_name VARCHAR(100),
  pg_alias VARCHAR(100),
  pg_level INTEGER NOT NULL DEFAULT 2,  -- 1, 2, ou 3
  pg_display BOOLEAN DEFAULT true,
  pg_top BOOLEAN DEFAULT false,
  ...
);

CREATE INDEX idx_pg_level_display ON pieces_gamme(pg_level, pg_display);
```

**__CROSS_GAMME_CAR_NEW :**
```sql
CREATE TABLE cross_gamme_car (
  cgc_id SERIAL PRIMARY KEY,
  cgc_pg_id INTEGER REFERENCES pieces_gamme(pg_id),
  cgc_type_id INTEGER REFERENCES auto_type(type_id),
  cgc_marque_id INTEGER REFERENCES auto_marque(marque_id),
  cgc_level INTEGER NOT NULL DEFAULT 3,  -- 1, 2, ou 3
  cgc_date_add TIMESTAMP DEFAULT NOW(),
  ...
);

CREATE INDEX idx_cgc_pg_level ON cross_gamme_car(cgc_pg_id, cgc_level);
CREATE INDEX idx_cgc_type_level ON cross_gamme_car(cgc_type_id, cgc_level);
CREATE INDEX idx_cgc_marque_level ON cross_gamme_car(cgc_marque_id, cgc_level);
```

**PIECES_CRITERIA_LINK :**
```sql
CREATE TABLE pieces_criteria_link (
  pcl_cri_id INTEGER,
  pcl_pg_pid INTEGER REFERENCES pieces_gamme(pg_id),
  pcl_cri_criteria VARCHAR(100),
  pcl_cri_unit VARCHAR(20),
  pcl_level INTEGER NOT NULL DEFAULT 2,  -- 1, 2, 3+
  pcl_sort INTEGER DEFAULT 0,
  pcl_display BOOLEAN DEFAULT true,
  PRIMARY KEY (pcl_cri_id, pcl_pg_pid)
);

CREATE INDEX idx_pcl_level_display ON pieces_criteria_link(pcl_level, pcl_display);
```

### 7.2 Services NestJS

**GammeService - Filtrage PG_LEVEL :**
```typescript
@Injectable()
export class GammeService {
  
  // Homepage : Uniquement niveau 1
  async getHomepageGammes(): Promise<Gamme[]> {
    return this.prisma.pieces_gamme.findMany({
      where: {
        pg_display: true,
        pg_level: 1,  // Uniquement niveau 1
      },
      orderBy: [
        { catalog_gamme: { mc_sort: 'asc' } }
      ]
    });
  }
  
  // Homepage TOP : Niveau 1 + flag TOP
  async getTopGammes(): Promise<Gamme[]> {
    return this.prisma.pieces_gamme.findMany({
      where: {
        pg_display: true,
        pg_level: 1,
        pg_top: true,
      },
      include: {
        seo_gamme: true,
        blog_advice: true,
      }
    });
  }
  
  // Catalogue véhicule : Niveaux 1 et 2
  async getVehicleGammes(typeId: number): Promise<Gamme[]> {
    return this.prisma.pieces_gamme.findMany({
      where: {
        pg_display: true,
        pg_level: { in: [1, 2] },  // Niveaux 1 et 2
        pieces: {
          some: {
            relation_type: {
              some: {
                rtp_type_id: typeId
              }
            }
          }
        }
      }
    });
  }
}
```

**CrossGammeCarService - Filtrage CGC_LEVEL :**
```typescript
@Injectable()
export class CrossGammeCarService {
  
  // Carousel gamme : Véhicules niveau 1
  async getMostConsultedVehicles(pgId: number): Promise<Vehicle[]> {
    return this.prisma.cross_gamme_car.findMany({
      where: {
        cgc_pg_id: pgId,
        cgc_level: 1,  // Uniquement niveau 1
        auto_type: { type_display: true },
        auto_modele: { modele_display: true },
        auto_marque: { marque_display: true },
      },
      include: {
        auto_type: true,
        auto_modele: true,
        auto_marque: true,
      },
      distinct: ['auto_type.type_modele_id'],
      orderBy: [
        { cgc_id: 'asc' },
        { auto_modele: { modele_name: 'asc' } },
        { auto_type: { type_name: 'asc' } }
      ]
    });
  }
  
  // Page marque : Véhicules niveau 2
  async getBrandVehicles(marqueId: number): Promise<Vehicle[]> {
    return this.prisma.cross_gamme_car.findMany({
      where: {
        cgc_marque_id: marqueId,
        cgc_level: 2,  // Niveau 2
        auto_type: { type_display: true },
        auto_modele: { modele_display: true },
        auto_marque: { marque_display: true },
      },
      // ...
    });
  }
  
  // Catalogue complet : Niveau 3
  async getCompleteCatalog(typeId: number): Promise<Gamme[]> {
    return this.prisma.pieces_gamme.findMany({
      where: {
        pg_display: true,
        pg_level: { in: [1, 2] },
        cross_gamme_car: {
          some: {
            cgc_type_id: typeId,
            cgc_level: 3,  // Niveau 3 = tous
          }
        }
      },
      take: 48,  // Limite 48 résultats
    });
  }
}
```

**CriteriaService - Filtrage PCL_LEVEL :**
```typescript
@Injectable()
export class CriteriaService {
  
  // Listing : 3 critères niveaux 1-2
  async getListingCriteria(pieceId: number, typeId?: number): Promise<Criteria[]> {
    const criteria = await this.getAllCriteria(pieceId, typeId);
    
    return criteria
      .filter(c => c.pcl_level <= 2)  // Niveaux 1 et 2
      .slice(0, 3);  // Maximum 3
  }
  
  // Fiche détaillée : Tous critères
  async getDetailedCriteria(pieceId: number, typeId?: number): Promise<Criteria[]> {
    return this.getAllCriteria(pieceId, typeId);
    // Pas de filtre level, pas de limite
  }
  
  private async getAllCriteria(pieceId: number, typeId?: number): Promise<Criteria[]> {
    // Critères génériques
    const generic = await this.prisma.pieces_criteria.findMany({
      where: {
        pc_piece_id: pieceId,
        pc_display: true,
        criteria_link: { pcl_display: true }
      },
      include: { criteria_link: true },
      orderBy: [
        { criteria_link: { pcl_level: 'asc' } },
        { criteria_link: { pcl_sort: 'asc' } },
        { criteria_link: { pcl_cri_criteria: 'asc' } }
      ]
    });
    
    // Si véhicule : Critères spécifiques
    let specific = [];
    if (typeId) {
      specific = await this.prisma.pieces_relation_criteria.findMany({
        where: {
          rcp_type_id: typeId,
          rcp_piece_id: pieceId,
          rcp_display: true,
          criteria_link: { pcl_display: true }
        },
        include: { criteria_link: true },
        orderBy: [
          { criteria_link: { pcl_level: 'asc' } },
          { criteria_link: { pcl_sort: 'asc' } },
          { criteria_link: { pcl_cri_criteria: 'asc' } }
        ]
      });
    }
    
    // Merge et déduplicate (spécifique prioritaire)
    return this.mergeCriteria(generic, specific);
  }
}
```

### 7.3 SEO Service - Décisions Indexation

```typescript
@Injectable()
export class SeoService {
  
  async getVehiclePageRobots(typeId: number): Promise<string> {
    // Compter familles niveau 1-2
    const nbFamilies = await this.prisma.catalog_family.count({
      where: {
        mf_display: true,
        catalog_gamme: {
          some: {
            pieces_gamme: {
              pg_display: true,
              pg_level: { in: [1, 2] },  // Niveaux 1 et 2
              pieces: {
                some: {
                  piece_display: true,
                  relation_type: {
                    some: {
                      rtp_type_id: typeId
                    }
                  }
                }
              }
            }
          }
        }
      }
    });
    
    if (nbFamilies < 3) {
      return 'noindex, nofollow';  // ❌ Pas assez de familles
    }
    
    // Compter gammes niveau 1-2
    const nbGammes = await this.prisma.pieces_gamme.count({
      where: {
        pg_display: true,
        pg_level: { in: [1, 2] },  // Niveaux 1 et 2
        pieces: {
          some: {
            piece_display: true,
            relation_type: {
              some: {
                rtp_type_id: typeId
              }
            }
          }
        }
      }
    });
    
    if (nbGammes < 5) {
      return 'noindex, nofollow';  // ❌ Pas assez de gammes
    }
    
    return 'index, follow';  // ✅ Page valide
  }
}
```

### 7.4 Cache Strategy

**Cache multi-niveaux :**
```typescript
@Injectable()
export class CacheService {
  
  // Cache gammes homepage (niveau 1 uniquement)
  async getHomepageGammesCache(): Promise<Gamme[]> {
    const cacheKey = 'homepage:gammes:level1';
    
    let data = await this.redis.get(cacheKey);
    if (data) return JSON.parse(data);
    
    data = await this.gammeService.getHomepageGammes();
    await this.redis.set(cacheKey, JSON.stringify(data), 'EX', 3600);
    
    return data;
  }
  
  // Cache véhicules populaires par gamme (CGC_LEVEL 1)
  async getPopularVehiclesCache(pgId: number): Promise<Vehicle[]> {
    const cacheKey = `gamme:${pgId}:vehicles:level1`;
    
    let data = await this.redis.get(cacheKey);
    if (data) return JSON.parse(data);
    
    data = await this.crossGammeCarService.getMostConsultedVehicles(pgId);
    await this.redis.set(cacheKey, JSON.stringify(data), 'EX', 7200);
    
    return data;
  }
  
  // Invalidation cache lors changement LEVEL
  async invalidateLevelCache(type: 'PG' | 'CGC' | 'PCL', id: number): Promise<void> {
    const patterns = {
      PG: [`homepage:gammes:*`, `gamme:${id}:*`],
      CGC: [`gamme:*:vehicles:*`, `brand:*:vehicles:*`],
      PCL: [`product:*:criteria:*`]
    };
    
    for (const pattern of patterns[type]) {
      const keys = await this.redis.keys(pattern);
      if (keys.length > 0) {
        await this.redis.del(...keys);
      }
    }
  }
}
```

---

## RÉSUMÉ EXTRACTION

### Composants Documentés

**1. PG_LEVEL (Gammes Produits)**
- ✅ Niveaux 1, 2, 3 définis
- ✅ Usage homepage (niveau 1 uniquement)
- ✅ Usage pages véhicule (niveaux 1-2)
- ✅ Impact SEO (décisions robots meta)
- ✅ Exemples concrets

**2. CGC_LEVEL (Motorisations/Contenu)**
- ✅ Niveaux 1, 2, 3 définis
- ✅ Niveau 1 : Carousel "Plus consultées"
- ✅ Niveau 2 : Listes pages marque
- ✅ Niveau 3 : Catalogue complet
- ✅ Rotation contenu éditorial

**3. PCL_LEVEL (Critères Techniques)**
- ✅ Niveaux 1, 2, 3+ définis
- ✅ Filtrage listing (1-2, max 3)
- ✅ Fiche détaillée (tous niveaux)
- ✅ Tri par importance
- ✅ Exemples alternateur

**4. Interactions LEVELS**
- ✅ Combinaisons multi-niveaux
- ✅ Décisions SEO cumulatives
- ✅ Cascade affichage homepage → fiche
- ✅ Optimisation performance

**5. Migration NestJS**
- ✅ Schémas Prisma
- ✅ Services filtrage par niveau
- ✅ SEO service décisions robots
- ✅ Cache stratégie multi-niveaux
- ✅ Invalidation cache ciblée

---

**PRINCIPES CLÉS LEVELS :**

**PG_LEVEL** : IMPORTANCE GAMME
- 1 = Populaire (homepage, carousel)
- 2 = Moyen (catalogue véhicule)
- 3 = Rare (caché ou limité)

**CGC_LEVEL** : PRIORITÉ VÉHICULE
- 1 = Ultra-populaire (carousel gamme)
- 2 = Populaire (listes marque)
- 3 = Catalogue (tous véhicules)

**PCL_LEVEL** : IMPORTANCE CRITÈRE
- 1 = Essentiel (affiché listing)
- 2 = Secondaire (affiché listing si place)
- 3+ = Optionnel (fiche détaillée uniquement)

---

**FIN DE L'EXTRACTION**

*Document généré le 30 novembre 2025*  
*Extraction logique niveaux (LEVELS) Automecanik*  
*Documentation système hiérarchie PG_LEVEL, CGC_LEVEL, PCL_LEVEL*
