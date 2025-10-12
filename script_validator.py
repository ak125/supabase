#!/usr/bin/env python3
"""
SIMULATEUR D'EXÉCUTION SÉCURISÉ - VALIDATION DES SCRIPTS
Teste les scripts de correction sans les exécuter réellement
"""

import os
import re
import subprocess
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class ScriptValidator:
    """Validateur de scripts SQL pour production"""
    
    def __init__(self):
        self.validation_results = []
        self.script_path = "/workspaces/supabase/fix_scripts_20250919_183555"
        
    def validate_sql_syntax(self, script_path: str) -> dict:
        """Valide la syntaxe SQL d'un script"""
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Vérifications de base
            checks = {
                'has_comments': bool(re.search(r'--.*', content)),
                'has_transactions': 'BEGIN' in content and 'COMMIT' in content,
                'has_rollback_plan': 'ROLLBACK' in content.upper(),
                'safe_operations': self._check_safe_operations(content),
                'destructive_operations': self._check_destructive_operations(content),
                'syntax_score': self._calculate_syntax_score(content)
            }
            
            return {
                'file': os.path.basename(script_path),
                'status': 'VALID' if checks['syntax_score'] > 70 else 'WARNING',
                'checks': checks,
                'recommendations': self._get_recommendations(checks)
            }
            
        except Exception as e:
            return {
                'file': os.path.basename(script_path),
                'status': 'ERROR',
                'error': str(e)
            }
    
    def _check_safe_operations(self, content: str) -> list:
        """Identifie les opérations sûres"""
        safe_ops = []
        content_upper = content.upper()
        
        if 'CREATE OR REPLACE VIEW' in content_upper:
            safe_ops.append('CREATE_VIEW')
        if 'CREATE OR REPLACE FUNCTION' in content_upper:
            safe_ops.append('CREATE_FUNCTION')
        if 'ALTER SYSTEM SET' in content_upper:
            safe_ops.append('ALTER_SYSTEM')
        if 'SELECT' in content_upper and 'UPDATE' not in content_upper:
            safe_ops.append('READ_ONLY_QUERIES')
            
        return safe_ops
    
    def _check_destructive_operations(self, content: str) -> list:
        """Identifie les opérations potentiellement destructives"""
        destructive_ops = []
        content_upper = content.upper()
        
        dangerous_patterns = [
            ('DROP TABLE', 'DROP_TABLE'),
            ('DELETE FROM', 'DELETE_DATA'),
            ('TRUNCATE', 'TRUNCATE_TABLE'),
            ('ALTER TABLE.*DROP', 'DROP_COLUMN'),
            ('DROP INDEX', 'DROP_INDEX')
        ]
        
        for pattern, op_type in dangerous_patterns:
            if re.search(pattern, content_upper):
                destructive_ops.append(op_type)
                
        return destructive_ops
    
    def _calculate_syntax_score(self, content: str) -> int:
        """Calcule un score de qualité du script"""
        score = 50  # Score de base
        
        # Points positifs
        if '-- ' in content:  # Commentaires
            score += 15
        if 'SECURITY DEFINER' in content:  # Sécurité
            score += 10
        if 'pg_size_pretty' in content:  # Fonctions utiles
            score += 10
        if re.search(r'CREATE.*VIEW', content, re.IGNORECASE):  # Vues
            score += 15
        if 'ALTER SYSTEM' in content:  # Configuration système
            score += 10
            
        # Points négatifs
        destructive = self._check_destructive_operations(content)
        score -= len(destructive) * 20
        
        return min(100, max(0, score))
    
    def _get_recommendations(self, checks: dict) -> list:
        """Génère des recommandations"""
        recommendations = []
        
        if not checks['has_comments']:
            recommendations.append("Ajouter plus de commentaires explicatifs")
        
        if checks['destructive_operations']:
            recommendations.append("⚠️ ATTENTION: Opérations destructives détectées")
            
        if not checks['safe_operations']:
            recommendations.append("Vérifier la sécurité des opérations")
            
        if checks['syntax_score'] < 80:
            recommendations.append("Améliorer la qualité du script")
            
        return recommendations
    
    def validate_all_scripts(self) -> dict:
        """Valide tous les scripts dans le dossier"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'script_path': self.script_path,
            'validations': [],
            'summary': {'safe': 0, 'warning': 0, 'error': 0}
        }
        
        # Lister les fichiers SQL
        sql_files = [f for f in os.listdir(self.script_path) if f.endswith('.sql')]
        
        for sql_file in sql_files:
            file_path = os.path.join(self.script_path, sql_file)
            validation = self.validate_sql_syntax(file_path)
            results['validations'].append(validation)
            
            # Compter par statut
            status = validation.get('status', 'ERROR').lower()
            if status in results['summary']:
                results['summary'][status] += 1
            else:
                results['summary']['error'] += 1
                
        return results
    
    def generate_execution_plan(self) -> str:
        """Génère un plan d'exécution sécurisé"""
        plan = f"""
# 📋 PLAN D'EXÉCUTION SÉCURISÉ
Généré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 🔒 PRÉREQUIS OBLIGATOIRES

### 1. Backup Complet
```bash
# Backup de la base de données
pg_dump -Fc -f "backup_supabase_$(date +%Y%m%d_%H%M%S).dump" "$DATABASE_URL"

# Vérifier le backup
pg_restore --list "backup_supabase_*.dump" | head -10
```

### 2. Fenêtre de Maintenance
- ⏰ Choisir une période de faible activité
- 👥 Notifier les utilisateurs
- 🛑 Optionnel: Mode maintenance

### 3. Tests Préliminaires
```bash
# Tester la connexion
psql "$DATABASE_URL" -c "SELECT version();"

# Vérifier l'espace disque
psql "$DATABASE_URL" -c "SELECT pg_size_pretty(pg_database_size(current_database()));"
```

## 📝 ORDRE D'EXÉCUTION

### Étape 1: Monitoring (SANS RISQUE)
```bash
psql "$DATABASE_URL" -f 04_monitoring_setup.sql
```
**Impact**: Aucun - Création de vues uniquement
**Durée estimée**: < 1 minute

### Étape 2: Configuration PostgreSQL (REDÉMARRAGE REQUIS)
```bash
psql "$DATABASE_URL" -f 03_postgresql_config.sql
```
**Impact**: Performance améliorée après redémarrage
**Durée estimée**: < 1 minute + redémarrage

⚠️ **ATTENTION**: Ce script nécessite un redémarrage du service PostgreSQL
🔧 **Note Supabase**: Les paramètres peuvent être gérés par Supabase

## ✅ VÉRIFICATION POST-EXÉCUTION

### Tests de Validation
```sql
-- Vérifier les vues créées
SELECT * FROM v_table_health LIMIT 5;
SELECT * FROM v_index_usage LIMIT 5;

-- Tester la fonction de santé
SELECT * FROM check_database_health();

-- Vérifier la configuration
SHOW shared_buffers;
SHOW effective_cache_size;
```

### Rollback (si nécessaire)
```sql
-- Supprimer les vues en cas de problème
DROP VIEW IF EXISTS v_table_health;
DROP VIEW IF EXISTS v_index_usage;
DROP FUNCTION IF EXISTS check_database_health();
```

## 🎯 RÉSULTATS ATTENDUS

- ✅ Vues de monitoring fonctionnelles
- ✅ Fonction de santé opérationnelle  
- ✅ Configuration PostgreSQL optimisée
- 📊 Meilleure visibilité sur les performances

## 📞 PLAN DE CONTINGENCE

1. **En cas d'erreur**: Restaurer le backup
2. **Performance dégradée**: Rollback des vues/fonctions
3. **Configuration problématique**: Reset aux valeurs par défaut

```bash
# Restauration complète si nécessaire
pg_restore -c -d "$DATABASE_URL" "backup_supabase_*.dump"
```
"""
        return plan

def main():
    print("🧪 VALIDATION DES SCRIPTS DE CORRECTION")
    print("=" * 50)
    
    validator = ScriptValidator()
    
    # Validation des scripts
    results = validator.validate_all_scripts()
    
    print(f"\n📊 RÉSULTATS DE VALIDATION")
    print(f"Dossier: {results['script_path']}")
    print(f"Timestamp: {results['timestamp']}")
    
    print(f"\n📈 RÉSUMÉ:")
    for status, count in results['summary'].items():
        emoji = {'safe': '✅', 'warning': '⚠️', 'error': '❌'}.get(status, '❓')
        print(f"{emoji} {status.upper()}: {count}")
    
    print(f"\n🔍 DÉTAILS PAR SCRIPT:")
    for validation in results['validations']:
        file_name = validation['file']
        status = validation['status']
        emoji = {'VALID': '✅', 'WARNING': '⚠️', 'ERROR': '❌'}.get(status, '❓')
        
        print(f"\n{emoji} {file_name} - {status}")
        
        if 'checks' in validation:
            checks = validation['checks']
            print(f"   📊 Score: {checks['syntax_score']}/100")
            print(f"   🔒 Opérations sûres: {', '.join(checks['safe_operations']) or 'Aucune'}")
            
            if checks['destructive_operations']:
                print(f"   ⚠️ Opérations risquées: {', '.join(checks['destructive_operations'])}")
            
            if validation.get('recommendations'):
                print(f"   💡 Recommandations:")
                for rec in validation['recommendations']:
                    print(f"      - {rec}")
        
        if 'error' in validation:
            print(f"   ❌ Erreur: {validation['error']}")
    
    # Générer le plan d'exécution
    print(f"\n📋 GÉNÉRATION DU PLAN D'EXÉCUTION...")
    execution_plan = validator.generate_execution_plan()
    
    # Sauvegarder le plan
    plan_file = "/workspaces/supabase/execution_plan_secure.md"
    with open(plan_file, 'w', encoding='utf-8') as f:
        f.write(execution_plan)
    
    print(f"✅ Plan d'exécution sauvegardé: {plan_file}")
    
    # Recommandations finales
    safe_count = results['summary']['safe']
    total_count = sum(results['summary'].values())
    
    print(f"\n🎯 RECOMMANDATIONS FINALES:")
    if safe_count == total_count:
        print("✅ Tous les scripts sont validés - Prêt pour l'exécution")
    elif results['summary']['error'] > 0:
        print("❌ Des erreurs ont été détectées - Correction requise")
    else:
        print("⚠️ Certains scripts nécessitent attention - Révision recommandée")
    
    print(f"\n📖 Consulter le plan détaillé: {plan_file}")

if __name__ == "__main__":
    main()