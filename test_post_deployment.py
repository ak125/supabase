#!/usr/bin/env python3
"""
🧪 TESTS DE VALIDATION POST-DÉPLOIEMENT
Vérifie que les optimisations Supabase fonctionnent correctement
"""

import os
import time
import psycopg2
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class PostDeploymentTester:
    """Tests de validation après déploiement des optimisations"""
    
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        self.test_results = []
        self.start_time = datetime.now()
        
    def log_test(self, test_name: str, status: str, details: str = "", duration: float = 0):
        """Enregistre un résultat de test"""
        self.test_results.append({
            'test': test_name,
            'status': status,
            'details': details,
            'duration': duration,
            'timestamp': datetime.now().isoformat()
        })
        
        # Affichage immédiat
        emoji = {'PASS': '✅', 'FAIL': '❌', 'WARN': '⚠️', 'INFO': 'ℹ️'}
        status_emoji = emoji.get(status, '❓')
        print(f"{status_emoji} {test_name}: {status}")
        if details:
            print(f"   {details}")
        if duration > 0:
            print(f"   Durée: {duration:.2f}s")
    
    def test_database_connection(self):
        """Test 1: Connexion à la base de données"""
        try:
            start = time.time()
            conn = psycopg2.connect(self.database_url)
            cursor = conn.cursor()
            
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]
            
            cursor.close()
            conn.close()
            
            duration = time.time() - start
            self.log_test(
                "Connexion PostgreSQL",
                "PASS",
                f"Version: {version[:50]}...",
                duration
            )
            return True
            
        except Exception as e:
            self.log_test(
                "Connexion PostgreSQL",
                "FAIL",
                f"Erreur: {str(e)[:100]}"
            )
            return False
    
    def test_monitoring_views(self):
        """Test 2: Vues de monitoring créées"""
        if not self.database_url:
            self.log_test("Vues de monitoring", "FAIL", "DATABASE_URL non configuré")
            return False
        
        views_to_test = [
            ('v_table_health', 'Vue santé des tables'),
            ('v_index_usage', 'Vue utilisation index')
        ]
        
        success_count = 0
        
        for view_name, description in views_to_test:
            try:
                start = time.time()
                conn = psycopg2.connect(self.database_url)
                cursor = conn.cursor()
                
                # Test existence et fonctionnement
                cursor.execute(f"SELECT * FROM {view_name} LIMIT 1;")
                result = cursor.fetchall()
                
                cursor.close()
                conn.close()
                
                duration = time.time() - start
                self.log_test(
                    f"Vue {view_name}",
                    "PASS",
                    f"{description} - {len(result)} ligne(s) retournée(s)",
                    duration
                )
                success_count += 1
                
            except Exception as e:
                self.log_test(
                    f"Vue {view_name}",
                    "FAIL",
                    f"Erreur: {str(e)[:100]}"
                )
        
        return success_count == len(views_to_test)
    
    def test_health_function(self):
        """Test 3: Fonction de diagnostic de santé"""
        try:
            start = time.time()
            conn = psycopg2.connect(self.database_url)
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM check_database_health();")
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            duration = time.time() - start
            issues_found = len(results)
            
            if issues_found == 0:
                self.log_test(
                    "Fonction check_database_health",
                    "PASS",
                    "Aucun problème détecté",
                    duration
                )
            else:
                self.log_test(
                    "Fonction check_database_health",
                    "WARN",
                    f"{issues_found} problème(s) détecté(s)",
                    duration
                )
                # Afficher les problèmes
                for issue in results:
                    print(f"      - {issue[0]}: {issue[1]} - {issue[2]}")
            
            return True
            
        except Exception as e:
            self.log_test(
                "Fonction check_database_health",
                "FAIL",
                f"Erreur: {str(e)[:100]}"
            )
            return False
    
    def test_postgresql_config(self):
        """Test 4: Configuration PostgreSQL appliquée"""
        config_params = [
            'work_mem',
            'maintenance_work_mem',
            'autovacuum_analyze_scale_factor',
            'autovacuum_vacuum_scale_factor',
            'max_parallel_workers_per_gather'
        ]
        
        try:
            conn = psycopg2.connect(self.database_url)
            cursor = conn.cursor()
            
            # Vérifier les paramètres
            for param in config_params:
                cursor.execute(f"SHOW {param};")
                value = cursor.fetchone()[0]
                
                # Comparer avec les valeurs par défaut
                is_optimized = self._is_parameter_optimized(param, value)
                
                status = "PASS" if is_optimized else "INFO"
                self.log_test(
                    f"Paramètre {param}",
                    status,
                    f"Valeur: {value}"
                )
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            self.log_test(
                "Configuration PostgreSQL",
                "FAIL",
                f"Erreur: {str(e)[:100]}"
            )
            return False
    
    def _is_parameter_optimized(self, param: str, value: str) -> bool:
        """Vérifie si un paramètre est optimisé par rapport aux valeurs par défaut"""
        optimized_values = {
            'work_mem': ['32MB', '64MB', '256MB'],
            'maintenance_work_mem': ['256MB', '512MB', '1GB', '2GB'],
            'autovacuum_analyze_scale_factor': ['0.02', '0.05'],
            'autovacuum_vacuum_scale_factor': ['0.05', '0.1'],
            'max_parallel_workers_per_gather': ['2', '4']
        }
        
        return value in optimized_values.get(param, [])
    
    def test_table_performance(self):
        """Test 5: Performance de la table principale"""
        try:
            start = time.time()
            conn = psycopg2.connect(self.database_url)
            cursor = conn.cursor()
            
            # Test simple de performance
            cursor.execute("SELECT count(*) FROM pieces_criteria;")
            count = cursor.fetchone()[0]
            
            duration = time.time() - start
            
            # Évaluer la performance (< 5s pour un count est raisonnable)
            if duration < 2.0:
                performance = "EXCELLENT"
                status = "PASS"
            elif duration < 5.0:
                performance = "BON"
                status = "PASS"
            elif duration < 10.0:
                performance = "ACCEPTABLE"
                status = "WARN"
            else:
                performance = "LENT"
                status = "WARN"
            
            self.log_test(
                "Performance table pieces_criteria",
                status,
                f"COUNT(*) = {count:,} lignes - Performance: {performance}",
                duration
            )
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            self.log_test(
                "Performance table pieces_criteria",
                "FAIL",
                f"Erreur: {str(e)[:100]}"
            )
            return False
    
    def test_autovacuum_activity(self):
        """Test 6: Activité autovacuum"""
        try:
            conn = psycopg2.connect(self.database_url)
            cursor = conn.cursor()
            
            # Vérifier l'activité autovacuum récente
            cursor.execute("""
                SELECT 
                    relname,
                    last_vacuum,
                    last_autovacuum,
                    last_analyze,
                    last_autoanalyze,
                    n_dead_tup,
                    n_live_tup
                FROM pg_stat_user_tables 
                WHERE relname = 'pieces_criteria';
            """)
            
            result = cursor.fetchone()
            if result:
                table_name, last_vacuum, last_autovacuum, last_analyze, last_autoanalyze, dead_tup, live_tup = result
                
                # Calculer le ratio de tuples morts
                if live_tup > 0:
                    dead_ratio = (dead_tup / (live_tup + dead_tup)) * 100
                else:
                    dead_ratio = 0
                
                # Évaluer la santé
                if dead_ratio < 10:
                    health = "EXCELLENTE"
                    status = "PASS"
                elif dead_ratio < 20:
                    health = "BONNE"
                    status = "PASS"
                elif dead_ratio < 50:
                    health = "ACCEPTABLE"
                    status = "WARN"
                else:
                    health = "PROBLÉMATIQUE"
                    status = "FAIL"
                
                self.log_test(
                    "Santé autovacuum pieces_criteria",
                    status,
                    f"Tuples morts: {dead_ratio:.1f}% - Santé: {health}"
                )
                
                # Infos supplémentaires
                if last_autovacuum:
                    print(f"      Dernier autovacuum: {last_autovacuum}")
                if last_autoanalyze:
                    print(f"      Dernière auto-analyse: {last_autoanalyze}")
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            self.log_test(
                "Activité autovacuum",
                "FAIL",
                f"Erreur: {str(e)[:100]}"
            )
            return False
    
    def generate_report(self):
        """Génère un rapport de test complet"""
        end_time = datetime.now()
        total_duration = (end_time - self.start_time).total_seconds()
        
        # Compter les résultats
        pass_count = len([t for t in self.test_results if t['status'] == 'PASS'])
        fail_count = len([t for t in self.test_results if t['status'] == 'FAIL'])
        warn_count = len([t for t in self.test_results if t['status'] == 'WARN'])
        
        report = f"""
# 🧪 RAPPORT DE TESTS POST-DÉPLOIEMENT

**Date:** {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}
**Durée totale:** {total_duration:.2f} secondes

## 📊 Résumé des Tests

| Status | Count |
|--------|--------|
| ✅ PASS | {pass_count} |
| ❌ FAIL | {fail_count} |
| ⚠️ WARN | {warn_count} |
| **TOTAL** | **{len(self.test_results)}** |

## 📋 Détails des Tests

"""
        
        for test in self.test_results:
            emoji = {'PASS': '✅', 'FAIL': '❌', 'WARN': '⚠️', 'INFO': 'ℹ️'}
            status_emoji = emoji.get(test['status'], '❓')
            
            report += f"### {status_emoji} {test['test']}\n"
            report += f"**Status:** {test['status']}\n"
            if test['details']:
                report += f"**Détails:** {test['details']}\n"
            if test['duration'] > 0:
                report += f"**Durée:** {test['duration']:.2f}s\n"
            report += f"**Timestamp:** {test['timestamp']}\n\n"
        
        # Recommandations
        report += "## 💡 Recommandations\n\n"
        
        if fail_count > 0:
            report += "❌ **Actions requises:** Des tests ont échoué. Vérifiez les erreurs ci-dessus.\n\n"
        
        if warn_count > 0:
            report += "⚠️ **Attention:** Certains tests montrent des avertissements. Surveillez ces éléments.\n\n"
        
        if pass_count == len(self.test_results):
            report += "🎉 **Excellent !** Tous les tests sont passés avec succès.\n\n"
        
        report += "## 🔄 Prochaines Étapes\n\n"
        report += "1. **Surveiller** les métriques pendant 24-48h\n"
        report += "2. **Relancer** ces tests régulièrement\n"
        report += "3. **Analyser** les performances avec les vues de monitoring\n"
        
        return report
    
    def run_all_tests(self):
        """Exécute tous les tests"""
        print("🧪 TESTS DE VALIDATION POST-DÉPLOIEMENT")
        print("=" * 50)
        print(f"Début: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Liste des tests à exécuter
        tests = [
            self.test_database_connection,
            self.test_monitoring_views,
            self.test_health_function,
            self.test_postgresql_config,
            self.test_table_performance,
            self.test_autovacuum_activity
        ]
        
        # Exécuter chaque test
        for test_func in tests:
            print()
            test_func()
        
        # Génerer le rapport
        print("\n" + "=" * 50)
        print("📊 GÉNÉRATION DU RAPPORT")
        
        report = self.generate_report()
        
        # Sauvegarder le rapport
        report_file = f"/workspaces/supabase/test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ Rapport sauvegardé: {report_file}")
        
        # Afficher le résumé
        pass_count = len([t for t in self.test_results if t['status'] == 'PASS'])
        total_count = len(self.test_results)
        
        print(f"\n🎯 RÉSULTAT FINAL: {pass_count}/{total_count} tests réussis")
        
        if pass_count == total_count:
            print("🎉 Toutes les optimisations fonctionnent correctement !")
        else:
            print("⚠️ Certains tests nécessitent attention. Consulter le rapport.")

def main():
    tester = PostDeploymentTester()
    tester.run_all_tests()

if __name__ == "__main__":
    main()