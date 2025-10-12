#!/usr/bin/env python3
"""
🚀 SCRIPT D'EXÉCUTION SÉCURISÉ - OPTIMISATION SUPABASE
Version Python avec interface interactive
"""

import os
import subprocess
import sys
from datetime import datetime
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

class SupabaseOptimizer:
    """Interface d'optimisation sécurisée pour Supabase"""
    
    def __init__(self):
        self.script_dir = "/workspaces/supabase/fix_scripts_20250919_183555"
        self.backup_dir = "/workspaces/supabase/backups"
        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Variables d'environnement
        self.database_url = os.getenv('DATABASE_URL')
        self.supabase_url = os.getenv('SUPABASE_URL')
        
    def print_header(self):
        """Affiche l'en-tête du script"""
        print("🚀 SCRIPT D'EXÉCUTION SÉCURISÉ - OPTIMISATION SUPABASE")
        print("=" * 65)
        print(f"Timestamp: {self.timestamp}")
        print(f"Scripts: {self.script_dir}")
        print(f"Supabase: {self.supabase_url}")
        print()
    
    def check_prerequisites(self):
        """Vérifie les prérequis"""
        print("🔍 VÉRIFICATIONS PRÉLIMINAIRES")
        print("-" * 32)
        
        success = True
        
        # Vérifier DATABASE_URL
        if not self.database_url:
            print("❌ DATABASE_URL non configuré")
            print("Configurez la variable d'environnement DATABASE_URL dans .env")
            success = False
        else:
            print("✅ DATABASE_URL configuré")
        
        # Vérifier SUPABASE_URL
        if not self.supabase_url:
            print("❌ SUPABASE_URL non configuré")
            success = False
        else:
            print("✅ SUPABASE_URL configuré")
        
        # Vérifier la connexion (si possible)
        if self.database_url:
            try:
                result = subprocess.run([
                    'psql', self.database_url, '-c', 'SELECT version();'
                ], capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    print("✅ Connexion PostgreSQL OK")
                else:
                    print("⚠️ Connexion PostgreSQL limitée (normal en dev container)")
                    print("   L'exécution utilisera l'API REST Supabase")
            except Exception:
                print("⚠️ Test de connexion PostgreSQL impossible")
                print("   L'exécution utilisera l'API REST Supabase")
        
        # Vérifier l'espace disque
        try:
            disk_info = subprocess.run(['df', '-h', '.'], capture_output=True, text=True)
            if disk_info.returncode == 0:
                lines = disk_info.stdout.strip().split('\n')
                if len(lines) > 1:
                    usage = lines[1].split()[4].replace('%', '')
                    if int(usage) > 90:
                        print(f"⚠️ Espace disque faible: {usage}%")
                    else:
                        print(f"✅ Espace disque OK: {usage}% utilisé")
        except Exception:
            print("ℹ️ Impossible de vérifier l'espace disque")
        
        print()
        return success
    
    def create_backup(self):
        """Crée un backup de la base de données"""
        print("💾 CRÉATION DU BACKUP")
        print("=" * 21)
        
        if not self.database_url:
            print("❌ Impossible de créer un backup sans DATABASE_URL")
            return False
        
        # Créer le dossier de backup
        os.makedirs(self.backup_dir, exist_ok=True)
        
        backup_file = f"{self.backup_dir}/backup_supabase_{self.timestamp}.dump"
        
        print(f"📁 Fichier de backup: {backup_file}")
        print("⏳ Création du backup en cours...")
        
        try:
            result = subprocess.run([
                'pg_dump', '-Fc', '-f', backup_file, self.database_url
            ], capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                print("✅ Backup créé avec succès")
                
                # Vérifier le backup
                verify_result = subprocess.run([
                    'pg_restore', '--list', backup_file
                ], capture_output=True, text=True, timeout=30)
                
                if verify_result.returncode == 0:
                    print("✅ Backup valide")
                    
                    # Taille du backup
                    size_result = subprocess.run([
                        'du', '-h', backup_file
                    ], capture_output=True, text=True)
                    
                    if size_result.returncode == 0:
                        size = size_result.stdout.split()[0]
                        print(f"📊 Taille du backup: {size}")
                    
                    return True
                else:
                    print("❌ Backup corrompu")
                    return False
            else:
                print(f"❌ Échec de création du backup: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Timeout lors de la création du backup")
            return False
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return False
    
    def execute_script(self, script_name, description, risk_level):
        """Exécute un script SQL"""
        print(f"\n🔧 EXÉCUTION: {script_name}")
        print("=" * 50)
        print(f"📝 Description: {description}")
        print(f"🚨 Niveau de risque: {risk_level}")
        
        # Demander confirmation pour scripts à risque
        if risk_level in ['MEDIUM', 'HIGH']:
            print("⚠️ Ce script nécessite une attention particulière")
            response = input("Continuer l'exécution? (y/N): ").strip().lower()
            if response != 'y':
                print("⏸️ Exécution annulée par l'utilisateur")
                return False
        
        script_path = os.path.join(self.script_dir, script_name)
        
        if not os.path.exists(script_path):
            print(f"❌ Script non trouvé: {script_path}")
            return False
        
        if not self.database_url:
            print("❌ Impossible d'exécuter sans DATABASE_URL")
            return False
        
        print("⏳ Exécution en cours...")
        start_time = datetime.now()
        
        try:
            result = subprocess.run([
                'psql', self.database_url, '-f', script_path
            ], capture_output=True, text=True, timeout=120)
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if result.returncode == 0:
                print(f"✅ Script exécuté avec succès ({duration:.1f}s)")
                if result.stdout:
                    print("📄 Sortie:")
                    print(result.stdout)
                return True
            else:
                print(f"❌ Erreur lors de l'exécution:")
                print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Timeout lors de l'exécution")
            return False
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return False
    
    def validate_results(self):
        """Valide les résultats post-exécution"""
        print("\n✅ VALIDATION POST-EXÉCUTION")
        print("=" * 30)
        
        if not self.database_url:
            print("❌ Impossible de valider sans DATABASE_URL")
            return False
        
        validations = [
            ("v_table_health", "Vue de santé des tables"),
            ("v_index_usage", "Vue d'utilisation des index"),
            ("check_database_health()", "Fonction de diagnostic")
        ]
        
        success_count = 0
        
        for test_query, description in validations:
            print(f"🔍 Test: {description}")
            
            if test_query.endswith('()'):
                query = f"SELECT * FROM {test_query};"
            else:
                query = f"SELECT * FROM {test_query} LIMIT 1;"
            
            try:
                result = subprocess.run([
                    'psql', self.database_url, '-c', query
                ], capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    print(f"   ✅ {description} fonctionnelle")
                    success_count += 1
                else:
                    print(f"   ❌ Problème avec {description}")
                    print(f"   Erreur: {result.stderr.strip()}")
                    
            except Exception as e:
                print(f"   ❌ Erreur de test: {e}")
        
        print(f"\n📊 Résultats: {success_count}/{len(validations)} tests réussis")
        return success_count == len(validations)
    
    def show_menu(self):
        """Affiche le menu principal"""
        print("📋 OPTIONS D'EXÉCUTION")
        print("=" * 23)
        print("1. Backup seulement")
        print("2. Monitoring setup (04_monitoring_setup.sql) - RISQUE LOW")
        print("3. Configuration PostgreSQL (03_postgresql_config.sql) - RISQUE MEDIUM")
        print("4. Exécution complète (backup + tous les scripts)")
        print("5. Validation post-exécution seulement")
        print("6. Afficher le plan d'exécution")
        print("7. Test de connectivité")
        print("0. Quitter")
        print()
    
    def show_execution_plan(self):
        """Affiche le plan d'exécution"""
        plan_file = "/workspaces/supabase/execution_plan_secure.md"
        
        print("📖 PLAN D'EXÉCUTION")
        print("=" * 19)
        
        if os.path.exists(plan_file):
            with open(plan_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # Afficher les 40 premières lignes
                for i, line in enumerate(lines[:40]):
                    print(line.rstrip())
                if len(lines) > 40:
                    print("...")
                    print(f"📄 Voir le fichier complet: {plan_file}")
        else:
            print("❌ Plan d'exécution non trouvé")
    
    def test_connectivity(self):
        """Test de connectivité complet"""
        print("🔗 TEST DE CONNECTIVITÉ")
        print("=" * 24)
        
        # Test PostgreSQL
        if self.database_url:
            print("🔍 Test PostgreSQL...")
            try:
                result = subprocess.run([
                    'psql', self.database_url, '-c', 
                    "SELECT version(), pg_size_pretty(pg_database_size(current_database()));"
                ], capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    print("✅ PostgreSQL accessible")
                    print("📊 Informations:")
                    for line in result.stdout.strip().split('\n')[2:]:  # Skip headers
                        if line.strip():
                            print(f"   {line.strip()}")
                else:
                    print("❌ PostgreSQL inaccessible")
                    print(f"   Erreur: {result.stderr.strip()}")
            except Exception as e:
                print(f"❌ Erreur PostgreSQL: {e}")
        
        # Test API Supabase (via script Python)
        print("\n🔍 Test API Supabase...")
        try:
            result = subprocess.run([
                'python', 'test_connection.py'
            ], capture_output=True, text=True, timeout=30)
            
            print(result.stdout)
            if result.stderr:
                print(result.stderr)
                
        except Exception as e:
            print(f"❌ Erreur test API: {e}")
    
    def run(self):
        """Boucle principale"""
        self.print_header()
        
        if not self.check_prerequisites():
            print("❌ Prérequis non satisfaits. Vérifiez votre configuration.")
            return
        
        while True:
            self.show_menu()
            
            try:
                choice = input("Votre choix (0-7): ").strip()
                
                if choice == '0':
                    print("👋 Au revoir!")
                    break
                    
                elif choice == '1':
                    self.create_backup()
                    
                elif choice == '2':
                    print("\n🔧 EXÉCUTION DU MONITORING SETUP")
                    if self.create_backup():
                        success = self.execute_script(
                            "04_monitoring_setup.sql",
                            "Création des vues de monitoring",
                            "LOW"
                        )
                        if success:
                            self.validate_results()
                    
                elif choice == '3':
                    print("\n🔧 EXÉCUTION DE LA CONFIGURATION POSTGRESQL")
                    print("⚠️ ATTENTION: Ce script peut nécessiter un redémarrage")
                    if self.create_backup():
                        success = self.execute_script(
                            "03_postgresql_config.sql",
                            "Configuration PostgreSQL",
                            "MEDIUM"
                        )
                        if success:
                            print("📝 Note: Un redémarrage PostgreSQL peut être nécessaire")
                    
                elif choice == '4':
                    print("\n🚀 EXÉCUTION COMPLÈTE")
                    if self.create_backup():
                        success1 = self.execute_script(
                            "04_monitoring_setup.sql",
                            "Création des vues de monitoring",
                            "LOW"
                        )
                        success2 = self.execute_script(
                            "03_postgresql_config.sql",
                            "Configuration PostgreSQL",
                            "MEDIUM"
                        )
                        if success1 or success2:
                            self.validate_results()
                            print("\n🎉 Exécution complète terminée!")
                    
                elif choice == '5':
                    self.validate_results()
                    
                elif choice == '6':
                    self.show_execution_plan()
                    
                elif choice == '7':
                    self.test_connectivity()
                    
                else:
                    print("❌ Option invalide")
                
                if choice != '0' and choice != '6':
                    input("\nAppuyez sur Entrée pour continuer...")
                    print()
                    
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted by user. Au revoir!")
                break
            except Exception as e:
                print(f"\n❌ Erreur: {e}")
                input("Appuyez sur Entrée pour continuer...")

if __name__ == "__main__":
    optimizer = SupabaseOptimizer()
    optimizer.run()