# 🔗 STRATÉGIE CANONICALE COMPLÈTE - AUTOMECANIK

**Date d'extraction :** 7 décembre 2025  
**Source :** VPS 195.154.82.222 - Automecanik  
**Fichiers analysés :** 20+ fichiers PHP avec logique canonical

---

## 📋 SOMMAIRE EXÉCUTIF

### Principe Fondamental
**TOUTES les URLs non-canoniques → noindex, follow**

Le système Automecanik implémente une stratégie stricte :
1. ✅ **URL canonique** → `index, follow` (indexable)
2. ❌ **URL variante** (paramètres GET) → `noindex, follow` (pas indexable mais liens suivis)
3. 🔗 **Balise canonical** → pointe TOUJOURS vers URL propre

### Fichiers Implémentant la Stratégie
- `products.gamme.php` (pages gammes produits)
- `products.car.gamme.php` (pages produits véhicule)
- `constructeurs.type.php` (pages motorisations)
- `constructeurs.marque.php` (pages marques)
- `blog.advice.gamme.php` (articles blog conseils)
- `blog.guide.item.php` (articles blog guides)
- `blog.constructeurs.concept.php` (blog constructeurs)
- `index.php` (homepage)

---

## 🏗️ ARCHITECTURE CANONICALE

### Pattern Général

```php
// ÉTAPE 1 : Définir URL canonique (structure propre)
$canonicalLink = $domain . "/chemin/propre/page.html";

// ÉTAPE 2 : Si page indexable (relfollow = 1)
if ($relfollow == 1) {
    // Récupérer URL actuellement accédée
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    
    // ÉTAPE 3 : Comparer URLs
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        // URLs différentes → noindex mais follow
        $pageRobots = "noindex, follow";
    }
    // Si URLs identiques → robots reste "index, follow"
}

// ÉTAPE 4 : Balise HTML
echo '<link rel="canonical" href="' . $canonicalLink . '">';
echo '<meta name="robots" content="' . $pageRobots . '">';
```

### Logique Décisionnelle

```
URL accédée = URL canonique ?
    ├─ OUI → index, follow (page indexable)
    └─ NON → noindex, follow (page non-indexable mais liens suivis)
```

---

## 📄 STRATÉGIE PAR TYPE DE PAGE

### 1. HOMEPAGE

**Fichier :** `index.php`

**Canonical simple :**
```php
// Pas de logique conditionnelle - toujours canonical vers racine
$canonicalLink = $domain;  // https://www.automecanik.com
```

**HTML généré :**
```html
<base href="https://www.automecanik.com">
<link rel="canonical" href="https://www.automecanik.com">
<meta name="robots" content="index, follow">
```

**Raison :** Homepage toujours accessible via domaine racine uniquement.

---

### 2. PAGES GAMMES PRODUITS

**Fichier :** `products.gamme.php`

**URL canonique :**
```php
$canonicalLink = $domain . "/" . $Piece . "/" . $pg_alias . "-" . $pg_id . ".html";
// Exemple: https://www.automecanik.com/pieces/kit-d-embrayage-479.html
```

**Code complet :**
```php
// Déterminer indexabilité
if ($pg_relfollow == 1) {
    $pageRobots = "index, follow";
    $relfollow = 1;
} else {
    $pageRobots = "noindex, nofollow";
    $relfollow = 0;
}

// CANONICAL
$canonicalLink = $domain . "/" . $Piece . "/" . $pg_alias . "-" . $pg_id . ".html";

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, follow";
    }
}
```

**Exemples concrets :**

| URL accédée | URL canonique | Robots | Raison |
|-------------|---------------|--------|--------|
| `/pieces/kit-d-embrayage-479.html` | Identique | `index, follow` | ✅ URL propre |
| `/pieces/kit-d-embrayage-479.html?page=2` | `/pieces/kit-d-embrayage-479.html` | `noindex, follow` | ❌ Pagination |
| `/pieces/kit-d-embrayage-479.html?sort=price` | `/pieces/kit-d-embrayage-479.html` | `noindex, follow` | ❌ Tri |
| `/pieces/kit-d-embrayage-479.html?filter=valeo` | `/pieces/kit-d-embrayage-479.html` | `noindex, follow` | ❌ Filtre |

**HTML généré (URL avec paramètres) :**
```html
<link rel="canonical" href="https://www.automecanik.com/pieces/kit-d-embrayage-479.html">
<meta name="robots" content="noindex, follow">
```

**Lien réinitialisation filtres :**
```html
<a href="<?php echo $canonicalLink; ?>">Réinitialiser les filtres</a>
<!-- Pointe vers URL canonique -->
```

---

### 3. PAGES PRODUITS VÉHICULE

**Fichier :** `products.car.gamme.php`

**URL canonique (4 segments) :**
```php
$canonicalLink = $domain . "/" . $Piece . "/" . 
                 $pg_alias . "-" . $pg_id . "/" . 
                 $marque_alias . "-" . $marque_id . "/" . 
                 $modele_alias . "-" . $modele_id . "/" . 
                 $type_alias . "-" . $type_id . ".html";

// Exemple complet:
// https://www.automecanik.com/pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html
```

**Code complet :**
```php
// CANONICAL
$canonicalLink = $domain . "/" . $Piece . "/" . 
                 $pg_alias . "-" . $pg_id . "/" . 
                 $marque_alias . "-" . $marque_id . "/" . 
                 $modele_alias . "-" . $modele_id . "/" . 
                 $type_alias . "-" . $type_id . ".html";

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, nofollow";  // ⚠️ Ici nofollow aussi
    }
}
```

**⚠️ Différence importante :** Sur pages véhicule, URLs non-canoniques → `noindex, nofollow` (au lieu de `noindex, follow`)

**Exemples concrets :**

| URL accédée | Robots | Raison |
|-------------|--------|--------|
| `/pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html` | `index, follow` | ✅ Canonique |
| `.../1-5-dci-16789.html?page=2` | `noindex, nofollow` | ❌ Pagination |
| `.../1-5-dci-16789.html?brand=valeo` | `noindex, nofollow` | ❌ Filtre marque |
| `.../1-5-dci-16789.html?sort=price_asc` | `noindex, nofollow` | ❌ Tri prix |

**Lien réinitialisation :**
```html
<a href="<?php echo $canonicalLink; ?>">Réinitialiser les filtres</a>
```

---

### 4. PAGES CONSTRUCTEURS (MOTORISATIONS)

**Fichier :** `constructeurs.type.php`

**URL canonique :**
```php
$canonicalLink = $domain . "/" . $Auto . "/" . 
                 $marque_alias . "-" . $marque_id . "/" . 
                 $modele_alias . "-" . $modele_id . "/" . 
                 $type_alias . "-" . $type_id . ".html";

// Exemple:
// https://www.automecanik.com/constructeurs/renault-5/clio-iii-5010/1-5-dci-16789.html
```

**Code complet :**
```php
// Déterminer indexabilité basée sur RELFOLLOW
if ($type_relfollow == 1 && $modele_relfollow == 1 && $marque_relfollow == 1) {
    $pageRobots = "index, follow";
    $relfollow = 1;
} else {
    $pageRobots = "noindex, nofollow";
    $relfollow = 0;
}

// CANONICAL
$canonicalLink = $domain . "/" . $Auto . "/" . 
                 $marque_alias . "-" . $marque_id . "/" . 
                 $modele_alias . "-" . $modele_id . "/" . 
                 $type_alias . "-" . $type_id . ".html";

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, follow";
    }
}
```

**Exemples :**

| URL accédée | Robots | Raison |
|-------------|--------|--------|
| `/constructeurs/renault-5/clio-iii-5010/1-5-dci-16789.html` | `index, follow` | ✅ Canonique |
| `.../1-5-dci-16789.html?tab=pieces` | `noindex, follow` | ❌ Onglet |
| `.../1-5-dci-16789.html?ref=search` | `noindex, follow` | ❌ Source tracking |

---

### 5. PAGES MARQUES

**Fichier :** `constructeurs.marque.php`

**URL canonique :**
```php
$canonicalLink = $domain . "/" . $Auto . "/" . $marque_alias . "-" . $marque_id . ".html";

// Exemple:
// https://www.automecanik.com/constructeurs/renault-5.html
```

**Code complet :**
```php
// Indexabilité
if ($marque_relfollow == 1) {
    $pageRobots = "index, follow";
    $relfollow = 1;
} else {
    $pageRobots = "noindex, nofollow";
    $relfollow = 0;
}

// CANONICAL
$canonicalLink = $domain . "/" . $Auto . "/" . $marque_alias . "-" . $marque_id . ".html";

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, follow";
    }
}
```

**Exemples :**

| URL accédée | Robots |
|-------------|--------|
| `/constructeurs/renault-5.html` | `index, follow` |
| `/constructeurs/renault-5.html?page=2` | `noindex, follow` |
| `/constructeurs/renault-5.html?sort=alpha` | `noindex, follow` |

---

### 6. BLOG - ARTICLES CONSEILS

**Fichier :** `blog.advice.gamme.php`

**URL canonique :**
```php
$canonicalLink = $domain . "/" . $blog . "/" . $entretien . "/" . $pg_alias;

// Exemple:
// https://www.automecanik.com/blog-pieces-auto/conseils/plaquette-de-frein
```

**Code complet :**
```php
// Blog toujours indexable
$pageRobots = "index, follow";
$relfollow = 1;

// CANONICAL
$canonicalLink = $domain . "/" . $blog . "/" . $entretien . "/" . $pg_alias;

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, follow";
    }
}
```

**Usage spécial - Ancres H2/H3 :**
```php
// Génération ancres basées sur canonical
$this_ba2_marker_get = $canonicalLink . "#" . url_title($result_h2['BA2_H2']);
// Exemple: /blog-pieces-auto/conseils/plaquette-de-frein#comment-choisir
```

**Exemples :**

| URL accédée | Robots |
|-------------|--------|
| `/blog-pieces-auto/conseils/plaquette-de-frein` | `index, follow` |
| `.../plaquette-de-frein#comment-choisir` | `noindex, follow` |
| `.../plaquette-de-frein?utm_source=newsletter` | `noindex, follow` |

---

### 7. BLOG - ARTICLES GUIDES

**Fichier :** `blog.guide.item.php`

**URL canonique :**
```php
$canonicalLink = $domain . "/" . $blog . "/" . $guide . "/" . $bg_alias;

// Exemple:
// https://www.automecanik.com/blog-pieces-auto/guide/pieces-auto-comment-s-y-retrouver
```

**Code complet :**
```php
// Guide toujours indexable
$pageRobots = "index, follow";
$relfollow = 1;

// CANONICAL
$canonicalLink = $domain . "/" . $blog . "/" . $guide . "/" . $bg_alias;

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, follow";
    }
}
```

**Ancres sections :**
```php
$this_bg2_marker_get = $canonicalLink . "#" . url_title($result_h2['BG2_H2']);
$this_bg3_marker_get = $canonicalLink . "#" . url_title($result_h3['BG3_H3']);
```

---

### 8. BLOG - CONSTRUCTEURS CONCEPT

**Fichier :** `blog.constructeurs.concept.php`

**URL canonique :**
```php
$canonicalLink = $domain . "/" . $blog . "/" . $constructeurs . "/" . 
                 $marque_alias . "/" . $mdg_alias;

// Exemple:
// https://www.automecanik.com/blog-pieces-auto/constructeurs/renault/twingo-concepts
```

**Code :**
```php
$pageRobots = "index, follow";
$relfollow = 1;

// CANONICAL
$canonicalLink = $domain . "/" . $blog . "/" . $constructeurs . "/" . 
                 $marque_alias . "/" . $mdg_alias;

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, follow";
    }
}
```

---

### 9. BLOG - MARQUE CONSTRUCTEUR

**Fichier :** `blog.constructeurs.marque.php`

**URL canonique :**
```php
$canonicalLink = $domain . "/" . $blog . "/" . $constructeurs . "/" . $marque_alias;

// Exemple:
// https://www.automecanik.com/blog-pieces-auto/constructeurs/renault
```

**Code :**
```php
$pageRobots = "index, follow";
$relfollow = 1;

// CANONICAL
$canonicalLink = $domain . "/" . $blog . "/" . $constructeurs . "/" . $marque_alias;

// NOT CANONICAL TO NOINDEX
if ($relfollow == 1) {
    $accessLink = $domain . $_SERVER['REQUEST_URI'];
    if (strcmp($canonicalLink, $accessLink) !== 0) {
        $pageRobots = "noindex, follow";
    }
}
```

---

### 10. PAGES STATIQUES (BLOG HOME, SECTIONS)

**Fichiers :** `blog.index.php`, `blog.advice.php`, `blog.guide.php`, etc.

**Canonical simple :**
```html
<!-- blog.index.php -->
<link rel="canonical" href="https://www.automecanik.com/blog-pieces-auto/">

<!-- blog.advice.php -->
<link rel="canonical" href="https://www.automecanik.com/blog-pieces-auto/conseils">

<!-- blog.guide.php -->
<link rel="canonical" href="https://www.automecanik.com/blog-pieces-auto/guide">
```

**Pas de logique conditionnelle** - URLs fixes sans paramètres.

---

## 🔍 CAS D'USAGE DÉTAILLÉS

### Cas 1 : Pagination

**Problème :** URLs avec `?page=2`, `?page=3`, etc.

**Solution Automecanik :**
```php
// URL canonique: /pieces/plaquette-de-frein-402.html
// URL accédée: /pieces/plaquette-de-frein-402.html?page=2

if (strcmp($canonicalLink, $accessLink) !== 0) {
    $pageRobots = "noindex, follow";
}
```

**HTML généré :**
```html
<link rel="canonical" href="https://www.automecanik.com/pieces/plaquette-de-frein-402.html">
<meta name="robots" content="noindex, follow">
```

**Résultat :**
- ❌ Page 2 non indexée (évite duplicate content)
- ✅ Liens suivis (Google crawle produits)
- 🔗 Canonical pointe vers page 1

---

### Cas 2 : Filtres Produits

**Problème :** URLs avec `?brand=valeo`, `?price=50-100`, etc.

**Solution :**
```php
// URL canonique: /pieces/kit-d-embrayage-479/renault-5/clio-iii-5010/1-5-dci-16789.html
// URL accédée: .../1-5-dci-16789.html?brand=valeo&price=50-100

if (strcmp($canonicalLink, $accessLink) !== 0) {
    $pageRobots = "noindex, nofollow";  // nofollow sur pages véhicule
}
```

**Lien réinitialisation :**
```html
<a href="<?php echo $canonicalLink; ?>">Réinitialiser les filtres</a>
```

**Résultat :**
- ❌ Page filtrée non indexée
- ❌ Liens non suivis (économie crawl budget)
- 🔗 Bouton reset vers canonical

---

### Cas 3 : Paramètres Tracking

**Problème :** URLs avec `?utm_source=newsletter`, `?ref=facebook`, etc.

**Solution :**
```php
// URL canonique: /blog-pieces-auto/conseils/plaquette-de-frein
// URL accédée: /blog-pieces-auto/conseils/plaquette-de-frein?utm_source=newsletter

if (strcmp($canonicalLink, $accessLink) !== 0) {
    $pageRobots = "noindex, follow";
}
```

**Résultat :**
- ❌ URL tracking non indexée
- ✅ Liens suivis
- 🔗 Canonical ignore paramètres

---

### Cas 4 : Ancres HTML (#)

**Problème :** URLs avec `#section1`, `#comment-choisir`, etc.

**Solution :**
```php
// Ancre construite avec canonical comme base
$this_ba2_marker_get = $canonicalLink . "#" . url_title($result_h2['BA2_H2']);

// Exemple:
// Canonical: /blog-pieces-auto/conseils/plaquette-de-frein
// Ancre: /blog-pieces-auto/conseils/plaquette-de-frein#comment-choisir
```

**Note :** `$_SERVER['REQUEST_URI']` ne contient pas l'ancre (fragment client-side)
→ Ancres ne déclenchent pas `noindex`

---

### Cas 5 : Tri de Résultats

**Problème :** URLs avec `?sort=price_asc`, `?sort=name`, etc.

**Solution :**
```php
// URL canonique: /pieces/plaquette-de-frein-402.html
// URL accédée: /pieces/plaquette-de-frein-402.html?sort=price_asc

if (strcmp($canonicalLink, $accessLink) !== 0) {
    $pageRobots = "noindex, follow";
}
```

**Résultat :**
- ❌ Pages triées non indexées
- ✅ Liens suivis
- 🔗 Canonical = ordre par défaut

---

## 🎯 RÈGLES SEO STRATÉGIQUES

### Règle 1 : Une Seule URL Indexable par Contenu

**Principe :** Éviter duplicate content

**Application :**
```
✅ /pieces/plaquette-de-frein-402.html → index, follow
❌ /pieces/plaquette-de-frein-402.html?page=2 → noindex, follow
❌ /pieces/plaquette-de-frein-402.html?sort=price → noindex, follow
```

### Règle 2 : Follow sur Variantes Légitimes

**Principe :** Google doit pouvoir explorer contenu même via URLs variantes

**Application :**
```
Pagination → noindex, follow (Google trouve produits pages suivantes)
Filtres catégorie → noindex, follow (Google trouve sous-catégories)
```

**Exception :** Filtres véhicule → `noindex, nofollow` (trop de combinaisons)

### Règle 3 : Canonical = Structure Propre

**Principe :** URL canonique = pattern prévisible sans paramètres

**Patterns propres :**
```
/pieces/{gamme}-{id}.html
/pieces/{gamme}-{id}/{marque}-{id}/{modele}-{id}/{type}-{id}.html
/constructeurs/{marque}-{id}.html
/constructeurs/{marque}-{id}/{modele}-{id}/{type}-{id}.html
/blog-pieces-auto/conseils/{alias}
/blog-pieces-auto/guide/{alias}
```

### Règle 4 : Priorité RELFOLLOW

**Principe :** Si entité `RELFOLLOW = 0` → toute la page `noindex, nofollow`

**Hiérarchie :**
```php
// Constructeur motorisation
if ($type_relfollow == 1 && $modele_relfollow == 1 && $marque_relfollow == 1) {
    // Tous = 1 → page indexable
    $pageRobots = "index, follow";
} else {
    // Un seul = 0 → page non-indexable
    $pageRobots = "noindex, nofollow";
}
```

**Cascade :** Marque nofollow → tous modèles nofollow → toutes motorisations nofollow

---

## 📊 COMPARAISON STRATÉGIES

### Follow vs Nofollow sur Variantes

| Type Page | URL Canonique | URL Variante | Raison |
|-----------|---------------|--------------|--------|
| Gamme produit | `index, follow` | `noindex, follow` | Liens utiles (pagination, catégories) |
| Blog article | `index, follow` | `noindex, follow` | Liens utiles (ancres sections) |
| Marque | `index, follow` | `noindex, follow` | Liens utiles (pagination modèles) |
| Produit véhicule | `index, follow` | `noindex, nofollow` | Trop de combinaisons filtres |

**Logique :**
- **follow** → Google explore quand même (découverte contenu)
- **nofollow** → Google n'explore pas (économie crawl budget)

---

## 🚀 RECOMMANDATIONS MIGRATION NESTJS

### 1. Middleware Canonical

```typescript
// src/middleware/canonical.middleware.ts
import { Injectable, NestMiddleware } from '@nestjs/common';
import { Request, Response, NextFunction } from 'express';

@Injectable()
export class CanonicalMiddleware implements NestMiddleware {
  use(req: Request, res: Response, next: NextFunction) {
    // Construire URL canonique (sans query string)
    const protocol = req.protocol;
    const host = req.get('host');
    const path = req.path;
    
    const canonicalUrl = `${protocol}://${host}${path}`;
    const currentUrl = `${protocol}://${host}${req.originalUrl}`;
    
    // Stocker pour usage dans controllers
    req['canonicalUrl'] = canonicalUrl;
    req['isCanonical'] = (canonicalUrl === currentUrl);
    
    next();
  }
}
```

### 2. Decorator Robots

```typescript
// src/decorators/seo-robots.decorator.ts
import { SetMetadata } from '@nestjs/common';

export const ROBOTS_KEY = 'robots';

export const SeoRobots = (indexable: boolean, followable: boolean = true) => {
  let robots = '';
  
  if (indexable) {
    robots = 'index, follow';
  } else {
    robots = followable ? 'noindex, follow' : 'noindex, nofollow';
  }
  
  return SetMetadata(ROBOTS_KEY, robots);
};

// Usage:
@Get('pieces/:gamme')
@SeoRobots(true, true)  // Page indexable
async getGamme() { ... }
```

### 3. Interceptor Canonical

```typescript
// src/interceptors/canonical.interceptor.ts
import { Injectable, NestInterceptor, ExecutionContext, CallHandler } from '@nestjs/common';
import { Observable } from 'rxjs';
import { map } from 'rxjs/operators';
import { Reflector } from '@nestjs/core';

@Injectable()
export class CanonicalInterceptor implements NestInterceptor {
  constructor(private reflector: Reflector) {}
  
  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    const request = context.switchToHttp().getRequest();
    const robotsMeta = this.reflector.get<string>('robots', context.getHandler());
    
    return next.handle().pipe(
      map(data => {
        const canonicalUrl = request['canonicalUrl'];
        const isCanonical = request['isCanonical'];
        
        // Ajuster robots si URL non-canonique
        let finalRobots = robotsMeta || 'index, follow';
        if (!isCanonical && finalRobots === 'index, follow') {
          finalRobots = 'noindex, follow';
        }
        
        return {
          ...data,
          seo: {
            canonical: canonicalUrl,
            robots: finalRobots,
            isCanonical: isCanonical
          }
        };
      })
    );
  }
}
```

### 4. Service Canonical

```typescript
// src/seo/canonical.service.ts
import { Injectable } from '@nestjs/common';

interface CanonicalConfig {
  indexable: boolean;
  followVariants: boolean;
}

@Injectable()
export class CanonicalService {
  
  /**
   * Génère URL canonique selon pattern Automecanik
   */
  generateCanonical(
    type: 'gamme' | 'gamme_vehicule' | 'constructeur' | 'blog',
    params: any
  ): string {
    const domain = process.env.DOMAIN || 'https://www.automecanik.com';
    
    switch (type) {
      case 'gamme':
        return `${domain}/pieces/${params.gammeAlias}-${params.gammeId}.html`;
      
      case 'gamme_vehicule':
        return `${domain}/pieces/${params.gammeAlias}-${params.gammeId}/` +
               `${params.marqueAlias}-${params.marqueId}/` +
               `${params.modeleAlias}-${params.modeleId}/` +
               `${params.typeAlias}-${params.typeId}.html`;
      
      case 'constructeur':
        return `${domain}/constructeurs/${params.marqueAlias}-${params.marqueId}/` +
               `${params.modeleAlias}-${params.modeleId}/` +
               `${params.typeAlias}-${params.typeId}.html`;
      
      case 'blog':
        return `${domain}/blog-pieces-auto/${params.section}/${params.alias}`;
      
      default:
        return domain;
    }
  }
  
  /**
   * Détermine robots meta selon URL courante vs canonical
   */
  getRobotsMeta(
    currentUrl: string,
    canonicalUrl: string,
    config: CanonicalConfig
  ): string {
    const isCanonical = currentUrl === canonicalUrl;
    
    if (!config.indexable) {
      return 'noindex, nofollow';
    }
    
    if (isCanonical) {
      return 'index, follow';
    }
    
    // URL variante
    return config.followVariants ? 'noindex, follow' : 'noindex, nofollow';
  }
  
  /**
   * Génère balises HTML
   */
  generateHtmlTags(canonicalUrl: string, robots: string): string {
    return `
<link rel="canonical" href="${canonicalUrl}">
<meta name="robots" content="${robots}">
    `.trim();
  }
}
```

### 5. Controller Exemple

```typescript
// src/products/products.controller.ts
import { Controller, Get, Param, Query, Req } from '@nestjs/common';
import { Request } from 'express';
import { CanonicalService } from '../seo/canonical.service';

@Controller('pieces')
export class ProductsController {
  constructor(private canonicalService: CanonicalService) {}
  
  @Get(':gammeAlias-:gammeId.html')
  async getGamme(
    @Param('gammeAlias') gammeAlias: string,
    @Param('gammeId') gammeId: number,
    @Query() query: any,
    @Req() request: Request
  ) {
    // Générer URL canonique
    const canonicalUrl = this.canonicalService.generateCanonical('gamme', {
      gammeAlias,
      gammeId
    });
    
    // URL courante
    const protocol = request.protocol;
    const host = request.get('host');
    const currentUrl = `${protocol}://${host}${request.originalUrl}`;
    
    // Déterminer robots
    const robots = this.canonicalService.getRobotsMeta(
      currentUrl,
      canonicalUrl,
      { indexable: true, followVariants: true }
    );
    
    // Récupérer données produits
    const products = await this.productsService.getByGamme(gammeId, query);
    
    return {
      products,
      seo: {
        canonical: canonicalUrl,
        robots,
        htmlTags: this.canonicalService.generateHtmlTags(canonicalUrl, robots)
      }
    };
  }
  
  @Get(':gammeAlias-:gammeId/:marqueAlias-:marqueId/:modeleAlias-:modeleId/:typeAlias-:typeId.html')
  async getGammeVehicule(
    @Param() params: any,
    @Query() query: any,
    @Req() request: Request
  ) {
    // Canonical
    const canonicalUrl = this.canonicalService.generateCanonical('gamme_vehicule', params);
    const currentUrl = `${request.protocol}://${request.get('host')}${request.originalUrl}`;
    
    // Robots (nofollow sur filtres véhicule)
    const robots = this.canonicalService.getRobotsMeta(
      currentUrl,
      canonicalUrl,
      { indexable: true, followVariants: false }  // ⚠️ nofollow
    );
    
    const products = await this.productsService.getByVehicle(params, query);
    
    return {
      products,
      seo: { canonical: canonicalUrl, robots }
    };
  }
}
```

### 6. Template Next.js

```tsx
// components/SEO/CanonicalHead.tsx
import Head from 'next/head';
import { useRouter } from 'next/router';

interface CanonicalHeadProps {
  canonical: string;
  robots?: string;
}

export const CanonicalHead: React.FC<CanonicalHeadProps> = ({ 
  canonical, 
  robots = 'index, follow' 
}) => {
  const router = useRouter();
  const currentUrl = `${process.env.NEXT_PUBLIC_DOMAIN}${router.asPath}`;
  
  // Auto-detect si non-canonical
  const isCanonical = currentUrl === canonical;
  const finalRobots = isCanonical ? robots : 'noindex, follow';
  
  return (
    <Head>
      <link rel="canonical" href={canonical} />
      <meta name="robots" content={finalRobots} />
    </Head>
  );
};

// Usage:
import { CanonicalHead } from '@/components/SEO/CanonicalHead';

export default function GammePage({ gamme, seo }) {
  return (
    <>
      <CanonicalHead 
        canonical={seo.canonical} 
        robots="index, follow" 
      />
      <main>
        {/* Contenu page */}
      </main>
    </>
  );
}
```

---

## 📋 CHECKLIST MIGRATION

### Phase 1 : Audit URLs
- [ ] Lister toutes URLs avec paramètres GET
- [ ] Identifier patterns canoniques par type page
- [ ] Mapper anciennes URLs → nouvelles URLs
- [ ] Créer redirections 301 si changements

### Phase 2 : Implémentation Backend
- [ ] Créer `CanonicalMiddleware`
- [ ] Créer `CanonicalService`
- [ ] Créer `CanonicalInterceptor`
- [ ] Implémenter decorators `@SeoRobots`
- [ ] Tests unitaires

### Phase 3 : Controllers
- [ ] Implémenter canonical sur pages gammes
- [ ] Implémenter canonical sur pages véhicules
- [ ] Implémenter canonical sur pages constructeurs
- [ ] Implémenter canonical sur pages blog
- [ ] Gérer cas particuliers (homepage, statiques)

### Phase 4 : Frontend
- [ ] Composant `<CanonicalHead>`
- [ ] Intégration Next.js pages
- [ ] SSR avec canonical correct
- [ ] Tests multi-devices

### Phase 5 : SEO
- [ ] Valider balises canonical (Google Search Console)
- [ ] Vérifier robots meta (view-source)
- [ ] Tester URLs variantes (pagination, filtres)
- [ ] Monitorer indexation

### Phase 6 : Performance
- [ ] Cache canonical URLs (Redis)
- [ ] Optimiser middleware (performance)
- [ ] Logs canonical checks
- [ ] Monitoring erreurs

---

## 🎯 MÉTRIQUES DE SUCCÈS

### KPIs Post-Migration

**1. Duplicate Content:**
- Nombre pages indexées (Google Search Console)
- Objectif : réduction 80%+ URLs non-canoniques indexées

**2. Crawl Budget:**
- Pages crawlées/jour (Search Console)
- Objectif : augmentation crawl pages importantes

**3. Indexation:**
- Taux indexation URLs canoniques
- Objectif : >95%

**4. Erreurs:**
- URLs canonical 404 (0 objectif)
- Canonical loops (0 objectif)
- Canonical vers noindex (0 objectif)

---

## 🎉 CONCLUSION

### Stratégie Actuelle (PHP)
✅ **Robuste** : Gestion automatique canonical sur toutes pages  
✅ **Stricte** : Variantes toujours noindex  
✅ **Intelligente** : Follow selon type page  
✅ **Cohérente** : Pattern unifié

### Points Forts
- ✅ Évite duplicate content
- ✅ Économise crawl budget
- ✅ URLs propres indexées
- ✅ Variantes accessibles mais non-indexées

### Migration = Conservation + Amélioration
🚀 **Conserver** : Logique stricte canonical  
🚀 **Améliorer** : Middleware automatique  
🚀 **Optimiser** : Cache + Performance  
🚀 **Moderniser** : TypeScript typé

---

**Documentation générée le :** 7 décembre 2025  
**Par :** Analyse VPS Automecanik  
**Version :** 1.0  
**Fichiers analysés :** 20+ fichiers PHP
