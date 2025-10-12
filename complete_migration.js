#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;
const { spawn } = require('child_process');

// Configuration
const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();

const COMPLETE_PROGRESS_FILE = './complete_migration_progress.json';

async function connectToVPS() {
    try {
        const privateKey = await fs.readFile(SSH_KEY_PATH);
        await sftp.connect({
            host: VPS_HOST,
            port: 22,
            username: VPS_USER,
            privateKey: privateKey,
            passphrase: '07910554'
        });
        return true;
    } catch (err) {
        console.error('❌ Erreur connexion VPS:', err.message);
        return false;
    }
}

async function getAllVPSFolders() {
    try {
        const folders = await sftp.list(VPS_IMAGES_PATH);
        return folders.filter(item => 
            item.type === 'd' && 
            item.name !== '.' && 
            item.name !== '..' &&
            /^\d+$/.test(item.name) // Seulement les dossiers numériques
        ).map(folder => folder.name).sort((a, b) => parseInt(a) - parseInt(b));
    } catch (err) {
        console.error('Erreur listage dossiers:', err.message);
        return [];
    }
}

async function getSupabaseFolders() {
    try {
        const { data: folders, error } = await supabase.storage.from('rack-images').list();
        if (error) {
            console.error('Erreur Supabase:', error.message);
            return [];
        }
        return folders.map(f => f.name);
    } catch (err) {
        console.error('Erreur récupération dossiers Supabase:', err.message);
        return [];
    }
}

async function loadCompleteProgress() {
    try {
        const data = await fs.readFile(COMPLETE_PROGRESS_FILE, 'utf8');
        return JSON.parse(data);
    } catch (err) {
        return {
            completed: [],
            failed: [],
            inProgress: null,
            totalFolders: 0,
            startTime: new Date().toISOString()
        };
    }
}

async function saveCompleteProgress(progress) {
    await fs.writeFile(COMPLETE_PROGRESS_FILE, JSON.stringify(progress, null, 2));
}

async function runMigration(folder, maxImages) {
    return new Promise((resolve, reject) => {
        console.log(`🚀 Lancement migration: ${folder} (max: ${maxImages})`);
        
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

async function estimateFolderSize(folderName) {
    try {
        const remotePath = VPS_IMAGES_PATH + '/' + folderName;
        const files = await sftp.list(remotePath);
        const imageFiles = files.filter(file => 
            file.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file.name)
        );
        return imageFiles.length;
    } catch (err) {
        return 0;
    }
}

async function completeAllMigration() {
    console.log('🌟 MIGRATION COMPLÈTE - TOUS LES DOSSIERS RACK');
    console.log('=' .repeat(60));
    console.log('');

    if (!await connectToVPS()) {
        console.error('❌ Impossible de se connecter au VPS');
        return;
    }

    // Récupérer tous les dossiers
    console.log('📂 Analyse de tous les dossiers...');
    const allVPSFolders = await getAllVPSFolders();
    const supabaseFolders = await getSupabaseFolders();
    
    console.log(`📊 Total dossiers VPS: ${allVPSFolders.length}`);
    console.log(`📊 Déjà sur Supabase: ${supabaseFolders.length}`);
    
    // Dossiers restants
    const remainingFolders = allVPSFolders.filter(folder => 
        !supabaseFolders.includes(folder)
    );
    
    console.log(`📊 Dossiers restants à migrer: ${remainingFolders.length}`);
    console.log('');

    if (remainingFolders.length === 0) {
        console.log('🎉 Tous les dossiers sont déjà migrés !');
        await sftp.end();
        return;
    }

    // Charger la progression
    const progress = await loadCompleteProgress();
    progress.totalFolders = remainingFolders.length;

    console.log('🔍 Estimation de la taille des premiers dossiers...');
    const foldersWithSizes = [];
    
    // Analyser les 20 premiers pour estimation
    for (let i = 0; i < Math.min(20, remainingFolders.length); i++) {
        const folder = remainingFolders[i];
        const size = await estimateFolderSize(folder);
        foldersWithSizes.push({ name: folder, estimatedImages: size });
        console.log(`   📁 ${folder}: ~${size} images`);
    }

    // Trier par taille (petits d'abord pour optimiser)
    foldersWithSizes.sort((a, b) => a.estimatedImages - b.estimatedImages);
    
    // Traiter tous les dossiers
    const allFoldersToProcess = [
        ...foldersWithSizes.map(f => f.name),
        ...remainingFolders.slice(20) // Ajouter le reste sans estimation
    ];

    console.log('');
    console.log(`🚀 Début de la migration complète (${allFoldersToProcess.length} dossiers)`);
    console.log('=' .repeat(60));

    for (let i = 0; i < allFoldersToProcess.length; i++) {
        const folder = allFoldersToProcess[i];
        
        // Vérifier si déjà fait
        if (progress.completed.includes(folder)) {
            console.log(`⏭️  Dossier ${folder} déjà migré (${i + 1}/${allFoldersToProcess.length})`);
            continue;
        }

        console.log(`\n📁 ${i + 1}/${allFoldersToProcess.length}: Migration du dossier ${folder}`);
        
        // Déterminer la limite basée sur la taille estimée
        const folderInfo = foldersWithSizes.find(f => f.name === folder);
        let maxImages = 50000; // Par défaut
        
        if (folderInfo) {
            if (folderInfo.estimatedImages < 1000) maxImages = 5000;
            else if (folderInfo.estimatedImages < 5000) maxImages = 10000;
            else if (folderInfo.estimatedImages < 20000) maxImages = 25000;
            else if (folderInfo.estimatedImages < 50000) maxImages = 75000;
            else maxImages = 100000;
        }

        console.log(`   📊 Limite configurée: ${maxImages} images`);
        
        progress.inProgress = folder;
        await saveCompleteProgress(progress);
        
        const startTime = Date.now();
        const result = await runMigration(folder, maxImages);
        const duration = (Date.now() - startTime) / 1000;
        
        if (result.success) {
            progress.completed.push(folder);
            console.log(`✅ ${folder} terminé en ${duration.toFixed(1)}s`);
        } else {
            progress.failed.push({
                folder: folder,
                error: result.error,
                timestamp: new Date().toISOString()
            });
            console.log(`❌ ${folder} échoué: ${result.error}`);
        }
        
        progress.inProgress = null;
        await saveCompleteProgress(progress);
        
        // Pause entre migrations
        if (i < allFoldersToProcess.length - 1) {
            console.log('⏸️  Pause 3s...');
            await new Promise(resolve => setTimeout(resolve, 3000));
        }
    }

    await sftp.end();
    
    console.log('\n🎉 MIGRATION COMPLÈTE TERMINÉE !');
    console.log(`✅ Succès: ${progress.completed.length}`);
    console.log(`❌ Échecs: ${progress.failed.length}`);
    console.log(`📊 Total traité: ${progress.completed.length + progress.failed.length} dossiers`);
}

async function showCompleteStatus() {
    const progress = await loadCompleteProgress();
    const supabaseFolders = await getSupabaseFolders();
    
    console.log('📊 STATUT MIGRATION COMPLÈTE');
    console.log('=' .repeat(50));
    console.log(`🕐 Début: ${new Date(progress.startTime).toLocaleString()}`);
    console.log(`📂 Dossiers sur Supabase: ${supabaseFolders.length}`);
    console.log(`✅ Terminés par ce script: ${progress.completed.length}`);
    console.log(`❌ Échoués: ${progress.failed.length}`);
    console.log(`🔄 En cours: ${progress.inProgress || 'Aucun'}`);
    
    if (progress.completed.length > 0) {
        console.log(`\n✅ DERNIERS DOSSIERS TERMINÉS:`);
        progress.completed.slice(-10).forEach((folder, i) => {
            console.log(`   ${progress.completed.length - 9 + i}. ${folder}`);
        });
    }
}

const command = process.argv[2];

switch (command) {
    case 'start':
        completeAllMigration().catch(console.error);
        break;
    case 'status':
        showCompleteStatus().catch(console.error);
        break;
    default:
        console.log('🌟 MIGRATION COMPLÈTE DE TOUS LES DOSSIERS');
        console.log('=' .repeat(50));
        console.log('');
        console.log('Usage:');
        console.log('  node complete_migration.js start   - Migrer TOUS les dossiers restants');
        console.log('  node complete_migration.js status  - Voir le statut');
        console.log('');
        console.log('📊 Ce script va migrer tous les ~136 dossiers de /var/www/html/rack/');
        console.log('⏱️  Estimation: plusieurs heures selon le volume total');
        console.log('🔄 Reprise automatique en cas d\'interruption');
}