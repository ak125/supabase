#!/bin/bash

# 🧹 Script de nettoyage des fichiers temporaires et obsolètes

echo "🧹 Nettoyage du workspace Supabase"
echo "===================================="
echo ""

# Fichiers à supprimer
FILES_TO_DELETE=(
    # Images temporaires (déjà migrées)
    "temp_images/"
    
    # Fichiers de progression (obsolètes)
    "complete_migration_progress.json"
    "completion_progress.json"
    "mass_migration_progress.json"
    "migration_progress.json"
    "incomplete_folders_cache.json"
    "simulation_results.json"
    
    # Dossiers de fix temporaires
    "fix_scripts_20250919_183149/"
    "fix_scripts_20250919_183401/"
    "fix_scripts_20250919_183555/"
    
    # Rapports d'audit anciens (on garde les MD principaux)
    "advanced_database_audit_20250919_143941.md"
    "advanced_database_audit_20250919_144023.md"
    "audit_report_20250919_133719.md"
    "pg_stat_analysis_20250919.md"
    "safety_validation_report_20250919_183149.md"
    "safety_validation_report_20250919_183401.md"
    "safety_validation_report_20250919_183555.md"
    "test_report_20250919_210652.md"
    
    # Scripts de migration obsolètes (migration terminée)
    "complete_migration.js"
    "complete_missing.js"
    "smart_complete.js"
    "ultimate_complete.js"
    "fast_migration.js"
    "massive_migration.js"
    "migrate_huge_folders.js"
    "migrate_images.js"
    "progressive_migration.js"
    "resume_migration.py"
    
    # Scripts d'exécution automatique obsolètes
    "execution_auto_simple.sh"
    "execution_automatique_final.py"
    "execution_automatique_optimale.py"
    "execution_simulator.py"
    
    # Scripts de comptage (gardons les essentiels)
    "accurate_count.js"
    "quick_count.js"
    "real_count.js"
    "check_migration_stats.js"
    
    # Scripts de diagnostic obsolètes
    "diagnose_missing.js"
    "deep_audit.js"
    "full_audit.js"
    
    # Fichiers de conversion
    "convert-key.py"
)

echo "📋 Fichiers et dossiers à supprimer :"
for item in "${FILES_TO_DELETE[@]}"; do
    if [ -e "$item" ]; then
        echo "  ✓ $item"
    fi
done

echo ""
read -p "Voulez-vous continuer avec la suppression ? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "🗑️  Suppression en cours..."
    
    deleted_count=0
    for item in "${FILES_TO_DELETE[@]}"; do
        if [ -e "$item" ]; then
            rm -rf "$item"
            echo "  ✓ Supprimé: $item"
            ((deleted_count++))
        fi
    done
    
    echo ""
    echo "✅ Nettoyage terminé !"
    echo "📊 $deleted_count éléments supprimés"
    
    echo ""
    echo "📁 Fichiers conservés (essentiels) :"
    echo "  • Guides et documentation (*.md)"
    echo "  • Scripts de connexion VPS"
    echo "  • Scripts de test et validation"
    echo "  • Optimisations Supabase"
    echo "  • Configuration package.json"
    
    echo ""
    echo "💡 Pour valider les changements :"
    echo "   git status"
    echo "   git add ."
    echo "   git commit -m 'chore: Clean up temporary and obsolete files'"
    echo "   git push origin main"
else
    echo ""
    echo "❌ Nettoyage annulé"
fi
