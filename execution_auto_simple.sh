#!/bin/bash
# 🚀 EXÉCUTION AUTOMATIQUE OPTIMALE - VERSION BASH
# ================================================

echo "🚀 DÉMARRAGE DE L'EXÉCUTION AUTOMATIQUE OPTIMALE"
echo "=================================================="

# Configuration
cd /workspaces/supabase
source .env 2>/dev/null || echo "⚠️  Fichier .env non trouvé"

echo ""
echo "📋 ORDRE D'EXÉCUTION:"
echo "1. Test de connectivité"
echo "2. Backup de sécurité"
echo "3. Monitoring (risque faible)"
echo "4. Validation"
echo "5. Config PostgreSQL (avec confirmation)"
echo ""

read -p "❓ Continuer ? (o/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[OoYy]$ ]]; then
    echo "❌ Exécution annulée."
    exit 0
fi

echo ""
echo "🔧 ÉTAPE 1/5: Test de connectivité..."
echo "7" | python supabase_optimizer.py
if [ $? -ne 0 ]; then
    echo "❌ Échec du test de connectivité!"
    exit 1
fi

echo ""
echo "🔧 ÉTAPE 2/5: Backup de sécurité..."
read -p "❓ Créer un backup ? (o/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[OoYy]$ ]]; then
    echo "1" | python supabase_optimizer.py
fi

echo ""
echo "🔧 ÉTAPE 3/5: Installation monitoring (risque faible)..."
read -p "❓ Installer le monitoring ? (o/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[OoYy]$ ]]; then
    echo "2" | python supabase_optimizer.py
fi

echo ""
echo "🔧 ÉTAPE 4/5: Validation post-exécution..."
echo "5" | python supabase_optimizer.py

echo ""
echo "🔧 ÉTAPE 5/5: Configuration PostgreSQL (RISQUE MOYEN)..."
echo "⚠️  ATTENTION: Contacter Supabase support recommandé!"
read -p "❓ Appliquer la config PostgreSQL ? (o/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[OoYy]$ ]]; then
    read -p "❓ Êtes-vous SÛR ? (o/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[OoYy]$ ]]; then
        echo "3" | python supabase_optimizer.py
    fi
fi

echo ""
echo "🏆 EXÉCUTION AUTOMATIQUE TERMINÉE !"
echo "✅ Vérifiez les logs et surveillez les performances."