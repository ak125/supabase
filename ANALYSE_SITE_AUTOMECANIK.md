# 🔍 Analyse Complète du Site Automecanik

**Date:** 12 octobre 2025  
**Analyseur:** GitHub Copilot  
**Localisation:** `/workspaces/supabase/automecanik-site/original/`

---

## 📊 STATISTIQUES GLOBALES

### Code
- **Total fichiers:** 815
- **Fichiers PHP:** 245 (68,029 lignes)
- **Fichiers HTML:** 13
- **Fichiers JavaScript:** 263
- **Fichiers CSS:** 100

### Architecture
- ❌ **Aucune architecture MVC**
- ❌ **Pas de composer.json** (pas de gestion de dépendances modernes)
- ❌ **Code monolithique** avec convention de nommage par points (ex: `blog.advice.gamme.php`)
- ❌ **Aucune séparation des préoccupations**

---

## 🚨 VULNÉRABILITÉS CRITIQUES

### 1. Injections SQL - CRITIQUE ⚠️
**192 occurrences de `mysql_query` / `mysqli_query`**

**Exemples trouvés:**
```php
// cyberplus.my.cart.payment.success.php
mysqli_query($sqlConn, "update backofficeplateform_commande set code_transaction = '$Trans' where id_com = '$commandeid_interne'");
mysqli_query($sqlConn, "INSERT INTO backofficeplateform_historique_commande ... VALUES ('','$commandeid_interne',...)");
```

**Risques:**
- Injection SQL via concaténation de strings
- Pas de requêtes préparées (prepared statements)
- Données utilisateur directement insérées dans les requêtes

**Solutions:**
- ✅ Utiliser PDO avec requêtes préparées
- ✅ Migrer vers Supabase avec paramètres bindés
- ✅ Valider et sanitiser TOUTES les entrées

### 2. Injections XSS/Code - CRITIQUE ⚠️
**622 utilisations non sécurisées de `$_GET` / `$_POST`**

**Risques:**
- Aucune validation des entrées utilisateur
- Données affichées sans échappement
- Risque d'injection de code malveillant

**Solutions:**
- ✅ Utiliser `filter_input()` avec validation
- ✅ Échapper toutes les sorties avec `htmlspecialchars()`
- ✅ Implémenter un système de validation centralisé

### 3. Code Dangereux - CRITIQUE 🚨
**23 utilisations de `eval()`**

**Risque:** `eval()` permet l'exécution de code PHP arbitraire = porte ouverte aux hackers

**Solution:**
- ✅ SUPPRIMER TOUS les `eval()`
- ✅ Réécrire la logique sans évaluation dynamique de code

### 4. Upload de Fichiers - ATTENTION ⚠️
**1 système d'upload détecté**

Fichier: `upload/photo.upload.php`

**Risques:**
- Upload de fichiers malveillants (.php, .exe)
- Pas de validation de type MIME
- Pas de limite de taille apparente

**Solutions:**
- ✅ Valider extension ET type MIME
- ✅ Stocker dans Supabase Storage (plus sécurisé)
- ✅ Renommer les fichiers uploadés
- ✅ Limiter la taille (max 5MB recommandé)

### 5. Mots de Passe en Clair - CRITIQUE 🚨
**7 occurrences trouvées**

**Solutions:**
- ✅ Utiliser `password_hash()` avec BCRYPT
- ✅ Ne JAMAIS stocker les mots de passe en clair
- ✅ Forcer la réinitialisation des mots de passe après migration

---

## 🗄️ CONFIGURATION BASE DE DONNÉES

### MySQL Actuelle

**Fichier:** `/config/sql.conf.php`

```php
$servername = "127.0.0.1";
$username = "MASSDOCUSER";
$password = "MASSDOC@mg.2022";
$dbname = "MASSDOC";
$conn = new mysqli($servername, $username, $password, $dbname);
```

### Tables Identifiées
- `___CONFIG` - Configuration du site
- `backofficeplateform_commande` - Commandes
- `backofficeplateform_historique_commande` - Historique commandes
- *(D'autres tables à identifier)*

### Colonnes Config (`___CONFIG`)
- `CNF_NAME` - Nom du site
- `CNF_DOMAIN` - Domaine
- `CNF_ADDRESS` - Adresse
- `CNF_MAIL` - Email
- `CNF_PHONE` - Téléphone
- `CNF_PHONE_CALL` - Téléphone cliquable
- `CNF_HR` - Langue (1 = FR)
- `CNF_GROUP_NAME` - Nom du groupe
- `CNF_GROUP_DOMAIN` - Domaine du groupe
- `CNF_OWNER_NAME` - Propriétaire
- `CNF_OWNER_DOMAIN` - Domaine propriétaire

---

## 📁 STRUCTURE DES FICHIERS

### Fichiers Principaux (Racine)
```
404.page.php                           - Page d'erreur 404
410.page.php                           - Page d'erreur 410
412.page.php                           - Page d'erreur 412
blog.index.php                         - Page d'accueil blog
blog.advice.gamme.php                  - Conseils par gamme
global.header.section.php              - Header global
v7.global.header.section.php           - Header v7
myspace.account.order.php              - Compte client - Commandes
myspace.account.change.pswrd.php       - Changement mot de passe
_form.get.car.gamme.modele.php         - Formulaire recherche auto
```

### Répertoires Clés
```
/config/                   - Configuration (DB, email, analytics)
/upload/                   - Système d'upload
/v2/                       - Version 2 du site (?)
/v7model/                  - Modèles v7
/v8model/                  - Modèles v8
/system/                   - Bibliothèques (Bootstrap, CKEditor, DataTables)
```

### Configuration
```
config/sql.conf.php              - Config MySQL principale
config/sql.conf.80.php           - Config port 80
config/sql.conf.443.php          - Config port 443 (HTTPS)
config/mailin.sendinblue.php     - API SendInBlue (emails)
config/analytics.track.php       - Google Analytics
config/shopping_cart.class.php   - Panier d'achat
config/meta.conf.php             - Meta tags SEO
```

---

## 🎯 POINTS D'ENTRÉE UTILISATEUR

### Pages Publiques
- **Page d'accueil:** `blog.index.php`
- **Blog conseils:** `blog.advice.gamme.php`
- **Constructeurs:** `v7.constructeurs.marque.php`
- **Produits:** `v7.products.gamme24102021.php`
- **Support:** `support.cgv.php`, `support.ps.php`, `support.mine.php`

### Espace Client
- **Compte:** `myspace.account.order.php`
- **Changement mot de passe:** `myspace.account.change.pswrd.php`

### Paiement (Cyberplus)
- **Succès:** `cyberplus.my.cart.payment.success.php`
- **Annulation:** `cyberplus.my.cart.payment.cancel.php`

---

## 📦 DÉPENDANCES EXTERNES

### Front-End (inclus)
- **Bootstrap 2** - `/system/bootstrap2/`
- **jQuery** - Inclus dans bootstrap
- **DataTables** - `/system/datatables/`
- **CKEditor** - `/system/ckeditor/` (éditeur WYSIWYG)
- **Materialize CSS** - `/v2/css/` (pour la galerie)

### APIs Externes
- **SendInBlue** - Envoi d'emails
- **Cyberplus** - Paiement bancaire
- **Google Analytics** - Tracking

### Back-End
❌ **Aucune gestion moderne avec Composer**
- Pas de frameworks (Laravel, Symfony, etc.)
- Pas d'ORM
- Pas d'autoloading

---

## 🔧 PLAN DE REFACTORING

### Phase 1: Sécurité Immédiate (URGENT)
1. ✅ **Désactiver l'ancien site** (ou en lecture seule)
2. ✅ **Exporter la base MySQL** complète
3. ✅ **Créer schéma Supabase**
4. ✅ **Migrer les données** vers Supabase
5. ✅ **Implémenter l'authentification Supabase**

### Phase 2: Refactoring du Code
1. ✅ **Créer structure MVC**
   ```
   /src
     /Controllers    - Logique métier
     /Models         - Accès données (Supabase)
     /Views          - Templates
     /Middleware     - Auth, validation
     /Utils          - Helpers
   ```

2. ✅ **Remplacer mysqli par Supabase Client**
   ```php
   // Avant
   mysqli_query($conn, "SELECT * FROM users WHERE id = $id");
   
   // Après
   $response = $supabase->from('users')
       ->select('*')
       ->eq('id', $id)
       ->execute();
   ```

3. ✅ **Sécuriser les entrées**
   ```php
   // Validation centralisée
   $id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT);
   if (!$id) throw new InvalidArgumentException();
   ```

4. ✅ **Supprimer les eval()**
   - Analyser chaque cas
   - Réécrire avec logique propre

5. ✅ **Sécuriser les uploads**
   - Migrer vers Supabase Storage
   - Validation stricte

### Phase 3: Optimisation
1. ✅ **Implémenter Composer**
2. ✅ **Ajouter autoloading PSR-4**
3. ✅ **Utiliser un router moderne**
4. ✅ **Implémenter le caching**
5. ✅ **Optimiser les requêtes**

### Phase 4: Testing
1. ✅ **Tests unitaires** (PHPUnit)
2. ✅ **Tests d'intégration**
3. ✅ **Tests de sécurité** (OWASP)
4. ✅ **Tests de charge**

---

## 📝 MIGRATION VERS SUPABASE

### Étapes Clés

1. **Export MySQL**
   ```bash
   mysqldump -u MASSDOCUSER -p MASSDOC > massdoc_backup.sql
   ```

2. **Analyser le schéma**
   ```bash
   # Identifier toutes les tables et relations
   mysql -u MASSDOCUSER -p -e "SHOW TABLES;" MASSDOC
   ```

3. **Créer tables Supabase**
   - Via Dashboard Supabase
   - Ou via migrations SQL

4. **Migrer les données**
   - Script Python/Node.js
   - Export CSV → Import Supabase
   - Vérifier l'intégrité

5. **Configurer Row Level Security (RLS)**
   ```sql
   ALTER TABLE users ENABLE ROW LEVEL SECURITY;
   
   CREATE POLICY "Users can view own data"
   ON users FOR SELECT
   USING (auth.uid() = id);
   ```

6. **Migrer les images**
   ```bash
   # Déjà fait: 2,582,207 images dans Supabase Storage
   ```

---

## 🎨 FRONT-END

### Technologies Actuelles
- HTML/CSS/JS vanilla
- Bootstrap 2 (très ancien, 2013!)
- jQuery

### Recommandations
1. ✅ **Garder** la structure HTML existante (pour compatibilité)
2. ✅ **Upgrader** Bootstrap 2 → Bootstrap 5
3. ✅ **Moderniser** JS (ES6+)
4. ✅ **Ajouter** Vue.js ou Alpine.js pour la réactivité (optionnel)

---

## 📊 PRIORITÉS

### 🚨 URGENT (Semaine 1)
1. Exporter la base MySQL complète
2. Créer le schéma Supabase
3. Migrer les données essentielles (users, products, orders)
4. Implémenter l'authentification Supabase
5. Sécuriser les injections SQL critiques

### ⚠️ IMPORTANT (Semaines 2-3)
1. Refactoring structure MVC
2. Remplacer toutes les requêtes MySQL par Supabase
3. Sécuriser les uploads
4. Supprimer les eval()
5. Tests de sécurité

### ✅ AMÉLIORATION (Mois 2)
1. Optimisation des performances
2. Upgrade Bootstrap
3. Modernisation JavaScript
4. Documentation
5. Formation équipe

---

## 🔐 CHECKLIST SÉCURITÉ

- [ ] Toutes les requêtes SQL préparées
- [ ] Validation de TOUTES les entrées utilisateur
- [ ] Échappement de TOUTES les sorties
- [ ] Suppression de tous les `eval()`
- [ ] Mots de passe hashés avec BCRYPT
- [ ] HTTPS activé partout
- [ ] Headers de sécurité configurés
- [ ] Protection CSRF
- [ ] Rate limiting sur les formulaires
- [ ] Logs de sécurité activés
- [ ] Backup automatique quotidien
- [ ] Monitoring des erreurs
- [ ] Row Level Security (RLS) activé sur Supabase

---

## 📞 CONTACT & SUPPORT

**Développeur original:** Inconnu (code legacy)  
**Migration par:** Équipe Supabase  
**Date migration:** Octobre 2025  

---

## 🎯 PROCHAINES ACTIONS IMMÉDIATES

1. **Exporter la base MySQL** complète
   ```bash
   ssh massdocuser@195.154.82.222 "mysqldump -u MASSDOCUSER -p MASSDOC" > massdoc_backup.sql
   ```

2. **Analyser le schéma complet**
   ```bash
   ssh massdocuser@195.154.82.222 "mysql -u MASSDOCUSER -p -e 'SHOW TABLES;' MASSDOC"
   ```

3. **Identifier les tables principales**
   - Users
   - Products
   - Orders
   - Blog posts
   - etc.

4. **Créer le schéma Supabase**
   - Selon les tables identifiées

5. **Démarrer la migration des données**
   - En commençant par les users (authentification)

---

**✅ Analyse terminée avec succès !**  
**🚨 Site vulnérable - Migration urgente recommandée**  
**📊 68,029 lignes de code PHP à refactorer**  
**🎯 Estimation: 4-6 semaines pour migration complète**
