#!/usr/bin/env node

require('dotenv').config();
const { spawn } = require('child_process');
const fs = require('fs').promises;

const PROGRESS_FILE = './mass_migration_progress.json';

async function loadProgress() {
    try {
        const data = await fs.readFile(PROGRESS_FILE, 'utf8');
        return JSON.parse(data);
    } catch (err) {
        return {
            completed: [],
            failed: [],
            inProgress: null,
            totalMigrated: 0,
            startTime: new Date().toISOString(),
            estimatedCompletion: null
        };
    }
}

async function saveProgress(progress) {
    await fs.writeFile(PROGRESS_FILE, JSON.stringify(progress, null, 2));
}

async function runMigration(folder, maxImages) {
    return new Promise((resolve, reject) => {
        const child = spawn('node', ['fast_migration.js', 'migrate', folder, maxImages.toString()], {
            stdio: 'inherit'
        });
        
        child.on('close', (code) => {
            if (code === 0) {
                resolve({ success: true, folder });
            } else {
                resolve({ success: false, folder, error: `Exit code: ${code}` });
            }
        });
        
        child.on('error', (err) => {
            resolve({ success: false, folder, error: err.message });
        });
    });
}

async function massiveMigration() {
    console.log('🚀 MIGRATION MASSIVE - Mode Turbo');
    console.log('=' .repeat(50));
    
    // Liste des dossiers à migrer (triés par priorité/taille)
    const folders = [
        // Petits/moyens dossiers d'abord
        { name: '154', limit: 5000 },
        { name: '159', limit: 5000 },
        { name: '4434', limit: 5000 },
        { name: '175', limit: 8000 },
        { name: '110', limit: 8000 },
        { name: '39', limit: 20000 },
        { name: '408', limit: 20000 },
        { name: '16', limit: 20000 },
        { name: '30', limit: 50000 },
        { name: '298', limit: 50000 },
        { name: '161', limit: 100000 },
        // Gros dossiers pour la fin
        { name: '13', limit: 200000 },
        { name: '123', limit: 100000 },
        { name: '101', limit: 75000 }
    ];
    
    const progress = await loadProgress();
    console.log(`📊 État: ${progress.completed.length} terminés, ${progress.failed.length} échoués`);
    
    for (let i = 0; i < folders.length; i++) {
        const folder = folders[i];
        
        // Vérifier si déjà fait
        if (progress.completed.some(c => c.folder === folder.name)) {
            console.log(`⏭️  Dossier ${folder.name} déjà migré`);
            continue;
        }
        
        console.log(`\n📁 ${i + 1}/${folders.length}: Migration ${folder.name} (max ${folder.limit})`);
        progress.inProgress = folder.name;
        await saveProgress(progress);
        
        const startTime = Date.now();
        const result = await runMigration(folder.name, folder.limit);
        const duration = (Date.now() - startTime) / 1000;
        
        if (result.success) {
            progress.completed.push({
                folder: folder.name,
                limit: folder.limit,
                duration: duration,
                timestamp: new Date().toISOString()
            });
            console.log(`✅ ${folder.name} terminé en ${duration.toFixed(1)}s`);
        } else {
            progress.failed.push({
                folder: folder.name,
                error: result.error,
                timestamp: new Date().toISOString()
            });
            console.log(`❌ ${folder.name} échoué: ${result.error}`);
        }
        
        progress.inProgress = null;
        await saveProgress(progress);
        
        // Pause entre migrations
        console.log('⏸️  Pause 2s...\n');
        await new Promise(resolve => setTimeout(resolve, 2000));
    }
    
    console.log('\n🎉 MIGRATION MASSIVE TERMINÉE !');
    console.log(`✅ ${progress.completed.length} succès`);
    console.log(`❌ ${progress.failed.length} échecs`);
}

async function showStatus() {
    const progress = await loadProgress();
    
    console.log('📊 STATUT MIGRATION MASSIVE');
    console.log('=' .repeat(40));
    console.log(`🕐 Début: ${new Date(progress.startTime).toLocaleString()}`);
    console.log(`📈 Terminés: ${progress.completed.length}`);
    console.log(`❌ Échoués: ${progress.failed.length}`);
    console.log(`🔄 En cours: ${progress.inProgress || 'Aucun'}`);
    
    if (progress.completed.length > 0) {
        console.log('\n✅ DOSSIERS TERMINÉS:');
        progress.completed.forEach((item, i) => {
            console.log(`   ${i + 1}. ${item.folder} (${item.limit} max) - ${item.duration.toFixed(1)}s`);
        });
        
        const totalTime = progress.completed.reduce((sum, item) => sum + item.duration, 0);
        console.log(`⏱️  Temps total: ${(totalTime / 60).toFixed(1)} minutes`);
    }
    
    if (progress.failed.length > 0) {
        console.log('\n❌ ÉCHECS:');
        progress.failed.forEach((item, i) => {
            console.log(`   ${i + 1}. ${item.folder}: ${item.error}`);
        });
    }
}

const command = process.argv[2];

switch (command) {
    case 'start':
        massiveMigration().catch(console.error);
        break;
    case 'status':
        showStatus().catch(console.error);
        break;
    default:
        console.log('🎯 MIGRATION MASSIVE');
        console.log('Usage:');
        console.log('  node massive_migration.js start   - Démarrer la migration massive');
        console.log('  node massive_migration.js status  - Voir le statut');
        console.log('');
        console.log('⚡ Vitesse estimée: 8000+ images/minute');
        console.log('🕐 Temps estimé total: 5-6 heures pour tout migrer');
}