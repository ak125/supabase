#!/bin/bash

echo "🎯 Stratégies de migration recommandées"
echo "====================================="
echo ""
echo "Volume total détecté : 198GB / 2.6M fichiers"
echo ""
echo "📋 OPTIONS DISPONIBLES :"
echo ""
echo "1️⃣  MIGRATION COMPLÈTE"
echo "   • Tout migrer vers Supabase Storage"
echo "   • Temps : Plusieurs jours"
echo "   • Coût Supabase : ~200€/mois pour 200GB"
echo ""
echo "2️⃣  MIGRATION SÉLECTIVE"
echo "   • Choisir les dossiers les plus importants"
echo "   • Ex: dossiers 13, 123, 101 (les plus volumineux)"
echo "   • Temps : Quelques heures"
echo ""
echo "3️⃣  MIGRATION PAR ÉTAPES"
echo "   • Migrer dossier par dossier"
echo "   • Commencer par un petit dossier test"
echo "   • Puis continuer selon besoins"
echo ""
echo "4️⃣  MIGRATION ÉCHANTILLON"
echo "   • 100-1000 images pour tester"
echo "   • Validation du processus"
echo "   • Temps : 10-30 minutes"
echo ""
echo "💡 RECOMMANDATION :"
echo "   Commencer par l'option 4️⃣  (échantillon) pour valider"
echo "   puis passer à l'option 3️⃣  (par étapes)"
echo ""

read -p "Quelle option choisissez-vous (1-4) ? " choice

case $choice in
    1)
        echo "🚀 Préparation migration complète..."
        echo "⚠️  ATTENTION : Cela va prendre TRÈS longtemps !"
        read -p "Êtes-vous sûr ? (oui/non) " confirm
        if [ "$confirm" = "oui" ]; then
            echo "Migration complète sélectionnée"
        else
            echo "Migration annulée"
        fi
        ;;
    2)
        echo "📂 Dossiers les plus volumineux :"
        echo "   • 13 (181k fichiers, 7.4GB)"
        echo "   • 123 (87k fichiers, 7.8GB)" 
        echo "   • 101 (74k fichiers, 5.0GB)"
        echo "Migration sélective préparée"
        ;;
    3)
        echo "📝 Migration par étapes sélectionnée"
        echo "Commencer par le dossier le plus petit pour test"
        ;;
    4)
        echo "🧪 Migration échantillon sélectionnée"
        echo "Parfait pour tester le processus !"
        ;;
    *)
        echo "Option non valide"
        ;;
esac