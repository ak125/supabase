# 🔧 Refactoring du Site Automecanik PHP

## 🚨 Situation actuelle

Site PHP **mal développé** nécessitant une refactorisation complète :
- Code spaghetti probable
- Mélange HTML/PHP/SQL
- Pas de structure MVC
- Sécurité probablement faible
- Pas de séparation des préoccupations

## 📁 Structure du projet

```
automecanik-site/
├── original/              # Code original du VPS (pour référence)
│   └── backup/            # Sauvegarde complète du code original
│
├── refactored/            # Code refactorisé et moderne
│   ├── public/            # Point d'entrée public
│   │   ├── index.php      # Front controller
│   │   ├── .htaccess      # Configuration Apache
│   │   └── assets/        # CSS, JS, images
│   │       ├── css/
│   │       ├── js/
│   │       └── images/
│   │
│   ├── src/
│   │   ├── Controllers/   # Logique des contrôleurs
│   │   ├── Models/        # Modèles de données
│   │   ├── Views/         # Templates (séparé du PHP)
│   │   ├── Config/        # Configuration
│   │   │   ├── database.php
│   │   │   └── supabase.php
│   │   ├── Middleware/    # Authentification, validation
│   │   └── Utils/         # Fonctions utilitaires
│   │
│   ├── database/          # Migrations et schémas
│   │   ├── migrations/
│   │   └── seeds/
│   │
│   ├── tests/             # Tests unitaires et fonctionnels
│   │   ├── Unit/
│   │   └── Integration/
│   │
│   ├── composer.json      # Dépendances PHP modernes
│   └── .env.example       # Configuration exemple
│
└── docs/                  # Documentation
    ├── REFACTORING_PLAN.md
    ├── API.md
    └── DEPLOYMENT.md
```

## 🎯 Plan de Refactoring

### Phase 1 : Analyse et Extraction (En cours)
- [x] Se connecter au VPS
- [ ] Télécharger tout le code PHP original
- [ ] Identifier les fichiers principaux
- [ ] Lister toutes les dépendances
- [ ] Documenter l'architecture actuelle (même chaotique)

### Phase 2 : Audit de Sécurité
- [ ] Identifier les injections SQL potentielles
- [ ] Vérifier les XSS (Cross-Site Scripting)
- [ ] Auditer l'authentification
- [ ] Vérifier les uploads de fichiers
- [ ] Lister toutes les failles de sécurité

### Phase 3 : Migration vers Supabase
- [ ] Remplacer toutes les requêtes MySQL par Supabase
- [ ] Utiliser les Row Level Security (RLS)
- [ ] Migrer l'authentification vers Supabase Auth
- [ ] Utiliser Supabase Storage pour les images

### Phase 4 : Restructuration
- [ ] Implémenter pattern MVC propre
- [ ] Séparer logique métier et présentation
- [ ] Créer un système de routing moderne
- [ ] Utiliser Composer pour les dépendances
- [ ] Implémenter autoloading PSR-4

### Phase 5 : Modernisation (Optionnel)
- [ ] Ajouter un framework léger (Slim, Laravel, Symfony)
- [ ] Implémenter une API REST
- [ ] Ajouter des tests automatisés
- [ ] Configurer CI/CD

## 🛠️ Technologies et outils

### Stack actuel (probablement)
- PHP 5.x ou 7.x (à vérifier)
- MySQL direct (sans ORM)
- HTML mélangé avec PHP
- jQuery (probablement ancien)
- Pas de gestionnaire de dépendances

### Stack cible (refactorisé)
- **PHP 8.1+**
- **Supabase** (PostgreSQL via API REST)
- **Composer** (gestion des dépendances)
- **PSR-4** autoloading
- **Twig ou Blade** (templates)
- **Dotenv** (configuration)
- **Slim Framework** (optionnel, léger)

## 🚀 Commandes d'import

### 1. Explorer le site sur le VPS

```bash
# Voir la structure complète
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "tree -L 3 /var/www/html/ -I rack"

# Lister tous les fichiers PHP
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "find /var/www/html/ -name '*.php' -type f | grep -v rack"

# Compter les fichiers par type
ssh -i ~/.ssh/automecanik_key massdocuser@195.154.82.222 \
  "cd /var/www/html && find . -type f | grep -v rack | sed 's/.*\\.//' | sort | uniq -c | sort -rn"
```

### 2. Télécharger le code original

```bash
# Télécharger TOUT le code PHP (sauf images)
rsync -avz --progress \
  --exclude 'rack/' \
  --exclude '*.jpg' --exclude '*.jpeg' --exclude '*.png' --exclude '*.gif' \
  -e "ssh -i ~/.ssh/automecanik_key" \
  massdocuser@195.154.82.222:/var/www/html/ \
  ./automecanik-site/original/

# Créer une archive de sauvegarde
cd automecanik-site/original && tar -czf backup_$(date +%Y%m%d).tar.gz *
```

### 3. Analyser le code

```bash
# Compter les lignes de code
find ./automecanik-site/original -name '*.php' | xargs wc -l

# Chercher les requêtes SQL directes (danger!)
grep -r "mysql_query\|mysqli_query\|SELECT.*FROM" ./automecanik-site/original --include="*.php"

# Chercher les $_GET/$_POST non sécurisés
grep -r "\$_GET\|\$_POST\|\$_REQUEST" ./automecanik-site/original --include="*.php"

# Trouver les includes/requires
grep -r "include\|require" ./automecanik-site/original --include="*.php"
```

## 📋 Checklist de sécurité

### Vulnérabilités à chercher
- [ ] SQL Injection (`$_GET` dans les requêtes)
- [ ] XSS (pas d'échappement HTML)
- [ ] CSRF (pas de tokens)
- [ ] Upload non sécurisé
- [ ] Pas de validation des entrées
- [ ] Mots de passe en clair
- [ ] Sessions mal configurées
- [ ] Pas de HTTPS
- [ ] Erreurs PHP affichées en production

## 🔄 Migration vers Supabase

### Anciennes requêtes MySQL → Supabase

**Avant (dangereux):**
```php
<?php
$id = $_GET['id']; // DANGER: SQL Injection!
$sql = "SELECT * FROM dossiers WHERE id = $id";
$result = mysql_query($sql);
?>
```

**Après (sécurisé avec Supabase):**
```php
<?php
use Supabase\Client;

$supabase = new Client(SUPABASE_URL, SUPABASE_KEY);
$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT);

if ($id) {
    $response = $supabase->from('dossiers')
        ->select('*')
        ->eq('id', $id)
        ->execute();
    
    $dossier = $response->data;
}
?>
```

## 📝 Exemple de refactoring

### Structure typique d'un fichier PHP mal écrit

```php
<?php
// Tout dans un seul fichier: HTML, PHP, SQL...
include "header.php";
mysql_connect("localhost", "user", "pass");
$id = $_GET['id'];
$sql = "SELECT * FROM clients WHERE id = $id";
$result = mysql_query($sql);
?>
<html>
<body>
<?php while($row = mysql_fetch_array($result)) { ?>
    <h1><?php echo $row['nom']; ?></h1>
<?php } ?>
</body>
</html>
```

### Structure refactorisée (MVC)

**Controller (src/Controllers/ClientController.php):**
```php
<?php
namespace App\Controllers;

class ClientController {
    private $clientModel;
    
    public function __construct($supabase) {
        $this->clientModel = new \App\Models\Client($supabase);
    }
    
    public function show($id) {
        $id = filter_var($id, FILTER_VALIDATE_INT);
        if (!$id) {
            return $this->error404();
        }
        
        $client = $this->clientModel->find($id);
        return $this->render('client/show', ['client' => $client]);
    }
}
```

**Model (src/Models/Client.php):**
```php
<?php
namespace App\Models;

class Client {
    private $supabase;
    
    public function __construct($supabase) {
        $this->supabase = $supabase;
    }
    
    public function find($id) {
        return $this->supabase->from('clients')
            ->select('*')
            ->eq('id', $id)
            ->single()
            ->execute();
    }
}
```

**View (src/Views/client/show.php):**
```php
<!DOCTYPE html>
<html>
<head>
    <title><?= htmlspecialchars($client['nom']) ?></title>
</head>
<body>
    <h1><?= htmlspecialchars($client['nom']) ?></h1>
    <p><?= htmlspecialchars($client['email']) ?></p>
</body>
</html>
```

## 🎯 Priorités

1. **URGENT - Sécurité**: Corriger les failles critiques
2. **Important - Supabase**: Migrer les connexions DB
3. **Moyen - Structure**: Réorganiser le code (MVC)
4. **Optionnel - Modernisation**: Framework moderne

## 💡 Prochaines actions

1. Télécharger le code PHP original
2. Analyser la structure actuelle
3. Identifier les fichiers principaux (index.php, config.php, etc.)
4. Lister toutes les tables de la base de données
5. Créer un plan de refactoring détaillé

## 📚 Ressources

- [PHP: The Right Way](https://phptherightway.com/)
- [Supabase PHP Client](https://github.com/supabase-community/supabase-php)
- [PSR Standards](https://www.php-fig.org/psr/)
- [OWASP PHP Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/PHP_Configuration_Cheat_Sheet.html)

---

**⚠️ ATTENTION**: Le code original contient probablement de nombreuses failles de sécurité. Ne PAS le déployer en production sans audit complet.
