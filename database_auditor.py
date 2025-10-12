#!/usr/bin/env python3
"""
AUDIT GLOBAL DE LA BASE DE DONNÉES SUPABASE
Analyse complète de TOUTES les tables (90+) pour qualité, intégrité et cohérence
"""

import os
import requests
import psycopg2
from datetime import datetime
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from dotenv import load_dotenv

load_dotenv()

class GlobalDatabaseAuditor:
    def __init__(self):
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
        self.database_url = os.getenv('DATABASE_URL')
        
        # Session HTTP pour API REST
        self.session = requests.Session()
        self.session.headers.update({
            'apikey': self.service_key,
            'Authorization': f'Bearer {self.service_key}',
            'Content-Type': 'application/json',
            'Prefer': 'count=exact'
        })
        
        self.audit_results = {}
        self.all_tables = []
        self.critical_tables = []
        self.table_relationships = {}
        self.lock = threading.Lock()
    
    def connect_postgresql(self):
        """Établit une connexion PostgreSQL directe"""
        try:
            conn = psycopg2.connect(self.database_url)
            return conn
        except Exception as e:
            print(f"❌ Erreur connexion PostgreSQL: {e}")
            return None
    
    def _format_bytes(self, bytes_size):
        """Formate la taille en bytes en format lisible"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} PB"
    
    def discover_all_tables(self):
        """Découvre automatiquement toutes les tables de la base de données"""
        print("🔍 DÉCOUVERTE AUTOMATIQUE DES TABLES")
        print("=" * 50)
        
        conn = self.connect_postgresql()
        if not conn:
            print("❌ Impossible de découvrir les tables - connexion PostgreSQL échouée")
            return False
        
        try:
            cur = conn.cursor()
            
            # Récupérer toutes les tables utilisateur (excluant les tables système)
            cur.execute("""
                SELECT 
                    schemaname, 
                    tablename,
                    tableowner,
                    hasindexes,
                    hastriggers
                FROM pg_tables 
                WHERE schemaname NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
                AND schemaname NOT LIKE 'pg_%'
                ORDER BY schemaname, tablename;
            """)
            
            tables_info = cur.fetchall()
            
            print(f"✅ {len(tables_info)} tables découvertes:")
            
            # Obtenir la taille de chaque table
            for schema, table, owner, has_indexes, has_triggers in tables_info:
                try:
                    # Compter les enregistrements
                    cur.execute(f'SELECT COUNT(*) FROM "{schema}"."{table}";')
                    row_count = cur.fetchone()[0]
                    
                    # Obtenir la taille
                    cur.execute(f"""
                        SELECT pg_size_pretty(pg_total_relation_size('"{schema}"."{table}"')) as size,
                               pg_total_relation_size('"{schema}"."{table}"') as size_bytes
                    """)
                    size_info = cur.fetchone()
                    
                    table_info = {
                        'schema': schema,
                        'name': table,
                        'full_name': f"{schema}.{table}",
                        'owner': owner,
                        'has_indexes': has_indexes,
                        'has_triggers': has_triggers,
                        'row_count': row_count,
                        'size_pretty': size_info[0],
                        'size_bytes': size_info[1]
                    }
                    
                    self.all_tables.append(table_info)
                    
                    # Marquer comme critique si >100k enregistrements ou >10MB
                    if row_count > 100000 or size_info[1] > 10 * 1024 * 1024:
                        self.critical_tables.append(table_info)
                    
                    status = "🔥" if table_info in self.critical_tables else "📋"
                    print(f"   {status} {schema}.{table}: {row_count:,} rows ({size_info[0]})")
                    
                except Exception as e:
                    print(f"   ⚠️ {schema}.{table}: Erreur accès ({str(e)[:50]})")
                    # Ajouter quand même avec des valeurs par défaut
                    table_info = {
                        'schema': schema,
                        'name': table,
                        'full_name': f"{schema}.{table}",
                        'owner': owner,
                        'has_indexes': has_indexes,
                        'has_triggers': has_triggers,
                        'row_count': 0,
                        'size_pretty': 'Inconnu',
                        'size_bytes': 0,
                        'error': str(e)
                    }
                    self.all_tables.append(table_info)
            
            cur.close()
            conn.close()
            
            # Trier les tables par taille
            self.all_tables.sort(key=lambda x: x.get('size_bytes', 0), reverse=True)
            self.critical_tables.sort(key=lambda x: x.get('size_bytes', 0), reverse=True)
            
            print(f"\n📊 RÉSUMÉ:")
            print(f"   • Total tables: {len(self.all_tables)}")
            print(f"   • Tables critiques: {len(self.critical_tables)}")
            
            total_size = sum(t.get('size_bytes', 0) for t in self.all_tables)
            total_rows = sum(t.get('row_count', 0) for t in self.all_tables)
            print(f"   • Taille totale: {self._format_bytes(total_size)}")
            print(f"   • Total enregistrements: {total_rows:,}")
            
            self.audit_results['discovery'] = {
                'total_tables': len(self.all_tables),
                'critical_tables': len(self.critical_tables),
                'total_size_bytes': total_size,
                'total_rows': total_rows
            }
            
            return True
            
        except Exception as e:
            print(f"❌ Erreur découverte tables: {e}")
            if conn:
                conn.close()
            return False
    
    def analyze_table_relationships(self):
        """Analyse les relations entre toutes les tables"""
        print("\n🔗 ANALYSE DES RELATIONS INTER-TABLES")
        print("=" * 50)
        
        conn = self.connect_postgresql()
        if not conn:
            return False
        
        try:
            cur = conn.cursor()
            
            # Récupérer toutes les clés étrangères
            cur.execute("""
                SELECT 
                    tc.table_schema,
                    tc.table_name,
                    kcu.column_name,
                    ccu.table_schema AS foreign_table_schema,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name,
                    tc.constraint_name
                FROM information_schema.table_constraints AS tc 
                JOIN information_schema.key_column_usage AS kcu
                  ON tc.constraint_name = kcu.constraint_name
                  AND tc.table_schema = kcu.table_schema
                JOIN information_schema.constraint_column_usage AS ccu
                  ON ccu.constraint_name = tc.constraint_name
                  AND ccu.table_schema = tc.table_schema
                WHERE tc.constraint_type = 'FOREIGN KEY'
                AND tc.table_schema NOT IN ('information_schema', 'pg_catalog')
                ORDER BY tc.table_schema, tc.table_name;
            """)
            
            relationships = cur.fetchall()
            
            print(f"🔗 {len(relationships)} relations trouvées:")
            
            # Organiser les relations
            table_connections = defaultdict(list)
            for rel in relationships:
                source_table = f"{rel[0]}.{rel[1]}"
                target_table = f"{rel[3]}.{rel[4]}"
                
                table_connections[source_table].append({
                    'target_table': target_table,
                    'source_column': rel[2],
                    'target_column': rel[5],
                    'constraint_name': rel[6]
                })
                
                print(f"   {source_table}.{rel[2]} → {target_table}.{rel[5]}")
            
            self.table_relationships = dict(table_connections)
            
            # Identifier les tables centrales (hub)
            table_popularity = Counter()
            for source, relations in table_connections.items():
                for rel in relations:
                    table_popularity[rel['target_table']] += 1
                    table_popularity[source] += 1
            
            print(f"\n📊 TABLES LES PLUS CONNECTÉES (HUB):")
            for table, connections in table_popularity.most_common(10):
                print(f"   • {table}: {connections} connexions")
            
            self.audit_results['relationships'] = {
                'total_relationships': len(relationships),
                'connected_tables': len(table_connections),
                'hub_tables': table_popularity.most_common(5)
            }
            
            cur.close()
            conn.close()
            return True
            
        except Exception as e:
            print(f"❌ Erreur analyse relations: {e}")
            if conn:
                conn.close()
            return False
    
    def audit_critical_tables(self, max_concurrent=3):
        """Audit approfondi des tables critiques en parallèle"""
        print(f"\n🔥 AUDIT DES TABLES CRITIQUES (TOP {min(len(self.critical_tables), 10)})")
        print("=" * 50)
        
        if not self.critical_tables:
            print("ℹ️ Aucune table critique identifiée")
            return True
        
        # Limiter aux 10 plus grosses tables pour éviter la surcharge
        tables_to_audit = self.critical_tables[:10]
        
        def audit_single_table(table_info):
            """Audit une table spécifique"""
            table_name = table_info['full_name']
            result = {'table': table_name, 'status': 'error'}
            
            conn = self.connect_postgresql()
            if not conn:
                return result
            
            try:
                cur = conn.cursor()
                
                # 1. Statistiques de base
                cur.execute(f'SELECT COUNT(*) FROM "{table_info["schema"]}"."{table_info["name"]}";')
                row_count = cur.fetchone()[0]
                
                # 2. Colonnes avec valeurs NULL
                cur.execute(f"""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_schema = '{table_info["schema"]}' 
                    AND table_name = '{table_info["name"]}';
                """)
                columns = cur.fetchall()
                
                null_stats = {}
                for col_name, data_type in columns[:10]:  # Limiter à 10 colonnes
                    try:
                        cur.execute(f'''
                            SELECT COUNT(*) 
                            FROM "{table_info["schema"]}"."{table_info["name"]}" 
                            WHERE "{col_name}" IS NULL;
                        ''')
                        null_count = cur.fetchone()[0]
                        null_percentage = (null_count / row_count * 100) if row_count > 0 else 0
                        null_stats[col_name] = {
                            'null_count': null_count,
                            'null_percentage': null_percentage,
                            'data_type': data_type
                        }
                    except Exception:
                        # Ignorer les erreurs de colonnes spécifiques
                        continue
                
                # 3. Index disponibles
                cur.execute(f"""
                    SELECT indexname, indexdef 
                    FROM pg_indexes 
                    WHERE schemaname = '{table_info["schema"]}' 
                    AND tablename = '{table_info["name"]}';
                """)
                indexes = cur.fetchall()
                
                result = {
                    'table': table_name,
                    'status': 'success',
                    'row_count': row_count,
                    'column_count': len(columns),
                    'null_stats': null_stats,
                    'index_count': len(indexes),
                    'size_bytes': table_info.get('size_bytes', 0)
                }
                
                cur.close()
                conn.close()
                
                # Thread-safe print
                with self.lock:
                    print(f"   ✅ {table_name}: {row_count:,} rows, {len(columns)} cols, {len(indexes)} idx")
                
                return result
                
            except Exception as e:
                if conn:
                    conn.close()
                
                with self.lock:
                    print(f"   ❌ {table_name}: Erreur - {str(e)[:50]}")
                
                result['error'] = str(e)
                return result
        
        # Exécution en parallèle
        critical_audit_results = []
        with ThreadPoolExecutor(max_workers=max_concurrent) as executor:
            future_to_table = {
                executor.submit(audit_single_table, table): table 
                for table in tables_to_audit
            }
            
            for future in as_completed(future_to_table):
                result = future.result()
                critical_audit_results.append(result)
        
        # Analyser les résultats
        successful_audits = [r for r in critical_audit_results if r['status'] == 'success']
        
        print(f"\n📊 RÉSULTATS AUDIT CRITIQUE:")
        print(f"   • Tables auditées: {len(critical_audit_results)}")
        print(f"   • Audits réussis: {len(successful_audits)}")
        
        if successful_audits:
            total_critical_rows = sum(r['row_count'] for r in successful_audits)
            avg_columns = sum(r['column_count'] for r in successful_audits) / len(successful_audits)
            print(f"   • Total enregistrements: {total_critical_rows:,}")
            print(f"   • Moyenne colonnes: {avg_columns:.1f}")
        
        self.audit_results['critical_tables'] = {
            'audited_count': len(critical_audit_results),
            'success_count': len(successful_audits),
            'results': successful_audits
        }
        
        return True
    
    def audit_system_health(self):
        """Audit de la santé globale du système"""
        print(f"\n💊 AUDIT DE SANTÉ SYSTÈME")
        print("=" * 50)
        
        conn = self.connect_postgresql()
        if not conn:
            return False
        
        try:
            cur = conn.cursor()
            
            # 1. Informations sur la base de données
            cur.execute("SELECT version();")
            db_version = cur.fetchone()[0]
            print(f"🐘 PostgreSQL: {db_version.split(',')[0]}")
            
            # 2. Taille totale de la base
            cur.execute("""
                SELECT 
                    pg_size_pretty(pg_database_size(current_database())) as db_size,
                    pg_database_size(current_database()) as db_size_bytes;
            """)
            db_size_info = cur.fetchone()
            print(f"💾 Taille DB: {db_size_info[0]}")
            
            # 3. Connexions actives
            cur.execute("""
                SELECT count(*) as active_connections,
                       count(*) filter (where state = 'active') as active_queries
                FROM pg_stat_activity 
                WHERE datname = current_database();
            """)
            connections_info = cur.fetchone()
            print(f"🔌 Connexions: {connections_info[0]} (actives: {connections_info[1]})")
            
            # 4. Tables sans index
            cur.execute("""
                SELECT count(*) 
                FROM pg_tables 
                WHERE schemaname NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
                AND hasindexes = false;
            """)
            tables_no_index = cur.fetchone()[0]
            print(f"📋 Tables sans index: {tables_no_index}")
            
            # 5. Tables vides
            empty_tables = [t for t in self.all_tables if t.get('row_count', 0) == 0]
            print(f"🗑️ Tables vides: {len(empty_tables)}")
            
            # 6. Performance générale (test simple)
            import time
            start_time = time.time()
            cur.execute("SELECT 1;")
            simple_query_time = time.time() - start_time
            
            health_score = 100
            if db_size_info[1] > 50 * 1024**3:  # >50GB
                health_score -= 10
            if connections_info[0] > 100:  # >100 connexions
                health_score -= 10
            if tables_no_index > len(self.all_tables) * 0.5:  # >50% sans index
                health_score -= 20
            if simple_query_time > 0.1:  # >100ms pour SELECT 1
                health_score -= 10
            
            status_emoji = "🟢" if health_score >= 80 else "🟡" if health_score >= 60 else "🔴"
            print(f"\n{status_emoji} SCORE DE SANTÉ: {health_score}/100")
            
            self.audit_results['system_health'] = {
                'db_version': db_version,
                'db_size_bytes': db_size_info[1],
                'active_connections': connections_info[0],
                'tables_no_index': tables_no_index,
                'empty_tables': len(empty_tables),
                'health_score': health_score,
                'simple_query_time': simple_query_time
            }
            
            cur.close()
            conn.close()
            return True
            
        except Exception as e:
            print(f"❌ Erreur audit système: {e}")
            if conn:
                conn.close()
            return False
    
    def generate_comprehensive_report(self):
        """Génère un rapport complet avec toutes les découvertes"""
        print(f"\n📋 GÉNÉRATION DU RAPPORT COMPLET")
        print("=" * 50)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"global_audit_report_{timestamp}.md"
        
        try:
            with open(report_filename, 'w', encoding='utf-8') as f:
                f.write("# 🌐 RAPPORT D'AUDIT GLOBAL - BASE DE DONNÉES SUPABASE\n\n")
                f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**Scope:** Analyse complète de toutes les tables\n")
                f.write(f"**Database:** Supabase PostgreSQL\n\n")
                
                # 1. RÉSUMÉ EXÉCUTIF
                f.write("## 🎯 RÉSUMÉ EXÉCUTIF\n\n")
                
                if 'discovery' in self.audit_results:
                    disc = self.audit_results['discovery']
                    f.write(f"- **🏢 Total tables:** {disc['total_tables']}\n")
                    f.write(f"- **🔥 Tables critiques:** {disc['critical_tables']}\n")
                    f.write(f"- **💾 Taille totale:** {self._format_bytes(disc['total_size_bytes'])}\n")
                    f.write(f"- **📊 Total enregistrements:** {disc['total_rows']:,}\n")
                
                if 'system_health' in self.audit_results:
                    health = self.audit_results['system_health']
                    score = health['health_score']
                    status_emoji = "🟢" if score >= 80 else "🟡" if score >= 60 else "🔴"
                    f.write(f"- **{status_emoji} Score de santé:** {score}/100\n")
                
                f.write("\n")
                
                # 2. DÉCOUVERTE DES TABLES
                f.write("## 🔍 DÉCOUVERTE DES TABLES\n\n")
                
                if self.all_tables:
                    f.write("### 🔥 Top 15 Tables par Taille\n\n")
                    f.write("| Table | Enregistrements | Taille | Status |\n")
                    f.write("|-------|-----------------|--------|---------|\n")
                    
                    for table in self.all_tables[:15]:
                        status = "🔥 Critique" if table in self.critical_tables else "📋 Standard"
                        f.write(f"| `{table['full_name']}` | {table.get('row_count', 0):,} | {table.get('size_pretty', 'N/A')} | {status} |\n")
                    
                    f.write("\n### 📋 Répartition par Schéma\n\n")
                    schema_stats = defaultdict(lambda: {'count': 0, 'total_rows': 0})
                    for table in self.all_tables:
                        schema = table.get('schema', 'unknown')
                        schema_stats[schema]['count'] += 1
                        schema_stats[schema]['total_rows'] += table.get('row_count', 0)
                    
                    for schema, stats in sorted(schema_stats.items()):
                        f.write(f"- **{schema}:** {stats['count']} tables, {stats['total_rows']:,} enregistrements\n")
                
                # 3. RELATIONS INTER-TABLES
                f.write("\n## 🔗 RELATIONS INTER-TABLES\n\n")
                
                if 'relationships' in self.audit_results:
                    rel = self.audit_results['relationships']
                    f.write(f"- **Total relations:** {rel['total_relationships']}\n")
                    f.write(f"- **Tables connectées:** {rel['connected_tables']}\n")
                    
                    f.write("\n### 🌟 Tables Hub (Plus Connectées)\n\n")
                    for table, connections in rel['hub_tables']:
                        f.write(f"- `{table}`: {connections} connexions\n")
                
                # 4. AUDIT DES TABLES CRITIQUES
                f.write("\n## 🔥 AUDIT DES TABLES CRITIQUES\n\n")
                
                if 'critical_tables' in self.audit_results:
                    crit = self.audit_results['critical_tables']
                    f.write(f"- **Tables auditées:** {crit['audited_count']}\n")
                    f.write(f"- **Audits réussis:** {crit['success_count']}\n")
                    
                    if crit['results']:
                        f.write("\n### 📊 Détails Tables Critiques\n\n")
                        f.write("| Table | Enregistrements | Colonnes | Index | Taille |\n")
                        f.write("|-------|-----------------|----------|-------|---------|\n")
                        
                        for result in crit['results']:
                            if result['status'] == 'success':
                                f.write(f"| `{result['table']}` | {result['row_count']:,} | {result['column_count']} | {result['index_count']} | {self._format_bytes(result['size_bytes'])} |\n")
                
                # 5. SANTÉ SYSTÈME
                f.write("\n## 💊 SANTÉ SYSTÈME\n\n")
                
                if 'system_health' in self.audit_results:
                    health = self.audit_results['system_health']
                    f.write(f"- **Version PostgreSQL:** {health['db_version'].split(',')[0]}\n")
                    f.write(f"- **Taille base:** {self._format_bytes(health['db_size_bytes'])}\n")
                    f.write(f"- **Connexions actives:** {health['active_connections']}\n")
                    f.write(f"- **Tables sans index:** {health['tables_no_index']}\n")
                    f.write(f"- **Tables vides:** {health['empty_tables']}\n")
                    f.write(f"- **Performance requête simple:** {health['simple_query_time']:.3f}s\n")
                
                # 6. RECOMMANDATIONS
                f.write("\n## 💡 RECOMMANDATIONS\n\n")
                
                recommendations = []
                
                if 'system_health' in self.audit_results:
                    health = self.audit_results['system_health']
                    
                    if health['empty_tables'] > 10:
                        recommendations.append("🗑️ **Nettoyer les tables vides** - Plus de 10 tables vides détectées")
                    
                    if health['tables_no_index'] > len(self.all_tables) * 0.3:
                        recommendations.append("📈 **Créer des index** - Beaucoup de tables sans index")
                    
                    if health['simple_query_time'] > 0.05:
                        recommendations.append("⚡ **Optimiser les performances** - Temps de réponse élevé")
                    
                    if health['health_score'] < 70:
                        recommendations.append("🚨 **Action urgente requise** - Score de santé faible")
                
                if 'discovery' in self.audit_results:
                    if self.audit_results['discovery']['total_size_bytes'] > 100 * 1024**3:  # >100GB
                        recommendations.append("💾 **Surveiller l'espace disque** - Base de données très volumineuse")
                
                if not recommendations:
                    recommendations.append("✅ **Système en bon état** - Continuer la surveillance")
                
                for rec in recommendations:
                    f.write(f"- {rec}\n")
                
                f.write("\n## 📅 SUIVI RECOMMANDÉ\n\n")
                f.write("- 🔄 **Audit mensuel** des tables critiques\n")
                f.write("- 📊 **Monitoring quotidien** des performances\n")
                f.write("- 🧹 **Nettoyage trimestriel** des données obsolètes\n")
                f.write("- 📈 **Optimisation semestrielle** des index\n")
                
                # 7. DONNÉES BRUTES
                f.write("\n## 📊 DONNÉES BRUTES D'AUDIT\n\n")
                f.write("```json\n")
                import json
                f.write(json.dumps(self.audit_results, indent=2, default=str))
                f.write("\n```\n")
            
            print(f"✅ Rapport généré: {report_filename}")
            return report_filename
            
        except Exception as e:
            print(f"❌ Erreur génération rapport: {e}")
            return None
    
    def run_global_audit(self):
        """Lance l'audit global complet"""
        print("🌐 AUDIT GLOBAL DE LA BASE DE DONNÉES SUPABASE")
        print("=" * 70)
        print(f"Démarrage: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        success_count = 0
        total_audits = 5
        
        # 1. Découverte des tables
        if self.discover_all_tables():
            success_count += 1
        
        # 2. Analyse des relations
        if self.analyze_table_relationships():
            success_count += 1
        
        # 3. Audit des tables critiques
        if self.audit_critical_tables():
            success_count += 1
        
        # 4. Audit de santé système
        if self.audit_system_health():
            success_count += 1
        
        # 5. Génération du rapport
        report_file = self.generate_comprehensive_report()
        if report_file:
            success_count += 1
        
        # Résumé final
        print(f"\n🎯 AUDIT GLOBAL TERMINÉ")
        print("=" * 40)
        print(f"✅ Audits réussis: {success_count}/{total_audits}")
        print(f"📋 Tables découvertes: {len(self.all_tables)}")
        print(f"🔥 Tables critiques: {len(self.critical_tables)}")
        if report_file:
            print(f"📄 Rapport: {report_file}")
        print(f"⏰ Fin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    auditor = GlobalDatabaseAuditor()
    auditor.run_global_audit()

if __name__ == "__main__":
    main()