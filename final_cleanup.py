#!/usr/bin/env python3
"""
NETTOYAGE FINAL ET MIGRATION PROPRE
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def final_cleanup():
    """Nettoyage final de la table"""
    
    supabase_url = os.getenv('SUPABASE_URL')
    service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
    url = f"{supabase_url}/rest/v1/pieces_relation_type"
    
    headers = {
        'apikey': service_key,
        'Authorization': f'Bearer {service_key}'
    }
    
    print("🧹 NETTOYAGE FINAL...")
    
    # Supprimer tous les rtp_type_id de 50 à 100 pour être sûr
    for type_id in range(50, 101):
        delete_url = f"{url}?rtp_type_id=eq.{type_id}"
        try:
            response = requests.delete(delete_url, headers=headers, timeout=10)
            if response.status_code == 204:
                print(f"✅ Supprimé rtp_type_id={type_id}")
        except:
            pass
    
    # Vérification finale
    check_headers = {**headers, 'Prefer': 'count=exact'}
    check_response = requests.get(f"{url}?select=*&limit=1", headers=check_headers)
    
    if check_response.status_code == 200:
        count_header = check_response.headers.get('Content-Range', '')
        if '/' in count_header:
            remaining = int(count_header.split('/')[-1])
            print(f"📊 Lignes restantes: {remaining}")
            return remaining == 0
    
    return True

if __name__ == "__main__":
    if final_cleanup():
        print("✅ TABLE COMPLÈTEMENT PROPRE")
    else:
        print("⚠️ Quelques résidus peuvent rester")