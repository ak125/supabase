#!/usr/bin/env python3
"""
VÉRIFICATION VIA API REST SUPABASE
Alternative en cas de problème réseau PostgreSQL
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def check_via_api():
    """Vérifie l'état de la migration via l'API REST"""
    try:
        print("🌐 VÉRIFICATION VIA API REST SUPABASE")
        print("=" * 50)
        
        supabase_url = os.getenv('SUPABASE_URL')
        service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
        
        if not supabase_url or not service_key:
            print("❌ Configuration Supabase manquante dans .env")
            return "NO_CONFIG", 0
        
        # Session HTTP
        session = requests.Session()
        session.headers.update({
            'apikey': service_key,
            'Authorization': f'Bearer {service_key}',
            'Content-Type': 'application/json',
            'Prefer': 'count=exact'
        })
        
        base_url = f"{supabase_url}/rest/v1/pieces_relation_type"
        
        # 1. Test de connexion basique
        print("🔗 Test de connexion...")
        response = session.get(f"{base_url}?select=*&limit=1")
        
        if response.status_code not in [200, 206]:  # 206 = Partial Content OK
            print(f"❌ Erreur API: {response.status_code}")
            print(f"   Réponse: {response.text}")
            return "API_ERROR", 0
        
        print("✅ Connexion API réussie")
        
        # 2. Compter les enregistrements
        print("📊 Comptage des enregistrements...")
        response = session.get(f"{base_url}?select=*&limit=1")
        
        if response.status_code in [200, 206]:  # 206 = Partial Content normal
            count_header = response.headers.get('Content-Range', '')
            if '/' in count_header:
                total_count = int(count_header.split('/')[-1])
                print(f"   Total records: {total_count:,}")
            else:
                # Fallback: compter manuellement (moins précis)
                print("   Comptage exact via headers non disponible")
                total_count = "UNKNOWN"
        else:
            print(f"❌ Erreur comptage: {response.status_code}")
            return "COUNT_ERROR", 0
        
        # 3. Échantillon de données
        print("📋 Échantillon de données...")
        response = session.get(f"{base_url}?select=rtp_type_id,rtp_piece_id,rtp_pm_id&limit=5")
        
        if response.status_code in [200, 206]:  # 206 = Partial Content normal
            sample_data = response.json()
            print("   Échantillon:")
            for row in sample_data:
                print(f"     {row}")
            
            if sample_data:
                return "SUCCESS", total_count
            else:
                print("   ⚠️ Aucune donnée trouvée")
                return "EMPTY", 0
        else:
            print(f"❌ Erreur échantillon: {response.status_code}")
            return "SAMPLE_ERROR", total_count
        
    except Exception as e:
        print(f"❌ Erreur API: {e}")
        return "EXCEPTION", 0

def recommend_file_cleanup(api_status, record_count):
    """Recommande les actions basées sur l'état API"""
    print(f"\n🎯 RECOMMANDATIONS BASÉES SUR L'API: {api_status}")
    print("=" * 50)
    
    if api_status == "SUCCESS":
        if isinstance(record_count, int) and record_count > 100000000:  # > 100M
            print("🎉 MIGRATION SEMBLE RÉUSSIE !")
            print(f"✅ {record_count:,} enregistrements détectés")
            print("✅ Données accessibles via API")
            
            # Vérifier les fichiers volumineux
            large_files = []
            if os.path.exists("PIECES_RELATION_CRITERIA.csv"):
                size = os.path.getsize("PIECES_RELATION_CRITERIA.csv")
                size_gb = size / (1024**3)
                large_files.append(("PIECES_RELATION_CRITERIA.csv", size_gb))
            
            if large_files:
                print(f"\n🗑️ FICHIERS VOLUMINEUX DÉTECTÉS:")
                for filename, size_gb in large_files:
                    print(f"   📄 {filename}: {size_gb:.2f} GB")
                
                print(f"\n💡 RECOMMANDATION:")
                print(f"   Si la migration pieces_relation_type est terminée,")
                print(f"   vous pouvez supprimer les gros fichiers CSV:")
                print(f"   rm -f {' '.join([f[0] for f, _ in large_files])}")
            else:
                print("✅ Aucun gros fichier à supprimer")
        else:
            print("⚠️ Nombre d'enregistrements suspect")
            print("🔧 Vérification manuelle recommandée")
    
    else:
        print("❌ État de migration incertain")
        print("🔧 Ne pas supprimer les fichiers source")

def main():
    print("🌐 DIAGNOSTIC VIA API REST")
    print("=" * 40)
    
    # Vérifier via API
    status, count = check_via_api()
    
    # Recommandations
    recommend_file_cleanup(status, count)
    
    # État des fichiers actuels
    print(f"\n📁 FICHIERS VOLUMINEUX ACTUELS:")
    if os.path.exists("PIECES_RELATION_CRITERIA.csv"):
        size = os.path.getsize("PIECES_RELATION_CRITERIA.csv") / (1024**3)
        print(f"   📄 PIECES_RELATION_CRITERIA.csv: {size:.2f} GB")
    else:
        print("   ✅ Aucun gros fichier CSV détecté")

if __name__ == "__main__":
    main()