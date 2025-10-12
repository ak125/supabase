#!/usr/bin/env python3
"""
🚀 EXÉCUTION AUTOMATIQUE OPTIMALE
================================

Script d'exécution automatique dans l'ordre recommandé :
1. Test de connectivité
2. Backup de sécurité  
3. Installation monitoring (risque faible)
4. Validation post-monitoring
5. Configuration PostgreSQL (avec confirmation)

Auteur: Optimiseur Supabase
Date: 2025-09-19
"""

import os
import sys
import time
import subprocess
from datetime import datetime

def print_header(title):
    """Affiche un en-tête formaté"""
    print("\n" + "="*60)
    print(f"🚀 {title}")
    print("="*60)

def print_step(step_num, title, risk_level=""):
    """Affiche une étape"""
    risk_text = f" - {risk_level}" if risk_level else ""
    print(f"\n📋 ÉTAPE {step_num}: {title}{risk_text}")
    print("-" * 50)

def confirm_step(message):
    """Demande confirmation pour une étape"""
    response = input(f"\n❓ {message} (o/N): ").strip().lower()
    return response in ['o', 'oui', 'y', 'yes']

def run_optimizer_option(option_number, description):
    """Exécute une option de l'optimiseur"""
    print(f"🔧 Exécution: {description}")
    
    try:
        # Préparer la commande
        cmd = f'echo "{option_number}" | python supabase_optimizer.py'
        
        # Exécuter
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True,
            cwd='/workspaces/supabase'
        )
        
        print("📤 SORTIE:")
        print(result.stdout)
        
        if result.stderr:
            print("⚠️  ERREURS:")
            print(result.stderr)
        
        if result.returncode == 0:
            print("✅ Succès!")
            return True
        else:
            print(f"❌ Échec (code: {result.returncode})")
            return False
            
    except Exception as e:
        print(f"❌ Erreur lors de l'exécution: {e}")
        return False

def main():
    """Fonction principale d'exécution automatique"""
    
    print_header("EXÉCUTION AUTOMATIQUE OPTIMALE - SUPABASE")
    print("""
🎯 ORDRE D'EXÉCUTION RECOMMANDÉ:
1. Test de connectivité (Vérification)
2. Backup de sécurité (Protection)
3. Installation monitoring (Risque faible)
4. Validation post-monitoring (Vérification)
5. Configuration PostgreSQL (Risque moyen - avec confirmation)

⚠️  IMPORTANT: Assurez-vous d'avoir configuré votre fichier .env
""")
    
    if not confirm_step("Voulez-vous continuer avec l'exécution automatique ?"):
        print("❌ Exécution annulée par l'utilisateur.")
        return
    
    # Variables de suivi
    steps_completed = []
    total_steps = 5
    
    try:
        # ÉTAPE 1: Test de connectivité
        print_step(1, "Test de connectivité", "VÉRIFICATION")
        if run_optimizer_option("7", "Test de connectivité"):
            steps_completed.append("Connectivité OK")
            time.sleep(2)
        else:
            print("❌ Échec du test de connectivité. Arrêt de l'exécution.")
            return
        
        # ÉTAPE 2: Backup
        print_step(2, "Backup de sécurité", "PROTECTION")
        if confirm_step("Créer un backup de sécurité ?"):
            if run_optimizer_option("1", "Backup seulement"):
                steps_completed.append("Backup créé")
                time.sleep(2)
            else:
                print("⚠️  Échec du backup, mais on continue...")
        else:
            print("⚠️  Backup ignoré (non recommandé)")
        
        # ÉTAPE 3: Monitoring
        print_step(3, "Installation monitoring", "RISQUE FAIBLE")
        if confirm_step("Installer le système de monitoring ?"):
            if run_optimizer_option("2", "Monitoring setup"):
                steps_completed.append("Monitoring installé")
                time.sleep(2)
            else:
                print("❌ Échec de l'installation monitoring.")
        else:
            print("⚠️  Monitoring ignoré")
        
        # ÉTAPE 4: Validation post-monitoring
        print_step(4, "Validation post-monitoring", "VÉRIFICATION")
        if run_optimizer_option("5", "Validation post-exécution"):
            steps_completed.append("Validation OK")
            time.sleep(2)
        else:
            print("⚠️  Échec de la validation")
        
        # ÉTAPE 5: Configuration PostgreSQL (ATTENTION)
        print_step(5, "Configuration PostgreSQL", "RISQUE MOYEN")
        print("""
⚠️  ATTENTION: RISQUE MOYEN
================================
La configuration PostgreSQL peut affecter les performances.
Pour Supabase, il est FORTEMENT RECOMMANDÉ de:

1. Contacter le support Supabase AVANT
2. Utiliser la version conservatrice
3. Tester en développement d'abord

""")
        
        if confirm_step("Voulez-vous VRAIMENT appliquer la configuration PostgreSQL ?"):
            if confirm_step("Êtes-vous SÛR ? Avez-vous contacté Supabase support ?"):
                if run_optimizer_option("3", "Configuration PostgreSQL"):
                    steps_completed.append("Configuration appliquée")
                else:
                    print("❌ Échec de la configuration PostgreSQL")
            else:
                print("✅ Configuration PostgreSQL ignorée (sage décision)")
        else:
            print("✅ Configuration PostgreSQL ignorée (recommandé)")
    
    except KeyboardInterrupt:
        print("\n❌ Exécution interrompue par l'utilisateur.")
        return
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        return
    
    # RÉSUMÉ FINAL
    print_header("RÉSUMÉ DE L'EXÉCUTION")
    print(f"📊 Étapes complétées: {len(steps_completed)}/{total_steps}")
    
    if steps_completed:
        print("\n✅ ÉTAPES RÉUSSIES:")
        for i, step in enumerate(steps_completed, 1):
            print(f"   {i}. {step}")
    
    print(f"\n📅 Exécution terminée: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Recommandations finales
    print("\n🎯 PROCHAINES ÉTAPES RECOMMANDÉES:")
    print("1. Vérifier les logs de monitoring")
    print("2. Surveiller les performances")
    print("3. Contacter Supabase support si problèmes")
    print("4. Planifier des tests réguliers")
    
    print("\n🏆 Exécution automatique terminée !")

if __name__ == "__main__":
    main()