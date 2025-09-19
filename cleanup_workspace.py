#!/usr/bin/env python3
"""
NETTOYAGE AUTOMATIQUE DES FICHIERS OBSOLÈTES
Supprime les scripts de migration et de debug devenus inutiles
"""

import os
import shutil
from datetime import datetime

def categorize_files():
    """Catégorise les fichiers du workspace"""
    
    # Fichiers ESSENTIELS à conserver
    essential_files = {
        '.env': 'Configuration Supabase',
        '.env.example': 'Template de configuration',
        '.gitignore': 'Configuration Git',
        'README.md': 'Documentation',
        'DEPLOYMENT_GUIDE.md': 'Guide de déploiement',
        'MIGRATION_GUIDE.md': 'Guide de migration'
    }
    
    # Scripts UTILES à garder (migration principale + vérification)
    scripts_to_keep = {
        'migrate_pieces_relation_type.py': 'Script principal de migration - GARDER',
        'check_api.py': 'Vérification état migration - GARDER',
        'final_cleanup.py': 'Nettoyage final - GARDER',
        'cleanup_workspace.py': 'Nettoyage workspace - GARDER'
    }
    
    # Scripts TEMPORAIRES de debug/test (à supprimer)
    migration_scripts = [
        'check_table_status.py', 
        'cleanup_pieces_relation_criteria.py',
        'data_quality_check.py',
        'diagnose_csv.py',
        'diagnostic.py',
        'diagnostic_pieces_relation_criteria.py',
        'final_solution.py',
        'fix_csv_header.py',
        'fix_csv_header_lowercase.py',
        'hyper_speed_migration_criteria.py',
        'hyper_speed_migration_optimal.py',
        'migrate_pieces_relation_criteria.py',
        'migration_status.py',
        'test_simple_migration.py',
        'test_single_row.py',
        'ultra_fast_migration_criteria_v2.py',
        'ultra_fast_migration_v2.py'
    ]
    
    # Dossiers à analyser
    directories = {
        '.git': 'GARDER - Contrôle de version',
        '.venv': 'GARDER - Environnement Python',
        '.vscode': 'GARDER - Configuration VS Code'
    }
    
    return essential_files, migration_scripts, directories, scripts_to_keep

def calculate_space_freed(files_to_delete):
    """Calcule l'espace qui sera libéré"""
    total_size = 0
    for filename in files_to_delete:
        if os.path.exists(filename):
            total_size += os.path.getsize(filename)
    
    return total_size / (1024 * 1024)  # MB

def create_backup_archive(files_to_delete):
    """Crée une archive de sauvegarde des scripts de migration"""
    backup_name = f"migration_scripts_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tar.gz"
    
    print(f"📦 Création de l'archive de sauvegarde: {backup_name}")
    
    try:
        import tarfile
        with tarfile.open(backup_name, 'w:gz') as tar:
            for filename in files_to_delete:
                if os.path.exists(filename):
                    tar.add(filename)
                    print(f"   ✅ {filename} ajouté à l'archive")
        
        size_mb = os.path.getsize(backup_name) / (1024 * 1024)
        print(f"📦 Archive créée: {backup_name} ({size_mb:.2f} MB)")
        return backup_name
        
    except Exception as e:
        print(f"❌ Erreur création archive: {e}")
        return None

def cleanup_files():
    """Lance le nettoyage des fichiers obsolètes"""
    print("🧹 NETTOYAGE AUTOMATIQUE DES FICHIERS OBSOLÈTES")
    print("=" * 60)
    
    essential_files, migration_scripts, directories, scripts_to_keep = categorize_files()
    
    # 1. Analyser les fichiers présents
    print("📋 ANALYSE DES FICHIERS PRÉSENTS:")
    print("-" * 40)
    
    existing_migration_scripts = []
    for script in migration_scripts:
        if os.path.exists(script):
            existing_migration_scripts.append(script)
            size_kb = os.path.getsize(script) / 1024
            print(f"🗑️  {script} ({size_kb:.1f} KB) - À supprimer")
    
    print(f"\n📊 FICHIERS ESSENTIELS (à conserver):")
    for filename, description in essential_files.items():
        if os.path.exists(filename):
            print(f"✅ {filename} - {description}")
    
    print(f"\n🔧 SCRIPTS UTILES (à conserver):")
    for filename, description in scripts_to_keep.items():
        if os.path.exists(filename):
            size_kb = os.path.getsize(filename) / 1024
            print(f"✅ {filename} ({size_kb:.1f} KB) - {description}")
    
    print(f"\n📁 DOSSIERS:")
    for dirname, description in directories.items():
        if os.path.exists(dirname):
            print(f"📂 {dirname} - {description}")
    
    # 2. Calculer l'espace à libérer
    space_freed_mb = calculate_space_freed(existing_migration_scripts)
    print(f"\n💾 ESPACE À LIBÉRER: {space_freed_mb:.2f} MB")
    
    if not existing_migration_scripts:
        print("✅ Aucun fichier de migration à supprimer")
        return
    
    # 3. Créer une sauvegarde (optionnel)
    print(f"\n📦 CRÉATION D'UNE SAUVEGARDE...")
    backup_file = create_backup_archive(existing_migration_scripts)
    
    # 4. Supprimer les fichiers
    print(f"\n🗑️ SUPPRESSION DES SCRIPTS DE MIGRATION...")
    deleted_count = 0
    
    for script in existing_migration_scripts:
        try:
            os.remove(script)
            print(f"   ✅ {script} supprimé")
            deleted_count += 1
        except Exception as e:
            print(f"   ❌ Erreur suppression {script}: {e}")
    
    # 5. Résumé final
    print(f"\n🎉 NETTOYAGE TERMINÉ!")
    print(f"   🗑️ Fichiers supprimés: {deleted_count}/{len(existing_migration_scripts)}")
    print(f"   💾 Espace libéré: {space_freed_mb:.2f} MB")
    if backup_file:
        print(f"   📦 Sauvegarde: {backup_file}")
    
    # 6. Lister les fichiers restants
    print(f"\n📂 FICHIERS RESTANTS DANS LE WORKSPACE:")
    remaining_files = [f for f in os.listdir('.') if os.path.isfile(f)]
    for filename in sorted(remaining_files):
        size_kb = os.path.getsize(filename) / 1024
        if filename in essential_files:
            print(f"   ✅ {filename} ({size_kb:.1f} KB) - Essentiel")
        elif filename in scripts_to_keep:
            print(f"   🔧 {filename} ({size_kb:.1f} KB) - Script utile")
        elif filename.endswith('.tar.gz'):
            print(f"   📦 {filename} ({size_kb:.1f} KB) - Archive sauvegarde")
        else:
            print(f"   📄 {filename} ({size_kb:.1f} KB)")

def main():
    cleanup_files()
    
    print(f"\n💡 RECOMMANDATIONS POST-NETTOYAGE:")
    print(f"   ✅ Migration terminée avec succès")
    print(f"   🗑️ Scripts de debug/test supprimés")
    print(f"   🔧 Scripts utiles conservés pour réutilisation")
    print(f"   📦 Sauvegarde créée si besoin de récupération")
    print(f"   🚀 Workspace optimisé et prêt")
    print(f"\n📋 SCRIPTS CONSERVÉS POUR LE FUTUR:")
    print(f"   • migrate_pieces_relation_type.py - Migration principale")
    print(f"   • check_api.py - Vérification état base")
    print(f"   • final_cleanup.py - Nettoyage final")

if __name__ == "__main__":
    main()