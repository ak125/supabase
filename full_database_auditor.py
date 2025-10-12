#!/usr/bin/env python3
"""
AUDIT GLOBAL AVANCÉ DE LA BASE DE DONNÉES SUPABASE
Analyse intelligente et approfondie de TOUTES les tables (90+)
avec découverte automatique, audit parallélisé et optimisations
"""

import os
import requests
import json
import time
import threading
from datetime import datetime
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

load_dotenv()

class AdvancedDatabaseAuditor:
    def __init__(self):
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
        
        # Session HTTP optimisée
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
        self.table_metadata = {}
        self.lock = threading.Lock()
        
    def smart_table_discovery(self):
        """Découverte intelligente de toutes les tables avec multiple stratégies"""
        print("🔍 DÉCOUVERTE INTELLIGENTE DES TABLES")
        print("=" * 60)
        
        discovered_tables = set()
        
        # Stratégie 1: Tables connues des grandes bases de données
        print("📋 Stratégie 1: Tables communes et patterns...")
        common_patterns = [
            # Votre table migrée
            'pieces_relation_type', 'pieces_relation_criteria',
            
            # Tables système communes
            'users', 'user_profiles', 'profiles', 'accounts', 'auth_users',
            'roles', 'permissions', 'user_roles', 'role_permissions',
            
            # Tables métier communes
            'products', 'items', 'pieces', 'components', 'parts',
            'categories', 'subcategories', 'classifications',
            'suppliers', 'vendors', 'customers', 'clients',
            'orders', 'order_items', 'order_details',
            'invoices', 'invoice_items', 'payments', 'transactions',
            'inventory', 'stock', 'warehouse', 'locations',
            'prices', 'pricing', 'discounts', 'promotions',
            
            # Tables techniques communes
            'settings', 'configurations', 'parameters', 'options',
            'logs', 'audit_logs', 'system_logs', 'activity_logs',
            'notifications', 'messages', 'alerts', 'emails',
            'files', 'documents', 'attachments', 'uploads',
            'reports', 'analytics', 'statistics', 'metrics',
            'workflows', 'processes', 'tasks', 'jobs',
            'calendars', 'events', 'schedules', 'appointments',
            'comments', 'reviews', 'ratings', 'feedback',
            
            # Tables avec suffixes/préfixes variations
            'user_settings', 'user_preferences', 'user_sessions',
            'product_categories', 'product_images', 'product_reviews',
            'order_status', 'order_history', 'order_tracking',
            'invoice_status', 'payment_methods', 'payment_history',
            
            # Tables plurielles/singulier variations
            'user', 'product', 'order', 'invoice', 'category',
            'supplier', 'customer', 'item', 'file', 'document',
            
            # Tables avec underscores
            'pieces_types', 'pieces_categories', 'pieces_suppliers',
            'relation_types', 'relation_criteria', 'relation_mapping',
            'user_accounts', 'user_permissions', 'user_activities',
            'product_variants', 'product_specifications',
            'order_statuses', 'invoice_statuses',
            
            # Tables techniques avancées
            'migrations', 'schema_versions', 'database_versions',
            'api_keys', 'api_logs', 'api_quotas',
            'sessions', 'tokens', 'refresh_tokens',
            'webhooks', 'integrations', 'external_apis',
            'backups', 'exports', 'imports',
            'monitoring', 'health_checks', 'performance_metrics'
        ]
        
        discovered_tables.update(common_patterns)
        
        # Stratégie 2: Variations basées sur votre table principale
        print("🔄 Stratégie 2: Variations autour de pieces_relation_type...")
        base_variations = [
            'pieces', 'piece', 'parts', 'part', 'components', 'component',
            'relations', 'relation', 'relationships', 'relationship',
            'types', 'type', 'categories', 'category',
            'pieces_types', 'pieces_categories', 'pieces_parts',
            'piece_types', 'piece_categories', 'piece_relations',
            'relation_pieces', 'relation_types', 'relation_categories',
            'type_pieces', 'type_relations', 'type_mappings',
            'pieces_mapping', 'pieces_hierarchy', 'pieces_structure',
            'pieces_specifications', 'pieces_attributes', 'pieces_properties'
        ]
        
        discovered_tables.update(base_variations)
        
        # Stratégie 3: Test systématique avec patterns
        print("🎯 Stratégie 3: Test systématique d'existence...")
        
        existing_tables = []
        test_count = 0
        found_count = 0
        
        for table_name in discovered_tables:
            test_count += 1
            try:
                response = self.session.get(
                    f"{self.supabase_url}/rest/v1/{table_name}?select=*&limit=1",
                    timeout=5
                )
                
                if response.status_code in [200, 206]:
                    found_count += 1
                    existing_tables.append(table_name)
                    
                    # Essayer de récupérer le nombre d'enregistrements
                    count_header = response.headers.get('Content-Range', '')
                    if '/' in count_header:
                        total_count = int(count_header.split('/')[-1])
                        status = "🔥" if total_count > 100000 else "📊" if total_count > 1000 else "📋"
                        print(f"   {status} {table_name}: {total_count:,} enregistrements")
                    else:
                        print(f"   ✅ {table_name}: Accessible")
                
                # Petite pause pour éviter la surcharge
                if test_count % 20 == 0:
                    time.sleep(0.5)
                    print(f"      ... testé {test_count} tables, trouvé {found_count}")
                else:
                    time.sleep(0.05)
                    
            except Exception as e:
                continue  # Table n'existe pas ou erreur d'accès
        
        self.all_tables = existing_tables
        
        print(f"\n📊 RÉSULTAT DÉCOUVERTE:")
        print(f"   🔍 Tables testées: {test_count}")
        print(f"   ✅ Tables trouvées: {found_count}")
        print(f"   📋 Tables accessibles: {len(self.all_tables)}")
        
        if not self.all_tables:
            print("❌ Aucune table accessible trouvée!")
            return False
        
        # Classement initial par taille estimée
        self.classify_tables_by_size()
        
        return True
    
    def classify_tables_by_size(self):
        """Classifie les tables par taille pour prioriser l'audit"""
        print(f"\n🏷️ CLASSIFICATION DES TABLES PAR TAILLE")
        print("-" * 40)
        
        large_tables = []
        medium_tables = []
        small_tables = []
        empty_tables = []
        error_tables = []
        
        for table_name in self.all_tables:
            try:
                response = self.session.get(
                    f"{self.supabase_url}/rest/v1/{table_name}?select=*&limit=1"
                )
                
                if response.status_code in [200, 206]:
                    count_header = response.headers.get('Content-Range', '')
                    
                    if '/' in count_header:
                        total_count = int(count_header.split('/')[-1])
                        
                        if total_count == 0:
                            empty_tables.append(table_name)
                        elif total_count > 1000000:  # > 1M
                            large_tables.append((table_name, total_count))
                        elif total_count > 10000:    # > 10K
                            medium_tables.append((table_name, total_count))
                        else:                        # <= 10K
                            small_tables.append((table_name, total_count))
                    else:
                        small_tables.append((table_name, "?"))
                
                else:
                    error_tables.append(table_name)
                    
                time.sleep(0.02)
                
            except Exception as e:
                error_tables.append(table_name)
        
        # Trier par taille décroissante
        large_tables.sort(key=lambda x: x[1], reverse=True)
        medium_tables.sort(key=lambda x: x[1] if isinstance(x[1], int) else 0, reverse=True)
        
        # Stocker la classification
        self.critical_tables = [t[0] for t in large_tables[:10]]  # Top 10 grandes tables
        
        print(f"🔥 Tables volumineuses (>1M): {len(large_tables)}")
        for table, count in large_tables[:5]:
            print(f"   • {table}: {count:,}")
        
        print(f"📊 Tables moyennes (>10K): {len(medium_tables)}")
        for table, count in medium_tables[:3]:
            if isinstance(count, int):
                print(f"   • {table}: {count:,}")
        
        print(f"📋 Tables petites (≤10K): {len(small_tables)}")
        print(f"🗑️ Tables vides: {len(empty_tables)}")
        print(f"❌ Tables inaccessibles: {len(error_tables)}")
        
        # Stocker les métadonnées
        self.table_metadata.update({
            'large_tables': large_tables,
            'medium_tables': medium_tables,
            'small_tables': small_tables,
            'empty_tables': empty_tables,
            'error_tables': error_tables
        })
    
    def parallel_table_audit(self, max_workers=5):
        """Audit parallélisé et optimisé des tables critiques"""
        print(f"\n🔥 AUDIT PARALLÉLISÉ DES TABLES CRITIQUES")
        print("=" * 60)
        
        if not self.critical_tables:
            print("ℹ️ Aucune table critique à auditer")
            return True
        
        print(f"🚀 Audit de {len(self.critical_tables)} tables critiques en parallèle...")
        print(f"⚙️ Workers: {max_workers}")
        
        def audit_single_critical_table(table_name):
            """Audit approfondi d'une table critique"""
            result = {
                'table': table_name,
                'status': 'error',
                'timestamp': datetime.now().isoformat()
            }
            
            try:
                # 1. Statistiques de base
                response = self.session.get(
                    f"{self.supabase_url}/rest/v1/{table_name}?select=*&limit=1"
                )
                
                if response.status_code not in [200, 206]:
                    result['error'] = f"HTTP {response.status_code}"
                    return result
                
                # Nombre total d'enregistrements
                count_header = response.headers.get('Content-Range', '')
                total_count = int(count_header.split('/')[-1]) if '/' in count_header else 0
                
                # 2. Échantillon pour analyse structure
                sample_response = self.session.get(
                    f"{self.supabase_url}/rest/v1/{table_name}?select=*&limit=50"
                )
                
                if sample_response.status_code in [200, 206]:
                    sample_data = sample_response.json()
                    
                    if sample_data:
                        # Analyser la structure
                        first_record = sample_data[0]
                        columns = list(first_record.keys())
                        
                        # Types de données
                        column_types = {}
                        null_stats = {}
                        
                        for col in columns:
                            # Types basés sur échantillon
                            values = [r.get(col) for r in sample_data if r.get(col) is not None]
                            null_count = len([r for r in sample_data if r.get(col) is None])
                            
                            if values:
                                sample_val = values[0]
                                column_types[col] = type(sample_val).__name__
                            else:
                                column_types[col] = 'null'
                            
                            null_percentage = (null_count / len(sample_data)) * 100
                            null_stats[col] = {
                                'null_count_sample': null_count,
                                'null_percentage_sample': null_percentage
                            }
                        
                        # 3. Analyse des clés et relations potentielles
                        potential_keys = []
                        foreign_keys = []
                        
                        for col in columns:
                            col_lower = col.lower()
                            if col_lower == 'id' or col_lower.endswith('_id'):
                                if col_lower == 'id':
                                    potential_keys.append(col)
                                else:
                                    foreign_keys.append(col)
                        
                        # 4. Test de performance simple
                        start_time = time.time()
                        perf_response = self.session.get(
                            f"{self.supabase_url}/rest/v1/{table_name}?select=*&limit=10"
                        )
                        query_time = time.time() - start_time
                        
                        result = {
                            'table': table_name,
                            'status': 'success',
                            'record_count': total_count,
                            'column_count': len(columns),
                            'columns': columns,
                            'column_types': column_types,
                            'null_stats': null_stats,
                            'potential_keys': potential_keys,
                            'foreign_keys': foreign_keys,
                            'sample_size': len(sample_data),
                            'query_performance': query_time,
                            'timestamp': datetime.now().isoformat()
                        }
                        
                        # Thread-safe logging
                        with self.lock:
                            perf_status = "🟢" if query_time < 0.5 else "🟡" if query_time < 1.0 else "🔴"
                            print(f"   ✅ {table_name}: {total_count:,} rows, {len(columns)} cols, {perf_status} {query_time:.3f}s")
                    
                    else:
                        result['error'] = "Table vide"
                        with self.lock:
                            print(f"   ⚠️ {table_name}: Table vide")
                
                else:
                    result['error'] = f"Sample failed: HTTP {sample_response.status_code}"
                    with self.lock:
                        print(f"   ❌ {table_name}: Erreur échantillon")
                
                return result
                
            except Exception as e:
                result['error'] = str(e)
                with self.lock:
                    print(f"   ❌ {table_name}: Exception - {str(e)[:50]}")
                return result
        
        # Exécution parallèle
        audit_results = []
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Soumettre toutes les tâches
            future_to_table = {
                executor.submit(audit_single_critical_table, table): table 
                for table in self.critical_tables
            }
            
            # Collecter les résultats au fur et à mesure
            for future in as_completed(future_to_table):
                table_name = future_to_table[future]
                try:
                    result = future.result(timeout=30)  # 30s timeout par table
                    audit_results.append(result)
                except Exception as e:
                    audit_results.append({
                        'table': table_name,
                        'status': 'timeout',
                        'error': str(e),
                        'timestamp': datetime.now().isoformat()
                    })
                    with self.lock:
                        print(f"   ⏰ {table_name}: Timeout")
        
        total_time = time.time() - start_time
        
        # Analyser les résultats
        successful_audits = [r for r in audit_results if r['status'] == 'success']
        failed_audits = [r for r in audit_results if r['status'] != 'success']
        
        print(f"\n📊 RÉSULTATS AUDIT PARALLÈLE:")
        print(f"   ⏱️ Temps total: {total_time:.2f}s")
        print(f"   ✅ Audits réussis: {len(successful_audits)}/{len(audit_results)}")
        print(f"   ❌ Audits échoués: {len(failed_audits)}")
        
        if successful_audits:
            total_records = sum(r['record_count'] for r in successful_audits)
            avg_columns = sum(r['column_count'] for r in successful_audits) / len(successful_audits)
            avg_performance = sum(r['query_performance'] for r in successful_audits) / len(successful_audits)
            
            print(f"   📈 Total enregistrements auditées: {total_records:,}")
            print(f"   📊 Moyenne colonnes/table: {avg_columns:.1f}")
            print(f"   ⚡ Performance moyenne: {avg_performance:.3f}s")
        
        # Stocker les résultats
        self.audit_results['parallel_critical_audit'] = {
            'total_time': total_time,
            'successful_count': len(successful_audits),
            'failed_count': len(failed_audits),
            'results': audit_results,
            'max_workers': max_workers
        }
        
        return True
    
    def analyze_inter_table_relationships(self):
        """Analyse avancée des relations entre toutes les tables"""
        print(f"\n🔗 ANALYSE DES RELATIONS INTER-TABLES")
        print("=" * 60)
        
        relationships = {
            'foreign_key_patterns': [],
            'table_families': defaultdict(list),
            'naming_patterns': defaultdict(list),
            'size_correlations': [],
            'potential_hierarchies': []
        }
        
        print("🔍 Recherche de patterns de relations...")
        
        # 1. Analyse des noms de tables pour identifier les familles
        for table_name in self.all_tables:
            # Familles par préfixe
            if '_' in table_name:
                prefix = table_name.split('_')[0]
                relationships['table_families'][prefix].append(table_name)
            
            # Patterns de nommage
            if table_name.endswith('_type') or table_name.endswith('_types'):
                relationships['naming_patterns']['type_tables'].append(table_name)
            elif table_name.endswith('_log') or table_name.endswith('_logs'):
                relationships['naming_patterns']['log_tables'].append(table_name)
            elif table_name.endswith('_config') or table_name.endswith('_configuration'):
                relationships['naming_patterns']['config_tables'].append(table_name)
            elif 'user' in table_name.lower():
                relationships['naming_patterns']['user_related'].append(table_name)
        
        # 2. Analyse des clés étrangères potentielles (depuis l'audit parallèle)
        if 'parallel_critical_audit' in self.audit_results:
            critical_results = self.audit_results['parallel_critical_audit']['results']
            
            for result in critical_results:
                if result['status'] == 'success' and 'foreign_keys' in result:
                    table_name = result['table']
                    
                    for fk_col in result['foreign_keys']:
                        # Extraire la table de référence probable
                        if fk_col.lower().endswith('_id'):
                            ref_table = fk_col[:-3].lower()  # Enlever '_id'
                            
                            # Vérifier si cette table existe
                            possible_refs = [
                                ref_table,
                                ref_table + 's',  # Pluriel
                                ref_table + 'es', # Pluriel 2
                                ref_table.rstrip('s')  # Singulier
                            ]
                            
                            for possible_ref in possible_refs:
                                if possible_ref in [t.lower() for t in self.all_tables]:
                                    relationships['foreign_key_patterns'].append({
                                        'from_table': table_name,
                                        'from_column': fk_col,
                                        'to_table': possible_ref,
                                        'confidence': 'medium'
                                    })
                                    break
        
        # 3. Corrélations de taille (tables liées ont souvent des tailles proportionnelles)
        if self.table_metadata:
            large_tables = self.table_metadata.get('large_tables', [])
            medium_tables = self.table_metadata.get('medium_tables', [])
            
            # Chercher les tables avec des ratios de taille intéressants
            all_sized_tables = large_tables + medium_tables
            
            for i, (table1, count1) in enumerate(all_sized_tables):
                for table2, count2 in all_sized_tables[i+1:]:
                    if isinstance(count1, int) and isinstance(count2, int):
                        ratio = max(count1, count2) / min(count1, count2)
                        
                        # Si les tables ont des tailles dans le même ordre de grandeur
                        if 1 < ratio < 10:
                            relationships['size_correlations'].append({
                                'table1': table1,
                                'table2': table2,
                                'count1': count1,
                                'count2': count2,
                                'ratio': ratio
                            })
        
        # Afficher les résultats
        print(f"📊 FAMILLES DE TABLES DÉTECTÉES:")
        for family, tables in relationships['table_families'].items():
            if len(tables) >= 2:
                print(f"   📦 {family}: {len(tables)} tables")
                for table in tables[:5]:
                    print(f"     • {table}")
                if len(tables) > 5:
                    print(f"     ... et {len(tables) - 5} autres")
        
        print(f"\n🔗 RELATIONS POTENTIELLES:")
        fk_count = len(relationships['foreign_key_patterns'])
        print(f"   🔑 Clés étrangères détectées: {fk_count}")
        
        for fk in relationships['foreign_key_patterns'][:10]:
            print(f"     {fk['from_table']}.{fk['from_column']} → {fk['to_table']}")
        
        if fk_count > 10:
            print(f"     ... et {fk_count - 10} autres relations")
        
        print(f"\n📊 PATTERNS DE NOMMAGE:")
        for pattern_type, tables in relationships['naming_patterns'].items():
            if tables:
                print(f"   {pattern_type}: {len(tables)} tables")
        
        # Stocker les résultats
        self.audit_results['relationships'] = {
            'foreign_key_patterns': relationships['foreign_key_patterns'],
            'table_families': dict(relationships['table_families']),
            'naming_patterns': dict(relationships['naming_patterns']),
            'size_correlations': relationships['size_correlations'][:20]  # Top 20
        }
        
        return True
    
    def generate_intelligent_report(self):
        """Génère un rapport complet avec recommandations intelligentes"""
        print(f"\n📋 GÉNÉRATION DU RAPPORT INTELLIGENT")
        print("=" * 60)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"advanced_database_audit_{timestamp}.md"
        
        try:
            with open(report_filename, 'w', encoding='utf-8') as f:
                f.write("# 🚀 AUDIT AVANCÉ GLOBAL - BASE DE DONNÉES SUPABASE\n\n")
                f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**Scope:** Analyse complète de {len(self.all_tables)} tables\n")
                f.write(f"**Méthode:** API REST + Audit parallélisé\n")
                f.write(f"**Version:** Advanced Database Auditor v2.0\n\n")
                
                # 📊 DASHBOARD EXÉCUTIF
                f.write("## 🎯 DASHBOARD EXÉCUTIF\n\n")
                
                # Métriques clés
                total_records = 0
                if self.table_metadata:
                    all_sized = (self.table_metadata.get('large_tables', []) + 
                               self.table_metadata.get('medium_tables', []) + 
                               self.table_metadata.get('small_tables', []))
                    total_records = sum(count for _, count in all_sized if isinstance(count, int))
                
                f.write("### 📊 Métriques Clés\n\n")
                f.write(f"| Métrique | Valeur |\n")
                f.write(f"|----------|--------|\n")
                f.write(f"| **📋 Tables totales** | {len(self.all_tables)} |\n")
                f.write(f"| **🔥 Tables critiques** | {len(self.critical_tables)} |\n")
                f.write(f"| **📈 Enregistrements totaux** | {total_records:,} |\n")
                
                if self.table_metadata:
                    f.write(f"| **🗑️ Tables vides** | {len(self.table_metadata.get('empty_tables', []))} |\n")
                    f.write(f"| **❌ Tables inaccessibles** | {len(self.table_metadata.get('error_tables', []))} |\n")
                
                # Score de santé global
                health_score = self.calculate_health_score()
                health_emoji = "🟢" if health_score >= 85 else "🟡" if health_score >= 70 else "🟠" if health_score >= 50 else "🔴"
                f.write(f"| **{health_emoji} Score de santé** | {health_score}/100 |\n\n")
                
                # 🏗️ ARCHITECTURE DE DONNÉES
                f.write("## 🏗️ ARCHITECTURE DE DONNÉES\n\n")
                
                if 'relationships' in self.audit_results:
                    rel = self.audit_results['relationships']
                    
                    f.write("### 📦 Familles de Tables\n\n")
                    for family, tables in rel.get('table_families', {}).items():
                        if len(tables) >= 2:
                            f.write(f"- **{family}** ({len(tables)} tables): {', '.join(tables[:5])}")
                            if len(tables) > 5:
                                f.write(f" ... +{len(tables) - 5}")
                            f.write("\n")
                    
                    f.write("\n### 🔗 Relations Détectées\n\n")
                    fk_patterns = rel.get('foreign_key_patterns', [])
                    f.write(f"**{len(fk_patterns)} relations potentielles identifiées**\n\n")
                    
                    if fk_patterns:
                        f.write("| Table Source | Colonne | Table Cible | Confiance |\n")
                        f.write("|--------------|---------|-------------|----------|\n")
                        for fk in fk_patterns[:15]:
                            conf_emoji = "🟢" if fk.get('confidence') == 'high' else "🟡"
                            f.write(f"| `{fk['from_table']}` | `{fk['from_column']}` | `{fk['to_table']}` | {conf_emoji} {fk.get('confidence', 'medium')} |\n")
                        
                        if len(fk_patterns) > 15:
                            f.write(f"\n*... et {len(fk_patterns) - 15} autres relations*\n")
                
                # 🔥 TABLES CRITIQUES
                f.write("\n## 🔥 ANALYSE DES TABLES CRITIQUES\n\n")
                
                if 'parallel_critical_audit' in self.audit_results:
                    crit_audit = self.audit_results['parallel_critical_audit']
                    successful = [r for r in crit_audit['results'] if r['status'] == 'success']
                    
                    f.write(f"**Audit parallélisé** de {crit_audit['successful_count']} tables en {crit_audit['total_time']:.2f}s\n\n")
                    
                    if successful:
                        f.write("### 📊 Top Tables par Volume\n\n")
                        f.write("| Table | Enregistrements | Colonnes | Performance | Status |\n")
                        f.write("|-------|-----------------|----------|-------------|--------|\n")
                        
                        sorted_tables = sorted(successful, key=lambda x: x['record_count'], reverse=True)
                        for result in sorted_tables[:10]:
                            perf = result['query_performance']
                            perf_emoji = "🟢" if perf < 0.5 else "🟡" if perf < 1.0 else "🔴"
                            
                            f.write(f"| `{result['table']}` | {result['record_count']:,} | {result['column_count']} | {perf_emoji} {perf:.3f}s | ✅ |\n")
                        
                        # Analyse des performances
                        avg_perf = sum(r['query_performance'] for r in successful) / len(successful)
                        f.write(f"\n**Performance moyenne:** {avg_perf:.3f}s par requête\n")
                
                # 📈 RECOMMANDATIONS INTELLIGENTES
                f.write("\n## 💡 RECOMMANDATIONS INTELLIGENTES\n\n")
                
                recommendations = self.generate_smart_recommendations()
                
                for category, recs in recommendations.items():
                    if recs:
                        f.write(f"### {category}\n\n")
                        for rec in recs:
                            f.write(f"- {rec}\n")
                        f.write("\n")
                
                # 🔧 ANNEXES TECHNIQUES
                f.write("## 🔧 ANNEXES TECHNIQUES\n\n")
                
                f.write("### 📋 Liste Complète des Tables\n\n")
                for i, table in enumerate(sorted(self.all_tables), 1):
                    f.write(f"{i:2d}. `{table}`\n")
                
                f.write("\n### 📊 Données Brutes\n\n")
                f.write("```json\n")
                f.write(json.dumps({
                    'table_metadata': self.table_metadata,
                    'audit_results': self.audit_results
                }, indent=2, default=str))
                f.write("\n```\n")
            
            print(f"✅ Rapport intelligent généré: {report_filename}")
            return report_filename
            
        except Exception as e:
            print(f"❌ Erreur génération rapport: {e}")
            return None
    
    def calculate_health_score(self):
        """Calcule un score de santé global intelligent"""
        score = 0
        max_score = 100
        
        # Critère 1: Accessibilité des tables (25 points)
        if self.table_metadata:
            total_tables = len(self.all_tables) + len(self.table_metadata.get('error_tables', []))
            if total_tables > 0:
                accessibility = len(self.all_tables) / total_tables
                score += int(accessibility * 25)
        
        # Critère 2: Utilisation des tables (25 points)
        if self.table_metadata:
            empty_tables = len(self.table_metadata.get('empty_tables', []))
            total_accessible = len(self.all_tables)
            if total_accessible > 0:
                utilization = 1 - (empty_tables / total_accessible)
                score += int(utilization * 25)
        
        # Critère 3: Performance (25 points)
        if 'parallel_critical_audit' in self.audit_results:
            results = self.audit_results['parallel_critical_audit']['results']
            successful = [r for r in results if r['status'] == 'success']
            
            if successful:
                avg_perf = sum(r['query_performance'] for r in successful) / len(successful)
                if avg_perf < 0.3:
                    score += 25
                elif avg_perf < 0.7:
                    score += 20
                elif avg_perf < 1.5:
                    score += 15
                else:
                    score += 10
        
        # Critère 4: Structure et relations (25 points)
        if 'relationships' in self.audit_results:
            rel = self.audit_results['relationships']
            fk_count = len(rel.get('foreign_key_patterns', []))
            families = len([f for f in rel.get('table_families', {}).values() if len(f) >= 2])
            
            if fk_count > 10 and families > 3:
                score += 25
            elif fk_count > 5 and families > 1:
                score += 20
            elif fk_count > 0 or families > 0:
                score += 15
            else:
                score += 10
        
        return min(score, max_score)
    
    def generate_smart_recommendations(self):
        """Génère des recommandations intelligentes basées sur l'audit"""
        recommendations = {
            "🎯 Prioritaires": [],
            "📈 Optimisations": [],
            "🧹 Maintenance": [],
            "🔒 Sécurité": [],
            "📊 Monitoring": []
        }
        
        # Analyse pour recommandations prioritaires
        if self.table_metadata:
            empty_count = len(self.table_metadata.get('empty_tables', []))
            if empty_count > 10:
                recommendations["🎯 Prioritaires"].append(
                    f"🗑️ **{empty_count} tables vides** détectées - Audit pour suppression recommandé"
                )
            
            error_count = len(self.table_metadata.get('error_tables', []))
            if error_count > 5:
                recommendations["🔒 Sécurité"].append(
                    f"❌ **{error_count} tables inaccessibles** - Vérifier les permissions"
                )
        
        # Analyse des performances
        if 'parallel_critical_audit' in self.audit_results:
            results = self.audit_results['parallel_critical_audit']['results']
            successful = [r for r in results if r['status'] == 'success']
            
            if successful:
                slow_tables = [r for r in successful if r['query_performance'] > 1.0]
                if slow_tables:
                    recommendations["📈 Optimisations"].append(
                        f"⚡ **{len(slow_tables)} tables lentes** (>1s) - Optimisation index recommandée"
                    )
                
                large_tables = [r for r in successful if r['record_count'] > 10000000]
                if large_tables:
                    recommendations["📊 Monitoring"].append(
                        f"📊 **{len(large_tables)} tables très volumineuses** (>10M) - Monitoring spécial requis"
                    )
        
        # Recommandations de maintenance
        recommendations["🧹 Maintenance"].extend([
            "🔄 **Audit mensuel** des tables critiques recommandé",
            "📈 **Surveillance continue** des performances",
            "🔍 **Audit SQL direct** quand accès PostgreSQL disponible"
        ])
        
        # Recommandations de monitoring
        recommendations["📊 Monitoring"].extend([
            "📊 **Dashboard de métriques** pour tables critiques",
            "⚠️ **Alertes automatiques** sur croissance anormale",
            "📈 **Historique des performances** à maintenir"
        ])
        
        return recommendations
    
    def run_advanced_audit(self):
        """Lance l'audit avancé complet avec toutes les optimisations"""
        print("🚀 AUDIT AVANCÉ GLOBAL DE LA BASE DE DONNÉES SUPABASE")
        print("=" * 80)
        print(f"Démarrage: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("Objectif: Analyse intelligente et complète de TOUTES les tables\n")
        
        start_time = time.time()
        success_count = 0
        total_phases = 4
        
        # Phase 1: Découverte intelligente
        print("🔍 PHASE 1: DÉCOUVERTE INTELLIGENTE")
        if self.smart_table_discovery():
            success_count += 1
            print(f"✅ Phase 1 réussie - {len(self.all_tables)} tables découvertes")
        else:
            print("❌ Phase 1 échouée - Arrêt de l'audit")
            return
        
        # Phase 2: Audit parallélisé
        print(f"\n🔥 PHASE 2: AUDIT PARALLÉLISÉ")
        if self.parallel_table_audit():
            success_count += 1
            print("✅ Phase 2 réussie - Tables critiques auditées")
        
        # Phase 3: Analyse des relations
        print(f"\n🔗 PHASE 3: ANALYSE DES RELATIONS")
        if self.analyze_inter_table_relationships():
            success_count += 1
            print("✅ Phase 3 réussie - Relations analysées")
        
        # Phase 4: Rapport intelligent
        print(f"\n📋 PHASE 4: RAPPORT INTELLIGENT")
        report_file = self.generate_intelligent_report()
        if report_file:
            success_count += 1
            print("✅ Phase 4 réussie - Rapport généré")
        
        total_time = time.time() - start_time
        
        # Résumé final
        print(f"\n🎯 AUDIT AVANCÉ TERMINÉ")
        print("=" * 50)
        print(f"✅ Phases réussies: {success_count}/{total_phases}")
        print(f"📋 Tables analysées: {len(self.all_tables)}")
        print(f"🔥 Tables critiques: {len(self.critical_tables)}")
        print(f"⏱️ Temps total: {total_time:.2f}s")
        
        if report_file:
            print(f"📄 Rapport: {report_file}")
        
        health_score = self.calculate_health_score()
        health_emoji = "🟢" if health_score >= 85 else "🟡" if health_score >= 70 else "🟠" if health_score >= 50 else "🔴"
        print(f"{health_emoji} Score de santé global: {health_score}/100")
        
        print(f"⏰ Fin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Résumé des découvertes principales
        if self.table_metadata:
            large_count = len(self.table_metadata.get('large_tables', []))
            empty_count = len(self.table_metadata.get('empty_tables', []))
            
            print(f"\n📊 DÉCOUVERTES PRINCIPALES:")
            print(f"   🔥 Tables volumineuses (>1M): {large_count}")
            print(f"   🗑️ Tables vides: {empty_count}")
            
            if 'relationships' in self.audit_results:
                fk_count = len(self.audit_results['relationships'].get('foreign_key_patterns', []))
                families = len(self.audit_results['relationships'].get('table_families', {}))
                print(f"   🔗 Relations détectées: {fk_count}")
                print(f"   📦 Familles de tables: {families}")

def main():
    auditor = AdvancedDatabaseAuditor()
    auditor.run_advanced_audit()

if __name__ == "__main__":
    main()
    
    def audit_table_overview(self):
        """Audit global optimisé de toutes les tables"""
        print("\n� AUDIT GLOBAL OPTIMISÉ DES TABLES")
        print("=" * 60)
        
        if not self.all_tables:
            print("❌ Aucune table à auditer")
            return False
        
        print(f"📊 Analyse optimisée de {len(self.all_tables)} tables...")
        
        # Les métadonnées ont déjà été collectées dans classify_tables_by_size
        # On utilise ces données pour l'overview
        
        if self.table_metadata:
            large_tables = self.table_metadata.get('large_tables', [])
            medium_tables = self.table_metadata.get('medium_tables', [])
            small_tables = self.table_metadata.get('small_tables', [])
            empty_tables = self.table_metadata.get('empty_tables', [])
            
            total_records = sum(count for _, count in large_tables + medium_tables if isinstance(count, int))
            total_records += sum(count for _, count in small_tables if isinstance(count, int))
            
            print(f"\n📊 RÉSUMÉ OPTIMISÉ:")
            print(f"   📋 Tables analysées: {len(self.all_tables)}")
            print(f"   📊 Total enregistrements: {total_records:,}")
            print(f"   � Tables volumineuses (>1M): {len(large_tables)}")
            print(f"   � Tables moyennes (>10K): {len(medium_tables)}")
            print(f"   📋 Tables petites (≤10K): {len(small_tables)}")
            print(f"   🗑️ Tables vides: {len(empty_tables)}")
            
            # Stocker dans audit_results
            self.audit_results['optimized_overview'] = {
                'total_tables': len(self.all_tables),
                'total_records': total_records,
                'large_tables_count': len(large_tables),
                'medium_tables_count': len(medium_tables),
                'small_tables_count': len(small_tables),
                'empty_tables_count': len(empty_tables)
            }
        
        return True
    
    def audit_critical_tables(self):
        """Audit approfondi des tables critiques"""
        print("\n🔍 AUDIT 2: TABLES CRITIQUES (VOLUMINEUSES)")
        print("=" * 60)
        
        # Identifier les tables avec le plus de données
        if 'overview' not in self.audit_results:
            print("❌ Audit overview requis en premier")
            return False
        
        large_tables = self.audit_results['overview']['large_tables']
        
        if not large_tables:
            print("ℹ️ Aucune table volumineuse détectée")
            return True
        
        critical_analysis = {}
        
        # Analyser les 5 plus grosses tables
        top_tables = sorted(large_tables, key=lambda x: x[1], reverse=True)[:5]
        
        for table_name, record_count in top_tables:
            print(f"\n🔍 ANALYSE DÉTAILLÉE: {table_name}")
            print(f"📊 {record_count:,} enregistrements")
            print("-" * 40)
            
            try:
                # Échantillon pour analyse
                response = self.session.get(f"{self.supabase_url}/rest/v1/{table_name}?select=*&limit=100")
                
                if response.status_code in [200, 206]:
                    sample_data = response.json()
                    
                    if sample_data:
                        # Analyser la structure
                        first_record = sample_data[0]
                        columns = list(first_record.keys())
                        
                        print(f"   📋 Colonnes ({len(columns)}): {', '.join(columns[:10])}")
                        if len(columns) > 10:
                            print(f"       ... et {len(columns) - 10} autres")
                        
                        # Analyser les types de données
                        column_types = {}
                        null_counts = {}
                        
                        for col in columns:
                            values = [r.get(col) for r in sample_data if r.get(col) is not None]
                            null_count = len([r for r in sample_data if r.get(col) is None])
                            
                            if values:
                                sample_val = values[0]
                                column_types[col] = type(sample_val).__name__
                            else:
                                column_types[col] = 'null'
                            
                            null_counts[col] = (null_count / len(sample_data)) * 100
                        
                        # Colonnes avec beaucoup de nulls
                        high_null_cols = [col for col, pct in null_counts.items() if pct > 50]
                        if high_null_cols:
                            print(f"   ⚠️ Colonnes avec >50% nulls: {', '.join(high_null_cols[:5])}")
                        
                        # Détection de clés potentielles
                        potential_keys = []
                        for col in columns:
                            if 'id' in col.lower() and column_types.get(col) in ['int', 'str']:
                                potential_keys.append(col)
                        
                        if potential_keys:
                            print(f"   🔑 Clés potentielles: {', '.join(potential_keys[:5])}")
                        
                        critical_analysis[table_name] = {
                            'record_count': record_count,
                            'column_count': len(columns),
                            'column_types': column_types,
                            'high_null_columns': high_null_cols,
                            'potential_keys': potential_keys,
                            'sample_size': len(sample_data)
                        }
                    
                    else:
                        print("   ⚠️ Table vide malgré le comptage")
                
                else:
                    print(f"   ❌ Erreur accès: {response.status_code}")
                
            except Exception as e:
                print(f"   ❌ Erreur analyse: {e}")
        
        self.audit_results['critical_tables'] = critical_analysis
        return True
    
    def audit_data_relationships(self):
        """Audit des relations entre tables"""
        print("\n🔍 AUDIT 3: RELATIONS ENTRE TABLES")
        print("=" * 50)
        
        if 'overview' not in self.audit_results:
            print("❌ Audit overview requis en premier")
            return False
        
        table_stats = self.audit_results['overview']['table_stats']
        relationships = {}
        
        print("🔗 Analyse des relations potentielles...")
        
        # Rechercher les colonnes avec des patterns de clés étrangères
        foreign_key_patterns = []
        
        for table_name, stats in table_stats.items():
            if stats.get('columns'):
                for col in stats['columns']:
                    col_lower = col.lower()
                    
                    # Patterns de clés étrangères
                    if col_lower.endswith('_id') and col_lower != 'id':
                        potential_ref_table = col_lower[:-3]  # Enlever '_id'
                        foreign_key_patterns.append({
                            'from_table': table_name,
                            'column': col,
                            'potential_ref_table': potential_ref_table
                        })
        
        print(f"   🔍 {len(foreign_key_patterns)} relations potentielles détectées")
        
        # Grouper par table de référence potentielle
        ref_groups = defaultdict(list)
        for fk in foreign_key_patterns:
            ref_groups[fk['potential_ref_table']].append(fk)
        
        # Afficher les groupes les plus probables
        print(f"\n🔗 RELATIONS POTENTIELLES:")
        for ref_table, fks in ref_groups.items():
            if len(fks) >= 2:  # Au moins 2 tables référencent cette table
                print(f"   📊 '{ref_table}' potentiellement référencée par:")
                for fk in fks[:5]:  # Top 5
                    print(f"     • {fk['from_table']}.{fk['column']}")
                if len(fks) > 5:
                    print(f"     ... et {len(fks) - 5} autres")
        
        # Analyser les tables avec des noms similaires
        print(f"\n🔗 FAMILLES DE TABLES:")
        table_families = defaultdict(list)
        
        for table_name in self.all_tables:
            # Extraire le préfixe (ex: "piece" de "pieces_relation_type")
            if '_' in table_name:
                prefix = table_name.split('_')[0]
                table_families[prefix].append(table_name)
        
        for family, tables in table_families.items():
            if len(tables) >= 2:
                print(f"   📦 Famille '{family}': {', '.join(tables[:5])}")
                if len(tables) > 5:
                    print(f"       ... et {len(tables) - 5} autres")
        
        self.audit_results['relationships'] = {
            'foreign_key_patterns': foreign_key_patterns,
            'reference_groups': dict(ref_groups),
            'table_families': dict(table_families)
        }
        
        return True
    
    def audit_system_health(self):
        """Audit de santé générale du système"""
        print("\n🔍 AUDIT 4: SANTÉ GÉNÉRALE DU SYSTÈME")
        print("=" * 50)
        
        health_metrics = {}
        
        # Test de performance globale
        print("⚡ Test de performance globale...")
        start_time = time.time()
        
        successful_queries = 0
        failed_queries = 0
        total_response_time = 0
        
        # Tester l'accès à chaque table
        for table_name in self.all_tables[:10]:  # Tester les 10 premières
            try:
                query_start = time.time()
                response = self.session.get(f"{self.supabase_url}/rest/v1/{table_name}?select=*&limit=1")
                query_time = time.time() - query_start
                
                if response.status_code in [200, 206]:
                    successful_queries += 1
                    total_response_time += query_time
                else:
                    failed_queries += 1
                    
            except Exception as e:
                failed_queries += 1
        
        total_time = time.time() - start_time
        avg_response_time = total_response_time / successful_queries if successful_queries > 0 else 0
        
        print(f"   ✅ Requêtes réussies: {successful_queries}")
        print(f"   ❌ Requêtes échouées: {failed_queries}")
        print(f"   ⏱️ Temps de réponse moyen: {avg_response_time:.3f}s")
        print(f"   🚀 Temps total test: {total_time:.3f}s")
        
        # Analyse de la distribution des données
        if 'overview' in self.audit_results:
            total_records = self.audit_results['overview']['total_records']
            total_tables = self.audit_results['overview']['total_tables']
            large_tables_count = len(self.audit_results['overview']['large_tables'])
            empty_tables_count = len(self.audit_results['overview']['empty_tables'])
            
            # Métriques de santé
            health_score = 0
            max_score = 100
            
            # Critères de scoring
            if successful_queries / (successful_queries + failed_queries) > 0.9:
                health_score += 25  # Accessibilité
            
            if avg_response_time < 0.5:
                health_score += 25  # Performance
            elif avg_response_time < 1.0:
                health_score += 15
            
            if empty_tables_count / total_tables < 0.3:
                health_score += 25  # Utilisation des tables
            elif empty_tables_count / total_tables < 0.5:
                health_score += 15
            
            if total_records > 100000:
                health_score += 25  # Volume de données
            elif total_records > 10000:
                health_score += 15
            
            print(f"\n📊 SCORE DE SANTÉ: {health_score}/{max_score}")
            
            if health_score >= 80:
                print("   🟢 Excellent")
            elif health_score >= 60:
                print("   🟡 Bon")
            elif health_score >= 40:
                print("   🟠 Acceptable")
            else:
                print("   🔴 Nécessite attention")
        
        health_metrics = {
            'successful_queries': successful_queries,
            'failed_queries': failed_queries,
            'avg_response_time': avg_response_time,
            'total_test_time': total_time,
            'health_score': health_score if 'health_score' in locals() else 0
        }
        
        self.audit_results['system_health'] = health_metrics
        return True
    
    def generate_full_database_report(self):
        """Génère un rapport complet de toute la base"""
        print("\n📋 GÉNÉRATION DU RAPPORT COMPLET")
        print("=" * 50)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"full_database_audit_{timestamp}.md"
        
        try:
            with open(report_filename, 'w', encoding='utf-8') as f:
                f.write("# 🔍 AUDIT COMPLET BASE DE DONNÉES SUPABASE\n\n")
                f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**Scope:** Toute la base de données ({len(self.all_tables)} tables)\n")
                f.write(f"**Méthode:** API REST Supabase\n\n")
                
                # Executive Summary
                f.write("## 🎯 RÉSUMÉ EXÉCUTIF\n\n")
                
                if 'overview' in self.audit_results:
                    overview = self.audit_results['overview']
                    f.write(f"- **Tables totales:** {overview['total_tables']}\n")
                    f.write(f"- **Enregistrements totaux:** {overview['total_records']:,}\n")
                    f.write(f"- **Tables volumineuses (>1M):** {len(overview['large_tables'])}\n")
                    f.write(f"- **Tables vides:** {len(overview['empty_tables'])}\n")
                
                if 'system_health' in self.audit_results:
                    health = self.audit_results['system_health']
                    f.write(f"- **Score de santé:** {health['health_score']}/100\n")
                    f.write(f"- **Performance moyenne:** {health['avg_response_time']:.3f}s\n")
                
                # Sections détaillées
                f.write("\n## 📊 ANALYSE DÉTAILLÉE\n\n")
                
                # Liste des tables par catégorie
                if 'overview' in self.audit_results:
                    overview = self.audit_results['overview']
                    
                    f.write("### 🟢 Tables Volumineuses (>1M enregistrements)\n\n")
                    if overview['large_tables']:
                        for table_name, count in sorted(overview['large_tables'], key=lambda x: x[1], reverse=True):
                            f.write(f"- **{table_name}:** {count:,} enregistrements\n")
                    else:
                        f.write("Aucune table volumineuse détectée.\n")
                    
                    f.write("\n### 🔴 Tables Vides\n\n")
                    if overview['empty_tables']:
                        for table in overview['empty_tables']:
                            f.write(f"- {table}\n")
                    else:
                        f.write("Aucune table vide.\n")
                
                # Relations
                if 'relationships' in self.audit_results:
                    rel = self.audit_results['relationships']
                    f.write(f"\n### 🔗 Relations Détectées\n\n")
                    f.write(f"- **Clés étrangères potentielles:** {len(rel['foreign_key_patterns'])}\n")
                    f.write(f"- **Familles de tables:** {len(rel['table_families'])}\n")
                
                # Données techniques complètes
                f.write("\n## 🔧 DONNÉES TECHNIQUES\n\n")
                
                for audit_name, results in self.audit_results.items():
                    f.write(f"### {audit_name.replace('_', ' ').title()}\n\n")
                    f.write(f"```json\n{json.dumps(results, indent=2, default=str)}\n```\n\n")
                
                # Recommandations
                f.write("## 💡 RECOMMANDATIONS\n\n")
                
                f.write("### ✅ Points Positifs\n")
                f.write("- Base de données accessible via API REST\n")
                f.write("- Données présentes et organisées\n")
                f.write(f"- {len(self.all_tables)} tables actives détectées\n\n")
                
                f.write("### 🔧 Optimisations Recommandées\n")
                
                if 'overview' in self.audit_results:
                    empty_count = len(self.audit_results['overview']['empty_tables'])
                    if empty_count > 0:
                        f.write(f"- 🗑️ **Nettoyer les {empty_count} tables vides** si inutiles\n")
                
                if 'system_health' in self.audit_results:
                    health_score = self.audit_results['system_health']['health_score']
                    if health_score < 80:
                        f.write("- 📈 **Optimiser les performances** (score santé < 80)\n")
                
                f.write("- 🔍 **Audit SQL direct** quand accès PostgreSQL disponible\n")
                f.write("- 📊 **Monitoring continu** des tables volumineuses\n")
                f.write("- 🔄 **Audit périodique** (mensuel) recommandé\n\n")
                
                f.write("### 📋 Liste Complète des Tables\n\n")
                f.write("```\n")
                for i, table in enumerate(sorted(self.all_tables), 1):
                    f.write(f"{i:2d}. {table}\n")
                f.write("```\n")
            
            print(f"✅ Rapport complet généré: {report_filename}")
            return report_filename
            
        except Exception as e:
            print(f"❌ Erreur génération rapport: {e}")
            return None
    
    def run_full_audit(self):
        """Lance l'audit complet de toute la base"""
        print("🔍 AUDIT COMPLET DE TOUTE LA BASE DE DONNÉES")
        print("=" * 70)
        print(f"Démarrage: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("Objectif: Analyser TOUTES les tables de la base\n")
        
        # Étape 1: Découvrir toutes les tables
        if not self.discover_all_tables():
            print("❌ Impossible de continuer sans liste de tables")
            return
        
        success_count = 0
        total_audits = 4
        
        # Étape 2: Audit global
        if self.audit_table_overview():
            success_count += 1
        
        # Étape 3: Audit des tables critiques
        if self.audit_critical_tables():
            success_count += 1
        
        # Étape 4: Audit des relations
        if self.audit_data_relationships():
            success_count += 1
        
        # Étape 5: Audit de santé
        if self.audit_system_health():
            success_count += 1
        
        # Génération du rapport
        report_file = self.generate_full_database_report()
        
        # Résumé final
        print(f"\n🎯 AUDIT COMPLET TERMINÉ")
        print("=" * 40)
        print(f"✅ Audits réussis: {success_count}/{total_audits}")
        print(f"📋 Tables analysées: {len(self.all_tables)}")
        if report_file:
            print(f"📄 Rapport: {report_file}")
        print(f"⏰ Fin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        if 'overview' in self.audit_results:
            total_records = self.audit_results['overview']['total_records']
            print(f"\n📊 RÉSUMÉ:")
            print(f"   🗄️ {len(self.all_tables)} tables au total")
            print(f"   📈 {total_records:,} enregistrements au total")
            print(f"   🎯 Audit de base complété avec succès")

def main():
    auditor = AdvancedDatabaseAuditor()
    auditor.run_advanced_audit()

if __name__ == "__main__":
    main()