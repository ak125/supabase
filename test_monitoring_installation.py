#!/usr/bin/env python3
"""
🔍 TEST POST-INSTALLATION MONITORING
====================================

Script pour vérifier que le monitoring Supabase fonctionne correctement
après installation du script 04_monitoring_setup.sql
"""

import os
import sys
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

def load_config():
    """Charger la configuration Supabase"""
    try:
        # Charger le fichier .env
        load_dotenv()
        
        supabase_url = os.getenv('SUPABASE_URL')
        service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
        
        if not supabase_url or not service_key:
            print("❌ Variables d'environnement manquantes")
            print("Vérifiez SUPABASE_URL et SUPABASE_SERVICE_ROLE_KEY")
            return None, None
            
        return supabase_url, service_key
    except Exception as e:
        print(f"❌ Erreur config: {e}")
        return None, None

def test_monitoring_view(supabase_url, service_key, view_name):
    """Tester une vue de monitoring"""
    try:
        headers = {
            'apikey': service_key,
            'Authorization': f'Bearer {service_key}',
            'Content-Type': 'application/json'
        }
        
        # Test simple : compter les lignes
        response = requests.get(
            f'{supabase_url}/rest/v1/{view_name}?select=count',
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            print(f"✅ Vue {view_name} accessible")
            return True
        else:
            print(f"❌ Vue {view_name} erreur: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur test {view_name}: {e}")
        return False

def test_monitoring_function(supabase_url, service_key):
    """Tester la fonction de monitoring"""
    try:
        headers = {
            'apikey': service_key,
            'Authorization': f'Bearer {service_key}',
            'Content-Type': 'application/json'
        }
        
        # Appeler la fonction via RPC
        response = requests.post(
            f'{supabase_url}/rest/v1/rpc/check_database_health',
            headers=headers,
            json={},
            timeout=30
        )
        
        if response.status_code == 200:
            print("✅ Fonction check_database_health accessible")
            
            # Afficher les résultats si disponibles
            try:
                results = response.json()
                if results:
                    print("📊 Résultats de santé:")
                    for result in results[:3]:  # Limiter l'affichage
                        print(f"   - {result.get('check_type', 'N/A')}: {result.get('status', 'N/A')}")
                else:
                    print("📊 Aucun problème détecté - Base de données en bonne santé !")
            except:
                print("📊 Fonction exécutée avec succès")
                
            return True
        else:
            print(f"❌ Fonction check_database_health erreur: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur test fonction: {e}")
        return False

def main():
    """Test principal"""
    print("🔍 TEST POST-INSTALLATION MONITORING SUPABASE")
    print("=" * 50)
    
    # Charger config
    supabase_url, service_key = load_config()
    if not supabase_url:
        return
    
    print(f"🔗 URL Supabase: {supabase_url}")
    
    # Tests
    tests_passed = 0
    total_tests = 3
    
    print("\n📋 TESTS DES VUES DE MONITORING:")
    print("-" * 30)
    
    # Test vue table_health
    if test_monitoring_view(supabase_url, service_key, 'v_table_health'):
        tests_passed += 1
    
    # Test vue index_usage
    if test_monitoring_view(supabase_url, service_key, 'v_index_usage'):
        tests_passed += 1
    
    print("\n📋 TEST DE LA FONCTION DE MONITORING:")
    print("-" * 30)
    
    # Test fonction de santé
    if test_monitoring_function(supabase_url, service_key):
        tests_passed += 1
    
    # Résumé
    print("\n📊 RÉSUMÉ DES TESTS:")
    print("=" * 30)
    print(f"Tests réussis: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎊 INSTALLATION MONITORING RÉUSSIE !")
        print("\n✅ Prochaines étapes:")
        print("1. Exécuter régulièrement: SELECT * FROM check_database_health();")
        print("2. Surveiller: SELECT * FROM v_table_health;")
        print("3. Analyser: SELECT * FROM v_index_usage;")
    elif tests_passed > 0:
        print("⚠️  INSTALLATION PARTIELLE")
        print("Certains éléments fonctionnent, vérifiez les erreurs ci-dessus")
    else:
        print("❌ INSTALLATION ÉCHOUÉE")
        print("Le monitoring n'est pas encore installé ou accessible")
        print("\n💡 Actions recommandées:")
        print("1. Vérifiez que le script 04_monitoring_setup.sql a été exécuté")
        print("2. Vérifiez les permissions de votre clé API")
        print("3. Réessayez l'installation du monitoring")
    
    print(f"\n📅 Test effectué: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()