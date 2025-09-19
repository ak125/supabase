#!/usr/bin/env python3
"""
MIGRATION PIECES_RELATION_TYPE - Ultra-streaming optimisé
- Streaming pur sans mémoire pour fichier 7.1GB
- Batchs optimisés 
- Spécialement adapté pour la table pieces_relation_type
"""

import os
import csv
import requests
import json
import time
from dotenv import load_dotenv

load_dotenv()

def migrate_pieces_relation_type(csv_file, batch_size=50000, skip_lines=0):
    """Migration ultra-streaming pour pieces_relation_type"""
    
    # Configuration
    supabase_url = os.getenv('SUPABASE_URL')
    service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
    url = f"{supabase_url}/rest/v1/pieces_relation_type"
    
    # Vérification des variables d'environnement
    if not supabase_url or not service_key:
        print("❌ ERREUR: Variables d'environnement SUPABASE_URL et SUPABASE_SERVICE_ROLE_KEY requises")
        return
    
    # Session HTTP ultra-optimisée
    session = requests.Session()
    session.headers.update({
        'apikey': service_key,
        'Authorization': f'Bearer {service_key}',
        'Content-Type': 'application/json',
        'Prefer': 'return=minimal',
        'Connection': 'keep-alive'
    })
    
    print(f"⚡ MIGRATION ULTRA-RAPIDE PIECES_RELATION_TYPE")
    print(f"📦 MEGA-Batch size: {batch_size:,} lignes")
    print(f"🚀 Mode: VITESSE MAXIMALE")
    if skip_lines > 0:
        print(f"⏭️ Reprise ligne: {skip_lines:,}")
    
    total_sent = 0
    batch_num = 1
    batch = []
    start_time = time.time()
    
    # Streaming du fichier
    with open(csv_file, 'r', encoding='utf-8', buffering=8192*4) as file:
        reader = csv.DictReader(file)
        
        # Vérification des en-têtes
        expected_headers = ['rtp_type_id', 'rtp_piece_id', 'rtp_pm_id', 'rtp_pg_id', 
                          'rtp_pg_pid', 'rtp_ga_id', 'rtp_psf_id', 'rtp_inside']
        
        if reader.fieldnames:
            clean_headers = [h.strip('"').lower() for h in reader.fieldnames]
            reader.fieldnames = clean_headers
            
            print(f"📋 En-têtes détectés: {reader.fieldnames}")
            
            # Vérification que tous les champs requis sont présents
            missing = [h for h in expected_headers if h not in clean_headers]
            if missing:
                print(f"⚠️ Champs manquants: {missing}")
            else:
                print("✅ Tous les champs requis sont présents")
        
        print(f"🚀 Début du streaming...")
        
        # Skip lines si reprise
        if skip_lines > 0:
            print(f"⏭️ Avancement jusqu'à la ligne {skip_lines:,}...")
            for i in range(skip_lines):
                try:
                    next(reader)
                    if (i + 1) % 1000000 == 0:
                        print(f"📍 Position: {i + 1:,}")
                except StopIteration:
                    print(f"❌ Fin de fichier atteinte à la ligne {i + 1}")
                    return
            print(f"✅ Position de reprise atteinte: ligne {skip_lines:,}")
        
        for i, row in enumerate(reader, skip_lines + 1):
            # Nettoyage et conversion des données
            clean_row = {}
            
            for k, v in row.items():
                # Nettoyer les guillemets et espaces
                clean_key = k.strip('"').lower()
                clean_value = v.strip('"').strip() if v else ''
                
                # Conversions spécifiques par type de champ
                if clean_key in ['rtp_type_id', 'rtp_piece_id', 'rtp_pm_id', 'rtp_pg_id', 'rtp_pg_pid', 'rtp_ga_id', 'rtp_psf_id']:
                    # Champs entiers
                    try:
                        clean_row[clean_key] = int(clean_value) if clean_value else None
                    except ValueError:
                        clean_row[clean_key] = None
                elif clean_key == 'rtp_inside':
                    # Champ varchar
                    clean_row[clean_key] = clean_value if clean_value else None
                else:
                    clean_row[clean_key] = clean_value
            
            batch.append(clean_row)
            
            # Envoi par batch
            if len(batch) >= batch_size:
                success = send_batch(session, url, batch, batch_num, total_sent, start_time)
                if success:
                    total_sent += len(batch)
                
                batch = []
                batch_num += 1
            
            # Progress
            if i % 100000 == 0:
                elapsed = time.time() - start_time
                rate = i / elapsed if elapsed > 0 else 0
                print(f"📊 Lignes lues: {i:,} | {rate:.0f}/sec")
        
        # Dernier batch
        if batch:
            print(f"🏁 Dernier batch: {len(batch):,} lignes...")
            success = send_batch(session, url, batch, batch_num, total_sent, start_time)
            if success:
                total_sent += len(batch)
    
    # Stats finales
    elapsed = time.time() - start_time
    print(f"\n🎉 MIGRATION TERMINÉE!")
    print(f"⚡ {total_sent:,} lignes migrées en {elapsed:.0f}s")
    if elapsed > 0:
        print(f"🚀 VITESSE MOYENNE: {total_sent/elapsed:.0f} lignes/sec")

def send_batch(session, url, batch, batch_num, total_sent, start_time):
    """Envoie un batch à l'API Supabase"""
    print(f"🚀 Batch {batch_num}: {len(batch):,} lignes...")
    
    try:
        response = session.post(
            url,
            data=json.dumps(batch, separators=(',', ':')),
            timeout=900  # 15 minutes
        )
        
        if response.status_code in [201, 409]:  # 201 = créé, 409 = conflit (doublon)
            elapsed = time.time() - start_time
            rate = (total_sent + len(batch)) / elapsed if elapsed > 0 else 0
            
            status = "✅ Succès" if response.status_code == 201 else "⚠️ Doublons ignorés"
            print(f"{status} | Total: {total_sent + len(batch):,} | {rate:.0f}/sec | {elapsed:.0f}s")
            return True
        else:
            print(f"❌ Erreur HTTP {response.status_code}: {response.text[:200]}")
            return False
    
    except requests.exceptions.Timeout:
        print(f"⏰ Timeout - batch trop volumineux, réduire batch_size")
        return False
    except Exception as e:
        print(f"❌ Exception: {str(e)[:100]}")
        return False

if __name__ == "__main__":
    import sys
    
    # Paramètres en ligne de commande
    csv_file = sys.argv[1] if len(sys.argv) > 1 else "PIECES_RELATION_TYPE.csv"
    batch_size = int(sys.argv[2]) if len(sys.argv) > 2 else 50000  # MEGA-batches par défaut
    skip_lines = int(sys.argv[3]) if len(sys.argv) > 3 else 26943200  # Reprendre où ça s'est arrêté
    
    # Vérification que le fichier existe
    if not os.path.exists(csv_file):
        print(f"❌ Fichier non trouvé: {csv_file}")
        print("📂 Fichiers CSV disponibles:")
        for f in os.listdir('.'):
            if f.endswith('.csv'):
                size = os.path.getsize(f) / (1024*1024*1024)  # GB
                print(f"  - {f} ({size:.1f} GB)")
        sys.exit(1)
    
    migrate_pieces_relation_type(csv_file, batch_size, skip_lines)
