#!/bin/bash
# 🚀 SCRIPT D'EXÉCUTION SÉCURISÉ - OPTIMISATION SUPABASE
# Exécute les scripts de correction selon le plan validé

set -e  # Arrêt en cas d'erreur

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="/workspaces/supabase/fix_scripts_20250919_183555"
BACKUP_DIR="/workspaces/supabase/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo -e "${BLUE}🚀 SCRIPT D'EXÉCUTION SÉCURISÉ - OPTIMISATION SUPABASE${NC}"
echo -e "${BLUE}================================================================${NC}"
echo "Timestamp: $TIMESTAMP"
echo "Scripts: $SCRIPT_DIR"
echo ""

# Vérifications préliminaires
echo -e "${YELLOW}🔍 VÉRIFICATIONS PRÉLIMINAIRES${NC}"
echo -e "${YELLOW}--------------------------------${NC}"

# Vérifier DATABASE_URL
if [ -z "$DATABASE_URL" ]; then
    echo -e "${RED}❌ DATABASE_URL non configuré${NC}"
    echo "Configurez la variable d'environnement DATABASE_URL"
    exit 1
fi
echo -e "${GREEN}✅ DATABASE_URL configuré${NC}"

# Vérifier la connexion
echo "🔗 Test de connexion..."
if psql "$DATABASE_URL" -c "SELECT version();" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Connexion PostgreSQL OK${NC}"
else
    echo -e "${RED}❌ Impossible de se connecter à PostgreSQL${NC}"
    echo "Vérifiez votre connexion et DATABASE_URL"
    exit 1
fi

# Vérifier l'espace disque
echo "💾 Vérification espace disque..."
DISK_USAGE=$(df -h . | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 90 ]; then
    echo -e "${YELLOW}⚠️ Espace disque faible: ${DISK_USAGE}%${NC}"
    echo "Assurez-vous d'avoir suffisamment d'espace pour le backup"
fi

# Fonction pour le backup
create_backup() {
    echo -e "\n${BLUE}💾 CRÉATION DU BACKUP${NC}"
    echo -e "${BLUE}=====================${NC}"
    
    # Créer le dossier de backup
    mkdir -p "$BACKUP_DIR"
    
    BACKUP_FILE="$BACKUP_DIR/backup_supabase_$TIMESTAMP.dump"
    
    echo "📁 Fichier de backup: $BACKUP_FILE"
    echo "⏳ Création du backup en cours..."
    
    if pg_dump -Fc -f "$BACKUP_FILE" "$DATABASE_URL"; then
        echo -e "${GREEN}✅ Backup créé avec succès${NC}"
        
        # Vérifier le backup
        echo "🔍 Vérification du backup..."
        if pg_restore --list "$BACKUP_FILE" > /dev/null 2>&1; then
            echo -e "${GREEN}✅ Backup valide${NC}"
            BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
            echo "📊 Taille du backup: $BACKUP_SIZE"
        else
            echo -e "${RED}❌ Backup corrompu${NC}"
            return 1
        fi
    else
        echo -e "${RED}❌ Échec de création du backup${NC}"
        return 1
    fi
}

# Fonction pour exécuter un script
execute_script() {
    local script_name=$1
    local description=$2
    local risk_level=$3
    
    echo -e "\n${BLUE}🔧 EXÉCUTION: $script_name${NC}"
    echo -e "${BLUE}$(printf '=%.0s' {1..50})${NC}"
    echo "📝 Description: $description"
    echo "🚨 Niveau de risque: $risk_level"
    
    # Demander confirmation pour scripts à risque moyen/élevé
    if [ "$risk_level" = "MEDIUM" ] || [ "$risk_level" = "HIGH" ]; then
        echo -e "${YELLOW}⚠️ Ce script nécessite une attention particulière${NC}"
        read -p "Continuer l'exécution? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            echo -e "${YELLOW}⏸️ Exécution annulée par l'utilisateur${NC}"
            return 1
        fi
    fi
    
    local script_path="$SCRIPT_DIR/$script_name"
    
    if [ ! -f "$script_path" ]; then
        echo -e "${RED}❌ Script non trouvé: $script_path${NC}"
        return 1
    fi
    
    echo "⏳ Exécution en cours..."
    start_time=$(date +%s)
    
    if psql "$DATABASE_URL" -f "$script_path"; then
        end_time=$(date +%s)
        duration=$((end_time - start_time))
        echo -e "${GREEN}✅ Script exécuté avec succès (${duration}s)${NC}"
    else
        echo -e "${RED}❌ Erreur lors de l'exécution${NC}"
        return 1
    fi
}

# Fonction de validation post-exécution
validate_results() {
    echo -e "\n${BLUE}✅ VALIDATION POST-EXÉCUTION${NC}"
    echo -e "${BLUE}==============================${NC}"
    
    echo "🔍 Test des vues de monitoring..."
    
    # Tester v_table_health
    if psql "$DATABASE_URL" -c "SELECT * FROM v_table_health LIMIT 1;" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Vue v_table_health fonctionnelle${NC}"
    else
        echo -e "${RED}❌ Problème avec v_table_health${NC}"
    fi
    
    # Tester v_index_usage
    if psql "$DATABASE_URL" -c "SELECT * FROM v_index_usage LIMIT 1;" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Vue v_index_usage fonctionnelle${NC}"
    else
        echo -e "${RED}❌ Problème avec v_index_usage${NC}"
    fi
    
    # Tester la fonction de santé
    if psql "$DATABASE_URL" -c "SELECT * FROM check_database_health();" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Fonction check_database_health fonctionnelle${NC}"
    else
        echo -e "${RED}❌ Problème avec check_database_health${NC}"
    fi
}

# Menu principal
show_menu() {
    echo -e "\n${BLUE}📋 OPTIONS D'EXÉCUTION${NC}"
    echo -e "${BLUE}=======================${NC}"
    echo "1. Backup seulement"
    echo "2. Monitoring setup (04_monitoring_setup.sql) - RISQUE LOW"
    echo "3. Configuration PostgreSQL (03_postgresql_config.sql) - RISQUE MEDIUM"
    echo "4. Exécution complète (backup + tous les scripts)"
    echo "5. Validation post-exécution seulement"
    echo "6. Afficher le plan d'exécution"
    echo "0. Quitter"
    echo ""
}

# Boucle principale
while true; do
    show_menu
    read -p "Votre choix (0-6): " choice
    
    case $choice in
        1)
            create_backup
            ;;
        2)
            echo -e "\n${GREEN}🔧 EXÉCUTION DU MONITORING SETUP${NC}"
            if create_backup; then
                execute_script "04_monitoring_setup.sql" "Création des vues de monitoring" "LOW"
                validate_results
            fi
            ;;
        3)
            echo -e "\n${YELLOW}🔧 EXÉCUTION DE LA CONFIGURATION POSTGRESQL${NC}"
            echo -e "${YELLOW}⚠️ ATTENTION: Ce script peut nécessiter un redémarrage${NC}"
            if create_backup; then
                execute_script "03_postgresql_config.sql" "Configuration PostgreSQL" "MEDIUM"
                echo -e "${YELLOW}📝 Note: Un redémarrage PostgreSQL peut être nécessaire${NC}"
            fi
            ;;
        4)
            echo -e "\n${BLUE}🚀 EXÉCUTION COMPLÈTE${NC}"
            if create_backup; then
                execute_script "04_monitoring_setup.sql" "Création des vues de monitoring" "LOW" && \
                execute_script "03_postgresql_config.sql" "Configuration PostgreSQL" "MEDIUM"
                validate_results
                echo -e "\n${GREEN}🎉 Exécution complète terminée!${NC}"
            fi
            ;;
        5)
            validate_results
            ;;
        6)
            echo -e "\n${BLUE}📖 PLAN D'EXÉCUTION${NC}"
            if [ -f "/workspaces/supabase/execution_plan_secure.md" ]; then
                head -30 "/workspaces/supabase/execution_plan_secure.md"
                echo "..."
                echo "📄 Voir le fichier complet: execution_plan_secure.md"
            else
                echo -e "${RED}❌ Plan d'exécution non trouvé${NC}"
            fi
            ;;
        0)
            echo -e "${GREEN}👋 Au revoir!${NC}"
            break
            ;;
        *)
            echo -e "${RED}❌ Option invalide${NC}"
            ;;
    esac
    
    if [ "$choice" != "0" ] && [ "$choice" != "6" ]; then
        echo ""
        read -p "Appuyez sur Entrée pour continuer..."
    fi
done