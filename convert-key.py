#!/usr/bin/env python3

import subprocess
import os
from pathlib import Path

def convert_putty_key():
    ppk_file = Path.home() / '.ssh' / 'automecanik_key.ppk'
    openssh_file = Path.home() / '.ssh' / 'automecanik_key'
    passphrase = "07910554"
    
    print("🔄 Conversion de la clé PuTTY...")
    
    try:
        # Utiliser puttygen avec subprocess et input
        process = subprocess.Popen(
            ['puttygen', str(ppk_file), '-O', 'private-openssh', '-o', str(openssh_file)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        stdout, stderr = process.communicate(input=passphrase + '\n')
        
        if process.returncode == 0:
            # Définir les bonnes permissions
            os.chmod(openssh_file, 0o600)
            print("✅ Clé convertie avec succès!")
            print(f"📁 Emplacement : {openssh_file}")
            return True
        else:
            print(f"❌ Erreur de conversion: {stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    if convert_putty_key():
        print("\n🔌 Test de la clé...")
        # Test rapide de la clé
        result = subprocess.run([
            'ssh', '-i', str(Path.home() / '.ssh' / 'automecanik_key'), 
            '-o', 'StrictHostKeyChecking=no', 
            '-o', 'ConnectTimeout=5',
            'massdocuser@195.154.82.222', 
            'echo "Clé fonctionnelle!"'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Test de connexion réussi!")
        else:
            print(f"❌ Test de connexion échoué: {result.stderr}")
    else:
        print("❌ Impossible de convertir la clé")