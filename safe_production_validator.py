#!/usr/bin/env python3
"""
SCRIPT DE VALIDATION ET CORRECTION SÉCURISÉ - MODE PRODUCTION
Version READ-ONLY avec génération de scripts de correction
AUCUNE modification directe en base - 100% sûr pour la production
"""

import os
import json
import time
import requests
import psycopg2
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import hashlib
import subprocess
from collections import defaultdict
from dotenv import load_dotenv

# Charger les variables d'environnement du fichier .env
load_dotenv()

class SafeProductionValidator:
    """
    Validateur 100% sécurisé pour environnement de production
    - AUCUNE écriture en base
    - Mode READ-ONLY uniquement
    - Génère des scripts à exécuter manuellement
    - Backup automatique des recommendations
    """
    
    def __init__(self, dry_run: bool = True):
        """
        Initialisation en mode sécurisé
        
        Args:
            dry_run: Si True (défaut), AUCUNE modification ne sera faite
        """
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
        self.database_url = os.getenv('DATABASE_URL')
        
        # MODE SÉCURITÉ - Toujours en dry-run par défaut
        self.DRY_RUN = dry_run
        self.READ_ONLY = True  # Forcé à True en production
        
        # Tracking
        self.validation_results = {}
        self.issues_found = []
        self.scripts_generated = []
        self.safety_checks = []
        
        # Session HTTP pour API Supabase (READ-ONLY)
        self.session = requests.Session()
        self.session.headers.update({
            'apikey': self.service_key,
            'Authorization': f'Bearer {self.service_key}',
            'Content-Type': 'application/json',
            'Prefer': 'count=exact'
        })
        
        # Connexion PostgreSQL (si disponible) en READ-ONLY
        self.pg_connection = None
        self.pg_cursor = None
        
        print("🔒 MODE SÉCURISÉ ACTIVÉ - AUCUNE MODIFICATION EN BASE")
        print(f"📋 Dry Run: {self.DRY_RUN}")
        print(f"👁️ Read Only: {self.READ_ONLY}")
        print("-" * 60)
    
    def connect_postgresql_readonly(self) -> bool:
        """
        Connexion PostgreSQL en mode READ-ONLY uniquement
        IMPOSSIBLE de faire des modifications
        """
        if not self.database_url:
            print("ℹ️ DATABASE_URL non configuré - Mode API REST uniquement")
            return False
        
        try:
            # Connexion avec options READ-ONLY
            conn_params = self.database_url
            if '?' not in conn_params:
                conn_params += '?'
            else:
                conn_params += '&'
            
            # Forcer le mode read-only
            conn_params += 'options=-c%20default_transaction_read_only%3Don'
            
            self.pg_connection = psycopg2.connect(conn_params)
            self.pg_connection.set_session(readonly=True, autocommit=True)
            self.pg_cursor = self.pg_connection.cursor()
            
            # Vérifier que la connexion est bien en read-only
            self.pg_cursor.execute("SHOW default_transaction_read_only;")
            readonly_status = self.pg_cursor.fetchone()[0]
            
            if readonly_status != 'on':
                print("⚠️ Impossible de garantir le mode READ-ONLY - Fermeture connexion")
                self.pg_connection.close()
                return False
            
            print("✅ Connexion PostgreSQL établie en mode READ-ONLY")
            self.safety_checks.append("PostgreSQL connection: READ-ONLY verified")
            return True
            
        except Exception as e:
            print(f"ℹ️ Connexion PostgreSQL impossible: {e}")
            print("   Continuera avec l'API REST (READ-ONLY)")
            return False
    
    def safe_query(self, query: str) -> Optional[List]:
        """
        Exécute une requête en s'assurant qu'elle est READ-ONLY
        
        Args:
            query: Requête SQL à exécuter
            
        Returns:
            Résultats ou None si erreur/non-safe
        """
        # Vérification de sécurité - bloquer toute modification
        dangerous_keywords = [
            'INSERT', 'UPDATE', 'DELETE', 'DROP', 'CREATE', 'ALTER', 
            'TRUNCATE', 'GRANT', 'REVOKE', 'COMMIT', 'ROLLBACK'
        ]
        
        query_upper = query.upper()
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                print(f"🚫 REQUÊTE BLOQUÉE - Contient '{keyword}'")
                self.safety_checks.append(f"Blocked query with {keyword}")
                return None
        
        # Si connexion PostgreSQL disponible
        if self.pg_cursor:
            try:
                self.pg_cursor.execute(query)
                return self.pg_cursor.fetchall()
            except psycopg2.errors.ReadOnlySqlTransaction:
                print("✅ Tentative de modification bloquée (READ-ONLY)")
                return None
            except Exception as e:
                print(f"❌ Erreur requête: {e}")
                return None
        
        return None
    
    def validate_table_stats(self) -> Dict:
        """
        Valide les statistiques des tables sans aucune modification
        """
        print("\n🔍 VALIDATION 1: Statistiques des tables (READ-ONLY)")
        print("-" * 50)
        
        stats = {
            'timestamp': datetime.now().isoformat(),
            'mode': 'READ_ONLY',
            'tables_checked': 0,
            'issues': [],
            'recommendations': []
        }
        
        # Requête sécurisée pour obtenir les stats
        query = """
            SELECT 
                schemaname,
                tablename,
                n_live_tup as live_rows,
                n_dead_tup as dead_rows,
                n_mod_since_analyze as mods_since_analyze,
                last_vacuum,
                last_autovacuum,
                last_analyze,
                seq_scan,
                idx_scan
            FROM pg_stat_user_tables
            WHERE schemaname = 'public'
            ORDER BY n_live_tup DESC
            LIMIT 100
        """
        
        results = self.safe_query(query)
        
        if results:
            for row in results:
                schema, table, live, dead, mods, last_vac, last_auto_vac, last_analyze, seq, idx = row
                stats['tables_checked'] += 1
                
                # Détection des problèmes (sans modification)
                issues = []
                
                # Dead tuples élevés
                if live > 0 and dead > 0:
                    dead_ratio = (dead / (live + dead)) * 100
                    if dead_ratio > 20:
                        issues.append(f"High dead tuples: {dead_ratio:.1f}%")
                        stats['issues'].append({
                            'table': table,
                            'issue': 'high_dead_tuples',
                            'ratio': dead_ratio,
                            'severity': 'HIGH' if dead_ratio > 50 else 'MEDIUM'
                        })
                
                # Tables sans index utilisés
                if live > 10000 and idx == 0 and seq > 0:
                    issues.append("No index scans detected")
                    stats['issues'].append({
                        'table': table,
                        'issue': 'no_index_usage',
                        'row_count': live,
                        'severity': 'CRITICAL' if live > 1000000 else 'HIGH'
                    })
                
                # Tables jamais analysées
                if not last_analyze and live > 1000:
                    issues.append("Never analyzed")
                    stats['issues'].append({
                        'table': table,
                        'issue': 'never_analyzed',
                        'row_count': live,
                        'severity': 'MEDIUM'
                    })
                
                if issues:
                    print(f"⚠️ {table}: {', '.join(issues)}")
        
        else:
            # Fallback sur API REST (toujours READ-ONLY)
            print("ℹ️ Utilisation de l'API REST pour validation")
            critical_tables = [
                'pieces_relation_type', 'pieces_relation_criteria',
                'pieces_ref_search', 'pieces_criteria', 'pieces'
            ]
            
            for table in critical_tables:
                try:
                    # Simple GET pour vérifier l'accès (READ-ONLY)
                    response = self.session.get(
                        f"{self.supabase_url}/rest/v1/{table}?select=*&limit=1"
                    )
                    
                    if response.status_code in [200, 206]:
                        stats['tables_checked'] += 1
                        count_header = response.headers.get('Content-Range', '')
                        if '/' in count_header:
                            total = int(count_header.split('/')[-1])
                            if total > 10000000:
                                stats['issues'].append({
                                    'table': table,
                                    'issue': 'very_large_table',
                                    'row_count': total,
                                    'severity': 'INFO'
                                })
                    
                except Exception as e:
                    print(f"❌ Erreur validation {table}: {e}")
        
        print(f"\n✅ Tables validées: {stats['tables_checked']}")
        print(f"⚠️ Problèmes détectés: {len(stats['issues'])}")
        
        self.validation_results['table_stats'] = stats
        return stats
    
    def check_index_health(self) -> Dict:
        """
        Vérifie la santé des index sans modification
        """
        print("\n🔍 VALIDATION 2: Santé des index (READ-ONLY)")
        print("-" * 50)
        
        index_health = {
            'timestamp': datetime.now().isoformat(),
            'mode': 'READ_ONLY',
            'indexes_checked': 0,
            'missing_indexes': [],
            'unused_indexes': [],
            'bloated_indexes': []
        }
        
        # Requête pour trouver les index inutilisés
        query = """
            SELECT 
                schemaname,
                tablename,
                indexname,
                idx_scan,
                idx_tup_read,
                idx_tup_fetch,
                pg_size_pretty(pg_relation_size(indexrelid)) as index_size
            FROM pg_stat_user_indexes
            WHERE schemaname = 'public'
            AND idx_scan = 0
            AND indexrelname NOT LIKE 'pg_toast%'
            ORDER BY pg_relation_size(indexrelid) DESC
            LIMIT 50
        """
        
        results = self.safe_query(query)
        
        if results:
            for row in results:
                schema, table, index, scans, reads, fetches, size = row
                index_health['indexes_checked'] += 1
                
                if scans == 0:
                    index_health['unused_indexes'].append({
                        'table': table,
                        'index': index,
                        'size': size,
                        'recommendation': f'Consider dropping unused index {index}'
                    })
                    print(f"📌 Index inutilisé: {table}.{index} ({size})")
        
        # Vérifier les tables sans index
        query_no_index = """
            SELECT 
                t.tablename,
                t.n_live_tup
            FROM pg_stat_user_tables t
            LEFT JOIN pg_indexes i ON t.tablename = i.tablename
            WHERE t.schemaname = 'public'
            AND t.n_live_tup > 10000
            AND i.indexname IS NULL
        """
        
        results_no_index = self.safe_query(query_no_index)
        
        if results_no_index:
            for table, rows in results_no_index:
                index_health['missing_indexes'].append({
                    'table': table,
                    'row_count': rows,
                    'severity': 'CRITICAL' if rows > 1000000 else 'HIGH'
                })
                print(f"🔴 Table sans index: {table} ({rows:,} rows)")
        
        self.validation_results['index_health'] = index_health
        return index_health
    
    def generate_safe_fix_scripts(self) -> List[Dict]:
        """
        Génère des scripts de correction SANS les exécuter
        Les scripts sont sauvegardés pour exécution manuelle
        """
        print("\n📝 GÉNÉRATION DES SCRIPTS DE CORRECTION (NON EXÉCUTÉS)")
        print("=" * 60)
        
        scripts = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Créer le dossier pour les scripts
        script_dir = f"fix_scripts_{timestamp}"
        os.makedirs(script_dir, exist_ok=True)
        
        # Script 1: Création d'index manquants
        if 'index_health' in self.validation_results:
            missing = self.validation_results['index_health'].get('missing_indexes', [])
            
            if missing:
                script_content = """-- 🔧 SCRIPT DE CRÉATION D'INDEX MANQUANTS
-- Généré le: {date}
-- Mode: SAFE - À exécuter manuellement après validation
-- IMPORTANT: Faire un backup avant exécution

SET statement_timeout = '60min';

-- Créer les index de manière CONCURRENTE (sans bloquer les tables)
""".format(date=datetime.now().isoformat())
                
                for item in missing:
                    table = item['table']
                    severity = item['severity']
                    
                    # Générer les commandes CREATE INDEX
                    if severity == 'CRITICAL':
                        script_content += f"""
-- Table critique: {table} ({item['row_count']:,} rows)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_{table}_id 
    ON {table}(id) 
    WHERE id IS NOT NULL;

-- Analyser après création
ANALYZE {table};
"""
                
                script_file = f"{script_dir}/01_create_missing_indexes.sql"
                with open(script_file, 'w') as f:
                    f.write(script_content)
                
                scripts.append({
                    'file': script_file,
                    'type': 'INDEX_CREATION',
                    'priority': 'HIGH',
                    'safe': True,
                    'requires_maintenance_window': False
                })
                
                print(f"✅ Script généré: {script_file}")
        
        # Script 2: VACUUM des tables
        if 'table_stats' in self.validation_results:
            high_dead = [
                i for i in self.validation_results['table_stats'].get('issues', [])
                if i.get('issue') == 'high_dead_tuples'
            ]
            
            if high_dead:
                script_content = """-- 🧹 SCRIPT DE MAINTENANCE VACUUM
-- Généré le: {date}
-- Mode: SAFE - À exécuter pendant période de faible charge
-- ATTENTION: Peut prendre du temps sur grandes tables

-- Configuration pour VACUUM non-bloquant
SET vacuum_cost_delay = 20;
SET vacuum_cost_limit = 200;

""".format(date=datetime.now().isoformat())
                
                for item in high_dead:
                    table = item['table']
                    ratio = item['ratio']
                    
                    script_content += f"""
-- Table: {table} (Dead tuples: {ratio:.1f}%)
VACUUM (ANALYZE, VERBOSE) {table};
"""
                
                script_file = f"{script_dir}/02_vacuum_maintenance.sql"
                with open(script_file, 'w') as f:
                    f.write(script_content)
                
                scripts.append({
                    'file': script_file,
                    'type': 'VACUUM',
                    'priority': 'MEDIUM',
                    'safe': True,
                    'requires_maintenance_window': True
                })
                
                print(f"✅ Script généré: {script_file}")
        
        # Script 3: Optimisation de configuration
        config_script = """-- ⚙️ SCRIPT D'OPTIMISATION DE CONFIGURATION
-- Généré le: {date}
-- Mode: SAFE - Nécessite redémarrage PostgreSQL
-- ATTENTION: Adapter selon vos ressources serveur

-- Ces paramètres sont pour un serveur avec 64GB RAM et SSD
-- À ajuster selon votre configuration

-- Mémoire
ALTER SYSTEM SET shared_buffers = '16GB';
ALTER SYSTEM SET effective_cache_size = '48GB';
ALTER SYSTEM SET maintenance_work_mem = '2GB';
ALTER SYSTEM SET work_mem = '256MB';

-- Autovacuum plus agressif pour grandes tables
ALTER SYSTEM SET autovacuum_max_workers = 4;
ALTER SYSTEM SET autovacuum_naptime = '30s';
ALTER SYSTEM SET autovacuum_vacuum_scale_factor = 0.05;
ALTER SYSTEM SET autovacuum_analyze_scale_factor = 0.02;

-- Parallélisme
ALTER SYSTEM SET max_parallel_workers_per_gather = 4;
ALTER SYSTEM SET max_parallel_maintenance_workers = 2;

-- Recharger configuration (ou redémarrer PostgreSQL)
SELECT pg_reload_conf();

-- Vérifier les changements
SHOW ALL;
""".format(date=datetime.now().isoformat())
        
        script_file = f"{script_dir}/03_postgresql_config.sql"
        with open(script_file, 'w') as f:
            f.write(config_script)
        
        scripts.append({
            'file': script_file,
            'type': 'CONFIGURATION',
            'priority': 'LOW',
            'safe': True,
            'requires_maintenance_window': True
        })
        
        print(f"✅ Script généré: {script_file}")
        
        # Script 4: Monitoring setup
        monitoring_script = """-- 📊 SCRIPT DE MISE EN PLACE DU MONITORING
-- Généré le: {date}
-- Mode: SAFE - Création de vues READ-ONLY

-- Vue pour monitoring des tables
CREATE OR REPLACE VIEW v_table_health AS
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
    n_live_tup as live_rows,
    n_dead_tup as dead_rows,
    ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) as dead_ratio,
    last_vacuum,
    last_autovacuum,
    last_analyze
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Vue pour monitoring des index
CREATE OR REPLACE VIEW v_index_usage AS
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch,
    pg_size_pretty(pg_relation_size(indexrelid)) as index_size
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan;

-- Fonction pour vérifier la santé (READ-ONLY)
CREATE OR REPLACE FUNCTION check_database_health()
RETURNS TABLE(
    check_type TEXT,
    status TEXT,
    details TEXT
) 
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        'DEAD_TUPLES'::TEXT,
        CASE 
            WHEN dead_ratio > 20 THEN 'WARNING'
            WHEN dead_ratio > 50 THEN 'CRITICAL'
            ELSE 'OK'
        END,
        format('Table %s has %.1f%% dead tuples', tablename, dead_ratio)::TEXT
    FROM v_table_health
    WHERE dead_ratio > 20;
END;
$$;

-- Tester le monitoring
SELECT * FROM check_database_health();
""".format(date=datetime.now().isoformat())
        
        script_file = f"{script_dir}/04_monitoring_setup.sql"
        with open(script_file, 'w') as f:
            f.write(monitoring_script)
        
        scripts.append({
            'file': script_file,
            'type': 'MONITORING',
            'priority': 'LOW',
            'safe': True,
            'requires_maintenance_window': False
        })
        
        print(f"✅ Script généré: {script_file}")
        
        # Générer un README avec instructions
        readme_content = f"""# Scripts de Correction Base de Données

## 📋 Générés le {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

### 🔒 SÉCURITÉ
- **TOUS les scripts sont en mode SAFE**
- **AUCUN script n'a été exécuté automatiquement**
- **Faire un BACKUP complet avant toute exécution**

### 📝 Scripts générés

1. **01_create_missing_indexes.sql**
   - Priorité: HIGH
   - Impact: Performance améliorée
   - Maintenance: Non requise
   - Commande: `psql -f 01_create_missing_indexes.sql`

2. **02_vacuum_maintenance.sql**
   - Priorité: MEDIUM
   - Impact: Récupération espace disque
   - Maintenance: Fenêtre requise (faible charge)
   - Commande: `psql -f 02_vacuum_maintenance.sql`

3. **03_postgresql_config.sql**
   - Priorité: LOW
   - Impact: Performance globale
   - Maintenance: Redémarrage requis
   - Commande: `psql -f 03_postgresql_config.sql && sudo systemctl restart postgresql`

4. **04_monitoring_setup.sql**
   - Priorité: LOW
   - Impact: Visibilité accrue
   - Maintenance: Non requise
   - Commande: `psql -f 04_monitoring_setup.sql`

### ⚠️ ORDRE D'EXÉCUTION RECOMMANDÉ

1. **Backup complet**
   ```bash
   pg_dump -Fc -f backup_$(date +%Y%m%d).dump $DATABASE_URL
   ```

2. **Exécuter les scripts dans l'ordre**
   ```bash
   psql -f 01_create_missing_indexes.sql
   psql -f 02_vacuum_maintenance.sql  # Pendant faible charge
   psql -f 03_postgresql_config.sql    # Nécessite restart
   psql -f 04_monitoring_setup.sql
   ```

3. **Vérifier les résultats**
   ```sql
   SELECT * FROM v_table_health;
   SELECT * FROM v_index_usage WHERE idx_scan = 0;
   ```

### 📊 Problèmes détectés

{json.dumps(self.validation_results, indent=2)}

### ✅ Validation finale

Après exécution, relancer ce script pour valider les corrections:
```bash
python safe_production_validator.py
```
"""
        
        readme_file = f"{script_dir}/README.md"
        with open(readme_file, 'w') as f:
            f.write(readme_content)
        
        print(f"✅ README généré: {readme_file}")
        
        self.scripts_generated = scripts
        return scripts
    
    def generate_safety_report(self) -> str:
        """
        Génère un rapport de sécurité complet
        """
        print("\n📊 GÉNÉRATION DU RAPPORT DE SÉCURITÉ")
        print("=" * 60)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"safety_validation_report_{timestamp}.md"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("# 🔒 RAPPORT DE VALIDATION SÉCURISÉ - PRODUCTION\n\n")
            f.write(f"**Date:** {datetime.now().isoformat()}\n")
            f.write(f"**Mode:** READ-ONLY / DRY-RUN\n")
            f.write(f"**Environnement:** PRODUCTION\n\n")
            
            # Checks de sécurité
            f.write("## ✅ Vérifications de Sécurité\n\n")
            f.write("| Check | Status |\n")
            f.write("|-------|--------|\n")
            f.write(f"| Mode Dry-Run | {'✅ Activé' if self.DRY_RUN else '❌ Désactivé'} |\n")
            f.write(f"| Mode Read-Only | {'✅ Activé' if self.READ_ONLY else '❌ Désactivé'} |\n")
            f.write(f"| Connexion PostgreSQL | {'✅ READ-ONLY' if self.pg_connection else 'ℹ️ API REST uniquement'} |\n")
            f.write(f"| Scripts générés | {len(self.scripts_generated)} |\n")
            f.write(f"| Scripts exécutés | 0 (mode sécurisé) |\n\n")
            
            # Résultats de validation
            f.write("## 📊 Résultats de Validation\n\n")
            
            if 'table_stats' in self.validation_results:
                stats = self.validation_results['table_stats']
                f.write("### Tables\n\n")
                f.write(f"- Tables validées: {stats['tables_checked']}\n")
                f.write(f"- Problèmes détectés: {len(stats['issues'])}\n\n")
                
                if stats['issues']:
                    f.write("#### Problèmes par sévérité\n\n")
                    severity_count = defaultdict(int)
                    for issue in stats['issues']:
                        severity_count[issue.get('severity', 'UNKNOWN')] += 1
                    
                    for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']:
                        if severity in severity_count:
                            emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵', 'INFO': 'ℹ️'}[severity]
                            f.write(f"- {emoji} {severity}: {severity_count[severity]}\n")
            
            if 'index_health' in self.validation_results:
                index_health = self.validation_results['index_health']
                f.write("\n### Index\n\n")
                f.write(f"- Index vérifiés: {index_health['indexes_checked']}\n")
                f.write(f"- Index manquants: {len(index_health['missing_indexes'])}\n")
                f.write(f"- Index inutilisés: {len(index_health['unused_indexes'])}\n\n")
            
            # Scripts générés
            f.write("## 📝 Scripts de Correction Générés\n\n")
            f.write("**AUCUN script n'a été exécuté automatiquement**\n\n")
            
            if self.scripts_generated:
                f.write("| Script | Type | Priorité | Safe | Maintenance |\n")
                f.write("|--------|------|----------|------|-------------|\n")
                
                for script in self.scripts_generated:
                    maintenance = "Oui" if script['requires_maintenance_window'] else "Non"
                    safe = "✅" if script['safe'] else "⚠️"
                    f.write(f"| `{os.path.basename(script['file'])}` | {script['type']} | {script['priority']} | {safe} | {maintenance} |\n")
            
            # Instructions
            f.write("\n## 📋 Prochaines Étapes\n\n")
            f.write("1. **Réviser les scripts** dans le dossier `fix_scripts_*`\n")
            f.write("2. **Faire un backup** complet de la base\n")
            f.write("3. **Exécuter les scripts** pendant une fenêtre de maintenance\n")
            f.write("4. **Relancer la validation** pour confirmer les corrections\n\n")
            
            # Footer
            f.write("---\n\n")
            f.write("*Ce rapport a été généré en mode READ-ONLY sans aucune modification de la base de données.*\n")
            f.write("*Tous les scripts de correction doivent être exécutés manuellement après validation.*\n")
        
        print(f"✅ Rapport de sécurité généré: {report_file}")
        return report_file
    
    def run_safe_validation(self):
        """
        Lance la validation complète en mode sécurisé
        AUCUNE modification en base - génération de scripts uniquement
        """
        print("🔒 VALIDATION SÉCURISÉE - MODE PRODUCTION")
        print("=" * 70)
        print(f"Début: {datetime.now().isoformat()}")
        print("Mode: READ-ONLY - Aucune modification sera effectuée\n")
        
        # Étape 1: Connexion sécurisée
        print("📌 Étape 1/4: Connexion sécurisée")
        has_pg = self.connect_postgresql_readonly()
        
        # Étape 2: Validation des tables
        print("\n📌 Étape 2/4: Validation des tables")
        table_stats = self.validate_table_stats()
        
        # Étape 3: Validation des index
        print("\n📌 Étape 3/4: Validation des index")
        index_health = self.check_index_health()
        
        # Étape 4: Génération des scripts (sans exécution)
        print("\n📌 Étape 4/4: Génération des scripts de correction")
        scripts = self.generate_safe_fix_scripts()
        
        # Rapport final
        report = self.generate_safety_report()
        
        # Résumé
        print("\n" + "=" * 70)
        print("✅ VALIDATION TERMINÉE - MODE SÉCURISÉ")
        print(f"📊 Tables validées: {table_stats.get('tables_checked', 0)}")
        print(f"⚠️ Problèmes trouvés: {len(table_stats.get('issues', []))}")
        print(f"📝 Scripts générés: {len(scripts)}")
        print(f"📄 Rapport: {report}")
        print("\n🔒 AUCUNE modification n'a été effectuée en base de données")
        print("📋 Les scripts de correction sont disponibles pour exécution manuelle")
        
        if table_stats.get('issues'):
            critical = [i for i in table_stats['issues'] if i.get('severity') == 'CRITICAL']
            if critical:
                print(f"\n🔴 ATTENTION: {len(critical)} problèmes CRITIQUES détectés")
                print("   Exécuter les scripts de correction dès que possible")
        
        print(f"\n⏰ Fin: {datetime.now().isoformat()}")
        
        return {
            'validation_complete': True,
            'issues_found': len(table_stats.get('issues', [])),
            'scripts_generated': len(scripts),
            'report_file': report,
            'safe_mode': True
        }

def main():
    """
    Point d'entrée principal - Mode sécurisé par défaut
    """
    print("=" * 70)
    print("🔒 VALIDATEUR SÉCURISÉ POUR PRODUCTION")
    print("=" * 70)
    print("\nCe script est 100% sûr pour la production:")
    print("✅ Mode READ-ONLY uniquement")
    print("✅ Aucune modification en base")
    print("✅ Génération de scripts à exécuter manuellement")
    print("✅ Backup recommandé avant toute action\n")
    
    # Toujours en mode dry-run pour la production
    validator = SafeProductionValidator(dry_run=True)
    
    # Menu sécurisé
    print("Options disponibles:")
    print("1. Validation complète (READ-ONLY)")
    print("2. Validation + Génération de scripts de correction")
    print("3. Vérification de sécurité uniquement")
    
    choice = input("\nVotre choix (1/2/3) [défaut: 2]: ").strip() or "2"
    
    if choice in ['1', '2']:
        results = validator.run_safe_validation()
        
        if results['scripts_generated'] > 0:
            print("\n📋 Scripts de correction disponibles dans le dossier fix_scripts_*")
            print("⚠️ Réviser et tester les scripts avant exécution en production")
    
    elif choice == '3':
        print("\n🔒 Vérification de sécurité...")
        validator.connect_postgresql_readonly()
        
        if validator.pg_connection:
            print("✅ Connexion PostgreSQL en READ-ONLY confirmée")
        else:
            print("ℹ️ Mode API REST uniquement (toujours sécurisé)")
        
        print(f"✅ Mode Dry-Run: {validator.DRY_RUN}")
        print(f"✅ Mode Read-Only: {validator.READ_ONLY}")
        print("✅ Aucun risque pour la production")
    
    else:
        print("❌ Choix invalide")
    
    print("\n🔒 Validation terminée en toute sécurité")

if __name__ == "__main__":
    main()