#!/usr/bin/env python3
"""
Script de test de connexion PostgreSQL et API Supabase
"""

import os
import psycopg2
import requests
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

def test_postgresql():
    """Test connexion PostgreSQL directe"""
    print("🔍 Test connexion PostgreSQL...")
    try:
        DATABASE_URL = os.getenv('DATABASE_URL')
        if not DATABASE_URL:
            print("❌ DATABASE_URL non configuré")
            return False
            
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        # Test simple
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"✅ PostgreSQL connecté: {version[:50]}...")
        
        # Test tables utilisateur
        cursor.execute("""
            SELECT tablename 
            FROM pg_tables 
            WHERE schemaname = 'public'
            ORDER BY tablename;
        """)
        tables = cursor.fetchall()
        print(f"✅ Tables trouvées: {len(tables)}")
        for table in tables[:5]:  # Afficher les 5 premières
            print(f"   - {table[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur PostgreSQL: {e}")
        return False

def test_supabase_api():
    """Test API Supabase REST"""
    print("\n🔍 Test API Supabase...")
    try:
        SUPABASE_URL = os.getenv('SUPABASE_URL')
        SUPABASE_SERVICE_ROLE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
        
        if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
            print("❌ Variables Supabase non configurées")
            return False
            
        headers = {
            'apikey': SUPABASE_SERVICE_ROLE_KEY,
            'Authorization': f'Bearer {SUPABASE_SERVICE_ROLE_KEY}',
            'Content-Type': 'application/json'
        }
        
        # Test endpoint
        url = f"{SUPABASE_URL}/rest/v1/"
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            print(f"✅ API Supabase accessible: {SUPABASE_URL}")
        else:
            print(f"⚠️ API réponse: {response.status_code}")
            
        return True
        
    except Exception as e:
        print(f"❌ Erreur API Supabase: {e}")
        return False

if __name__ == "__main__":
    print("🔍 TEST DE CONNECTIVITÉ SUPABASE")
    print("=" * 50)
    
    pg_ok = test_postgresql()
    api_ok = test_supabase_api()
    
    print("\n📊 RÉSUMÉ:")
    print(f"PostgreSQL: {'✅' if pg_ok else '❌'}")
    print(f"API Supabase: {'✅' if api_ok else '❌'}")