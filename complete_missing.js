#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;
const { spawn } = require('child_process');

const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();

async function connectToVPS() {
    try {
        const privateKey = await fs.readFile(SSH_KEY_PATH);
        await sftp.connect({
            host: VPS_HOST,
            port: 22,
            username: VPS_USER,
            privateKey: privateKey,
            passphrase: '07910554',
            keepaliveInterval: 30000,
            readyTimeout: 10000
        });
        return true;
    } catch (err) {
        console.error('❌ Erreur connexion VPS:', err.message);
        return false;
    }
}

async function identifyIncompleteFolders() {
    console.log('🔍 IDENTIFICATION DES DOSSIERS INCOMPLETS');
    console.log('=' .repeat(60));
    console.log('');

    if (!await connectToVPS()) {
        return [];
    }

    // Récupérer tous les dossiers du VPS
    const vpsFolders = await sftp.list(VPS_IMAGES_PATH);
    const vpsImageFolders = vpsFolders.filter(item => 
        item.type === 'd' && 
        item.name !== '.' && 
        item.name !== '..' &&
        /^\d+$/.test(item.name)
    );

    // Récupérer tous les dossiers de Supabase
    const { data: supabaseFolders } = await supabase.storage
        .from('rack-images')
        .list('', { limit: 1000 });

    console.log(`📊 Analyse de ${vpsImageFolders.length} dossiers...`);
    console.log('');

    const incompleteFolders = [];
    let checkedCount = 0;

    for (const vpsFolder of vpsImageFolders) {
        try {
            // Compter images sur VPS
            const vpsPath = `${VPS_IMAGES_PATH}/${vpsFolder.name}`;
            const vpsFiles = await sftp.list(vpsPath);
            const vpsImageCount = vpsFiles.filter(file => 
                file.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file.name)
            ).length;

            // Compter images sur Supabase
            let supabaseImageCount = 0;
            const supabaseFolder = supabaseFolders.find(f => f.name === vpsFolder.name);
            
            if (supabaseFolder) {
                let offset = 0;
                while (true) {
                    const { data: files } = await supabase.storage
                        .from('rack-images')
                        .list(vpsFolder.name, { limit: 1000, offset });
                    
                    if (!files || files.length === 0) break;
                    supabaseImageCount += files.length;
                    offset += 1000;
                    if (files.length < 1000) break;
                }
            }

            const missing = vpsImageCount - supabaseImageCount;
            
            if (missing > 0) {
                incompleteFolders.push({
                    name: vpsFolder.name,
                    vpsCount: vpsImageCount,
                    supabaseCount: supabaseImageCount,
                    missing: missing,
                    percentage: ((supabaseImageCount / vpsImageCount) * 100).toFixed(1)
                });
            }

            checkedCount++;
            if (checkedCount % 10 === 0) {
                console.log(`   ✓ Vérifié ${checkedCount}/${vpsImageFolders.length} dossiers...`);
            }

        } catch (err) {
            console.error(`❌ Erreur dossier ${vpsFolder.name}:`, err.message);
        }
    }

    await sftp.end();

    return incompleteFolders;
}

async function runCompleteMigration(folder, startFrom = 0) {
    return new Promise((resolve) => {
        console.log(`🚀 Migration complète: ${folder} (à partir de l'image ${startFrom})`);
        
        const child = spawn('node', ['fast_migration.js', 'migrate', folder, '999999'], {
            stdio: 'inherit'
        });
        
        child.on('close', (code) => {
            resolve({ success: code === 0, folder });
        });
        
        child.on('error', (err) => {
            resolve({ success: false, folder, error: err.message });
        });
    });
}

async function completeMigration() {
    console.log('🎯 COMPLÉTION DE LA MIGRATION');
    console.log('=' .repeat(60));
    console.log('');

    // Identifier les dossiers incomplets
    const incompleteFolders = await identifyIncompleteFolders();

    if (incompleteFolders.length === 0) {
        console.log('🎉 Aucun dossier incomplet trouvé !');
        console.log('✅ La migration est déjà à 100% !');
        return;
    }

    // Trier par nombre d'images manquantes (priorité aux gros manques)
    incompleteFolders.sort((a, b) => b.missing - a.missing);

    console.log('');
    console.log(`📊 ${incompleteFolders.length} DOSSIERS INCOMPLETS DÉTECTÉS`);
    console.log('=' .repeat(60));
    
    let totalMissing = 0;
    console.log('');
    console.log('Dossier  | VPS      | Supabase | Manquant | %');
    console.log('-' .repeat(60));
    
    incompleteFolders.forEach(folder => {
        totalMissing += folder.missing;
        console.log(
            `${folder.name.padEnd(8)} | ` +
            `${folder.vpsCount.toLocaleString().padStart(8)} | ` +
            `${folder.supabaseCount.toLocaleString().padStart(8)} | ` +
            `${folder.missing.toLocaleString().padStart(8)} | ` +
            `${folder.percentage}%`
        );
    });

    console.log('-' .repeat(60));
    console.log(`TOTAL    |          |          | ${totalMissing.toLocaleString().padStart(8)} |`);

    console.log('');
    console.log(`🎯 Total à migrer : ${totalMissing.toLocaleString()} images`);
    console.log('');
    console.log('🚀 Début de la migration de complétion...');
    console.log('=' .repeat(60));

    const progressFile = './completion_progress.json';
    let completedFolders = [];
    
    try {
        const data = await fs.readFile(progressFile, 'utf8');
        const progress = JSON.parse(data);
        completedFolders = progress.completed || [];
    } catch (err) {
        // Pas de fichier de progression, on commence à zéro
    }

    let successCount = 0;
    let failCount = 0;

    for (let i = 0; i < incompleteFolders.length; i++) {
        const folder = incompleteFolders[i];
        
        if (completedFolders.includes(folder.name)) {
            console.log(`⏭️  Dossier ${folder.name} déjà complété`);
            successCount++;
            continue;
        }

        console.log(`\n📁 ${i + 1}/${incompleteFolders.length}: ${folder.name}`);
        console.log(`   ⚠️  ${folder.missing.toLocaleString()} images manquantes`);
        
        const result = await runCompleteMigration(folder.name);
        
        if (result.success) {
            completedFolders.push(folder.name);
            successCount++;
            console.log(`✅ ${folder.name} complété`);
        } else {
            failCount++;
            console.log(`❌ ${folder.name} échoué`);
        }

        // Sauvegarder la progression
        await fs.writeFile(progressFile, JSON.stringify({
            completed: completedFolders,
            lastUpdate: new Date().toISOString()
        }, null, 2));

        // Pause entre migrations
        if (i < incompleteFolders.length - 1) {
            console.log('⏸️  Pause 2s...');
            await new Promise(resolve => setTimeout(resolve, 2000));
        }
    }

    console.log('');
    console.log('🎉 COMPLÉTION TERMINÉE !');
    console.log('=' .repeat(60));
    console.log(`✅ Succès: ${successCount} dossiers`);
    console.log(`❌ Échecs: ${failCount} dossiers`);
    console.log('');
    console.log('🔄 Lancer une nouvelle vérification avec:');
    console.log('   node quick_count.js');
}

const command = process.argv[2];

if (command === 'identify') {
    identifyIncompleteFolders().then(folders => {
        console.log('');
        console.log(`🎯 ${folders.length} dossiers incomplets identifiés`);
    }).catch(console.error);
} else if (command === 'complete') {
    completeMigration().catch(console.error);
} else {
    console.log('🎯 COMPLÉTION DE MIGRATION');
    console.log('=' .repeat(40));
    console.log('');
    console.log('Usage:');
    console.log('  node complete_missing.js identify  - Identifier les dossiers incomplets');
    console.log('  node complete_missing.js complete  - Compléter la migration');
    console.log('');
    console.log('📊 Cible: Atteindre 100% des ~2.7M images');
}