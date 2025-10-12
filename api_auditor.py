#!/usr/bin/env python3
"""
AUDIT VIA API REST SUPABASE
Audit approfondi utilisant uniquement l'API REST (contournement problème réseau PostgreSQL)
"""

import os
import requests
import json
import time
from datetime import datetime
from collections import defaultdict, Counter
from dotenv import load_dotenv

load_dotenv()

class APIAuditor:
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
        
        self.base_url = f"{self.supabase_url}/rest/v1/pieces_relation_type"
        self.audit_results = {}
        
    def test_api_connectivity(self):
        """Test la connectivité API"""
        print("🔗 TEST DE CONNECTIVITÉ API")
        print("=" * 40)
        
        try:
            response = self.session.get(f"{self.base_url}?select=*&limit=1")
            
            if response.status_code in [200, 206]:
                print("✅ API Supabase accessible")
                
                # Tester les headers de comptage
                count_response = self.session.get(f"{self.base_url}?select=*&limit=1")
                count_header = count_response.headers.get('Content-Range', '')
                
                if '/' in count_header:
                    total_count = int(count_header.split('/')[-1])
                    print(f"✅ Comptage disponible: {total_count:,} enregistrements")
                    return True, total_count
                else:
                    print("⚠️ Comptage exact non disponible")
                    return True, None
            else:
                print(f"❌ Erreur API: {response.status_code}")
                return False, None
                
        except Exception as e:
            print(f"❌ Erreur connexion: {e}")
            return False, None
    
    def audit_basic_stats(self, total_count):
        """Audit des statistiques de base"""
        print("\n🔍 AUDIT 1: STATISTIQUES DE BASE")
        print("=" * 50)
        
        if total_count:
            print(f"📊 Total enregistrements: {total_count:,}")
        
        # Échantillon de données
        try:
            response = self.session.get(f"{self.base_url}?select=*&limit=10")
            if response.status_code in [200, 206]:
                sample_data = response.json()
                print(f"📋 Échantillon ({len(sample_data)} enregistrements):")
                
                if sample_data:
                    # Analyser la structure
                    first_record = sample_data[0]
                    columns = list(first_record.keys())
                    print(f"   Colonnes: {columns}")
                    
                    # Analyser les types de données
                    print(f"\n🔢 TYPES DE DONNÉES (échantillon):")
                    for col in columns:
                        values = [r.get(col) for r in sample_data if r.get(col) is not None]
                        if values:
                            sample_val = values[0]
                            data_type = type(sample_val).__name__
                            print(f"   • {col}: {data_type}")
                        else:
                            print(f"   • {col}: null")
                    
                    self.audit_results['basic_stats'] = {
                        'total_count': total_count,
                        'columns': columns,
                        'sample_data': sample_data[:3]  # 3 premiers pour le rapport
                    }
                    
                    return True
            else:
                print(f"❌ Erreur récupération échantillon: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Erreur audit de base: {e}")
            return False
    
    def audit_data_distribution(self):
        """Audit de la distribution des données par échantillonnage"""
        print("\n🔍 AUDIT 2: DISTRIBUTION DES DONNÉES")
        print("=" * 50)
        
        try:
            # Récupérer un échantillon plus large pour l'analyse
            sample_size = 10000
            print(f"📊 Analyse sur échantillon de {sample_size:,} enregistrements...")
            
            response = self.session.get(f"{self.base_url}?select=*&limit={sample_size}")
            
            if response.status_code in [200, 206]:
                sample_data = response.json()
                print(f"✅ Échantillon récupéré: {len(sample_data):,} enregistrements")
                
                # Analyser la distribution des valeurs
                columns = ['rtp_type_id', 'rtp_piece_id', 'rtp_pm_id', 'rtp_pg_id', 
                          'rtp_pg_pid', 'rtp_ga_id', 'rtp_psf_id', 'rtp_inside']
                
                distribution_stats = {}
                
                for col in columns:
                    if col in sample_data[0]:
                        values = [r.get(col) for r in sample_data if r.get(col) is not None]
                        
                        if values:
                            # Statistiques de base
                            unique_values = len(set(values))
                            null_count = len([r for r in sample_data if r.get(col) is None])
                            null_percentage = (null_count / len(sample_data)) * 100
                            
                            print(f"\n📈 {col}:")
                            print(f"   • Valeurs uniques: {unique_values:,}")
                            print(f"   • Valeurs NULL: {null_count:,} ({null_percentage:.1f}%)")
                            
                            # Pour les colonnes numériques
                            if isinstance(values[0], (int, float)):
                                min_val = min(values)
                                max_val = max(values)
                                avg_val = sum(values) / len(values)
                                
                                print(f"   • Plage: {min_val} → {max_val}")
                                print(f"   • Moyenne: {avg_val:.2f}")
                                
                                distribution_stats[col] = {
                                    'unique_count': unique_values,
                                    'null_percentage': null_percentage,
                                    'min': min_val,
                                    'max': max_val,
                                    'avg': avg_val
                                }
                            else:
                                distribution_stats[col] = {
                                    'unique_count': unique_values,
                                    'null_percentage': null_percentage
                                }
                            
                            # Top valeurs les plus fréquentes
                            value_counts = Counter(values)
                            top_values = value_counts.most_common(5)
                            print(f"   • Top 5 valeurs:")
                            for val, count in top_values:
                                percentage = (count / len(values)) * 100
                                print(f"     {val}: {count} ({percentage:.1f}%)")
                
                self.audit_results['distribution'] = distribution_stats
                return True
                
            else:
                print(f"❌ Erreur récupération données: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Erreur audit distribution: {e}")
            return False
    
    def audit_data_quality_sampling(self):
        """Audit de qualité par échantillonnage intelligent"""
        print("\n🔍 AUDIT 3: QUALITÉ DES DONNÉES (ÉCHANTILLONNAGE)")
        print("=" * 60)
        
        try:
            # Tester différentes plages de données
            print("🔄 Échantillonnage intelligent...")
            
            # Échantillon du début
            response_start = self.session.get(f"{self.base_url}?select=*&order=rtp_type_id.asc&limit=1000")
            
            # Échantillon du milieu (approximatif)
            response_mid = self.session.get(f"{self.base_url}?select=*&order=rtp_type_id.desc&limit=500&offset=5000")
            
            # Échantillon de la fin
            response_end = self.session.get(f"{self.base_url}?select=*&order=rtp_type_id.desc&limit=1000")
            
            samples = {
                'start': response_start.json() if response_start.status_code in [200, 206] else [],
                'middle': response_mid.json() if response_mid.status_code in [200, 206] else [],
                'end': response_end.json() if response_end.status_code in [200, 206] else []
            }
            
            quality_issues = []
            
            for sample_name, sample_data in samples.items():
                if sample_data:
                    print(f"\n📊 Échantillon {sample_name}: {len(sample_data)} enregistrements")
                    
                    # Vérifier la cohérence des données
                    for record in sample_data[:10]:  # Vérifier les 10 premiers
                        issues = []
                        
                        # Vérifier les valeurs négatives inappropriées
                        numeric_fields = ['rtp_type_id', 'rtp_piece_id', 'rtp_pm_id']
                        for field in numeric_fields:
                            if record.get(field) is not None and record[field] < 0:
                                issues.append(f"{field} négatif: {record[field]}")
                        
                        # Vérifier les valeurs extremes
                        if record.get('rtp_type_id') is not None and record['rtp_type_id'] > 1000000:
                            issues.append(f"rtp_type_id très élevé: {record['rtp_type_id']}")
                        
                        if issues:
                            quality_issues.extend(issues)
                    
                    # Statistiques de l'échantillon
                    non_null_records = [r for r in sample_data if any(v is not None for v in r.values())]
                    completeness = (len(non_null_records) / len(sample_data)) * 100 if sample_data else 0
                    
                    print(f"   • Complétude: {completeness:.1f}%")
            
            print(f"\n🚨 PROBLÈMES DÉTECTÉS:")
            if quality_issues:
                unique_issues = list(set(quality_issues))
                for issue in unique_issues[:10]:  # Top 10 des problèmes
                    print(f"   ⚠️ {issue}")
                if len(unique_issues) > 10:
                    print(f"   ... et {len(unique_issues) - 10} autres problèmes")
            else:
                print("   ✅ Aucun problème majeur détecté dans les échantillons")
            
            self.audit_results['quality_sampling'] = {
                'samples_analyzed': len([s for s in samples.values() if s]),
                'quality_issues': unique_issues if quality_issues else [],
                'issues_count': len(unique_issues) if quality_issues else 0
            }
            
            return True
            
        except Exception as e:
            print(f"❌ Erreur audit qualité: {e}")
            return False
    
    def audit_performance_api(self):
        """Audit des performances API"""
        print("\n🔍 AUDIT 4: PERFORMANCES API")
        print("=" * 40)
        
        performance_results = {}
        
        try:
            # Test 1: Requête simple
            print("⚡ Test requête simple...")
            start_time = time.time()
            response = self.session.get(f"{self.base_url}?select=*&limit=100")
            simple_time = time.time() - start_time
            
            if response.status_code in [200, 206]:
                print(f"   ✅ 100 enregistrements en {simple_time:.3f}s")
                performance_results['simple_query'] = simple_time
            else:
                print(f"   ❌ Erreur: {response.status_code}")
            
            # Test 2: Requête avec filtre
            print("🔍 Test requête avec filtre...")
            start_time = time.time()
            response = self.session.get(f"{self.base_url}?rtp_type_id=eq.1&select=*&limit=100")
            filter_time = time.time() - start_time
            
            if response.status_code in [200, 206]:
                filtered_count = len(response.json())
                print(f"   ✅ {filtered_count} enregistrements filtrés en {filter_time:.3f}s")
                performance_results['filtered_query'] = filter_time
            else:
                print(f"   ❌ Erreur: {response.status_code}")
            
            # Test 3: Requête de comptage
            print("📊 Test comptage...")
            start_time = time.time()
            response = self.session.get(f"{self.base_url}?select=*&limit=1")
            count_time = time.time() - start_time
            
            if response.status_code in [200, 206]:
                count_header = response.headers.get('Content-Range', '')
                if '/' in count_header:
                    total_count = int(count_header.split('/')[-1])
                    print(f"   ✅ Comptage {total_count:,} en {count_time:.3f}s")
                    performance_results['count_query'] = count_time
                else:
                    print("   ⚠️ Comptage non disponible")
            
            # Test 4: Gros volume
            print("📦 Test gros volume...")
            start_time = time.time()
            response = self.session.get(f"{self.base_url}?select=*&limit=5000")
            bulk_time = time.time() - start_time
            
            if response.status_code in [200, 206]:
                bulk_count = len(response.json())
                throughput = bulk_count / bulk_time
                print(f"   ✅ {bulk_count} enregistrements en {bulk_time:.3f}s ({throughput:.0f} rec/s)")
                performance_results['bulk_query'] = bulk_time
                performance_results['throughput'] = throughput
            else:
                print(f"   ❌ Erreur: {response.status_code}")
            
            # Analyse des performances
            print(f"\n📈 ANALYSE DES PERFORMANCES:")
            if performance_results:
                avg_response_time = sum(performance_results.values()) / len(performance_results)
                print(f"   • Temps de réponse moyen: {avg_response_time:.3f}s")
                
                if 'throughput' in performance_results:
                    print(f"   • Débit max: {performance_results['throughput']:.0f} rec/s")
                
                # Recommandations
                if avg_response_time < 0.5:
                    print("   ✅ Performances excellentes")
                elif avg_response_time < 2.0:
                    print("   ✅ Performances bonnes")
                else:
                    print("   ⚠️ Performances à améliorer")
            
            self.audit_results['performance'] = performance_results
            return True
            
        except Exception as e:
            print(f"❌ Erreur audit performance: {e}")
            return False
    
    def generate_comprehensive_report(self):
        """Génère un rapport d'audit complet"""
        print("\n📋 GÉNÉRATION DU RAPPORT COMPLET")
        print("=" * 50)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"api_audit_report_{timestamp}.md"
        
        try:
            with open(report_filename, 'w', encoding='utf-8') as f:
                f.write("# 🔍 RAPPORT D'AUDIT API SUPABASE\n\n")
                f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**Table:** pieces_relation_type\n")
                f.write(f"**Méthode:** API REST (contournement réseau PostgreSQL)\n\n")
                
                # Résumé exécutif
                f.write("## 🎯 RÉSUMÉ EXÉCUTIF\n\n")
                
                if 'basic_stats' in self.audit_results:
                    total_count = self.audit_results['basic_stats'].get('total_count')
                    if total_count:
                        f.write(f"- **Total enregistrements:** {total_count:,}\n")
                
                if 'quality_sampling' in self.audit_results:
                    issues_count = self.audit_results['quality_sampling'].get('issues_count', 0)
                    if issues_count == 0:
                        f.write("- **Qualité:** ✅ Aucun problème majeur détecté\n")
                    else:
                        f.write(f"- **Qualité:** ⚠️ {issues_count} problèmes détectés\n")
                
                if 'performance' in self.audit_results:
                    throughput = self.audit_results['performance'].get('throughput')
                    if throughput:
                        f.write(f"- **Performance API:** {throughput:.0f} rec/s\n")
                
                # Détails techniques
                f.write("\n## 📊 DÉTAILS TECHNIQUES\n\n")
                
                for audit_name, results in self.audit_results.items():
                    f.write(f"### {audit_name.replace('_', ' ').title()}\n\n")
                    f.write(f"```json\n{json.dumps(results, indent=2, default=str)}\n```\n\n")
                
                # Recommandations
                f.write("## 💡 RECOMMANDATIONS\n\n")
                
                f.write("### ✅ Points positifs:\n")
                f.write("- API REST fonctionnelle et accessible\n")
                f.write("- Données présentes et structurées\n")
                f.write("- Migration apparemment réussie\n\n")
                
                f.write("### 🔧 Actions recommandées:\n")
                
                if 'quality_sampling' in self.audit_results:
                    issues_count = self.audit_results['quality_sampling'].get('issues_count', 0)
                    if issues_count > 0:
                        f.write("- ⚠️ **Investiguer les problèmes de qualité détectés**\n")
                
                f.write("- 🔍 **Audit PostgreSQL direct** quand problème réseau résolu\n")
                f.write("- 📈 **Monitoring continu** des performances\n")
                f.write("- 🔄 **Tests d'intégrité périodiques**\n")
                f.write("- 📊 **Analyse complète** avec accès SQL direct\n\n")
                
                f.write("### ⚠️ Limitations de cet audit:\n")
                f.write("- Basé uniquement sur l'API REST (pas d'accès SQL direct)\n")
                f.write("- Échantillonnage limité pour l'analyse de qualité\n")
                f.write("- Pas de vérification des contraintes de base\n")
                f.write("- Pas d'analyse des index et optimisations\n")
            
            print(f"✅ Rapport API généré: {report_filename}")
            return report_filename
            
        except Exception as e:
            print(f"❌ Erreur génération rapport: {e}")
            return None
    
    def run_api_audit(self):
        """Lance l'audit complet via API"""
        print("🔍 AUDIT APPROFONDI VIA API SUPABASE")
        print("=" * 60)
        print(f"Démarrage: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("Note: Contournement du problème réseau PostgreSQL\n")
        
        # Test de connectivité
        api_ok, total_count = self.test_api_connectivity()
        if not api_ok:
            print("❌ Impossible de continuer sans accès API")
            return
        
        success_count = 0
        
        # Exécuter les audits disponibles via API
        if self.audit_basic_stats(total_count):
            success_count += 1
        
        if self.audit_data_distribution():
            success_count += 1
        
        if self.audit_data_quality_sampling():
            success_count += 1
        
        if self.audit_performance_api():
            success_count += 1
        
        # Générer le rapport
        report_file = self.generate_comprehensive_report()
        
        # Résumé final
        print(f"\n🎯 AUDIT API TERMINÉ")
        print("=" * 30)
        print(f"✅ Audits réussis: {success_count}/4")
        if report_file:
            print(f"📋 Rapport: {report_file}")
        print(f"⏰ Fin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"\n💡 PROCHAINES ÉTAPES:")
        print(f"   1. Résoudre le problème réseau PostgreSQL")
        print(f"   2. Lancer database_auditor.py pour audit SQL complet")
        print(f"   3. Comparer les résultats des deux audits")

def main():
    auditor = APIAuditor()
    auditor.run_api_audit()

if __name__ == "__main__":
    main()