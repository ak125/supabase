#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;
const path = require('path');

const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_S    console.log('');
    console.log('🚀 PHASE 2: MIGRATION DES DOSSIERS INCOMPLETS');
    console.log('=' .repeat(70));
    console.log(`📊 ${incompleteFolders.length} dossiers à traiter\n`);
    
    // La connexion est déjà établie depuis Phase 1
    // Si pas de connexion (cache utilisé), on se connecte
    if (!sftp.client || !sftp.client.sftp) {
        if (!await connectToVPS()) {
            return;
        }
    }
    
    const startTime = Date.now();E_KEY;
const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;
const TEMP_DIR = './temp_images';

// Configuration ULTRA AGGRESSIVE
const CONCURRENT_DOWNLOADS = 10;
const CONCURRENT_UPLOADS = 20;
const BATCH_SIZE = 100;
const MAX_FILE_SIZE = 50 * 1024 * 1024; // 50MB au lieu de 10MB

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();
sftp.client.setMaxListeners(50);

let globalStats = {
    totalProcessed: 0,
    totalUploaded: 0,
    totalFailed: 0,
    totalSkipped: 0
};

// Cache des dossiers analysés
const CACHE_FILE = './incomplete_folders_cache.json';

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
            readyTimeout: 20000
        });
        console.log('✅ Connexion VPS établie');
        return true;
    } catch (err) {
        console.error('❌ Erreur connexion VPS:', err.message);
        return false;
    }
}

async function getSupabaseFilesSet(folderName) {
    const files = new Set();
    let offset = 0;
    
    while (true) {
        try {
            const { data, error } = await supabase.storage
                .from('rack-images')
                .list(folderName, { limit: 1000, offset });
            
            if (error || !data || data.length === 0) break;
            
            data.forEach(file => files.add(file.name));
            
            if (data.length < 1000) break;
            offset += 1000;
        } catch (err) {
            break;
        }
    }
    
    return files;
}

async function quickCountFolder(folderName) {
    // Compte rapide via commande SSH
    try {
        const vpsCount = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH}/${folderName} -maxdepth 1 -type f \\( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.gif' -o -iname '*.bmp' -o -iname '*.webp' \\) | wc -l`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(parseInt(output.trim())); });
                stream.on('error', reject);
            });
        });
        
        // Compte Supabase
        let supabaseCount = 0;
        let offset = 0;
        while (true) {
            const { data } = await supabase.storage
                .from('rack-images')
                .list(folderName, { limit: 1000, offset });
            
            if (!data || data.length === 0) break;
            supabaseCount += data.length;
            if (data.length < 1000) break;
            offset += 1000;
        }
        
        return { vpsCount, supabaseCount, missing: vpsCount - supabaseCount };
    } catch (err) {
        return null;
    }
}

async function identifyIncompleteFolders() {
    console.log('🔍 PHASE 1: IDENTIFICATION DES DOSSIERS INCOMPLETS');
    console.log('=' .repeat(70));
    console.log('');
    
    // Vérifier si on a déjà un cache
    try {
        const cached = await fs.readFile(CACHE_FILE, 'utf8');
        const data = JSON.parse(cached);
        console.log('📦 Cache trouvé avec analyse précédente');
        console.log(`   ${data.incompleteFolders.length} dossiers incomplets identifiés`);
        console.log(`   Analysé le: ${new Date(data.timestamp).toLocaleString()}`);
        console.log('');
        console.log('❓ Utiliser le cache? (y/n) Ou relancer l\'identification...');
        console.log('   Pour réutiliser: Continuez directement');
        console.log('   Pour ré-analyser: Supprimez incomplete_folders_cache.json et relancez');
        return data.incompleteFolders;
    } catch {
        // Pas de cache, on analyse
    }
    
    if (!await connectToVPS()) {
        return [];
    }
    
    // Récupérer tous les dossiers
    const vpsFolders = await sftp.list(VPS_IMAGES_PATH);
    const imageFolders = vpsFolders
        .filter(item => item.type === 'd' && /^\d+$/.test(item.name))
        .map(item => item.name)
        .sort((a, b) => parseInt(a) - parseInt(b));
    
    console.log(`📊 Analyse rapide de ${imageFolders.length} dossiers...\n`);
    
    const incompleteFolders = [];
    let totalMissing = 0;
    
    for (let i = 0; i < imageFolders.length; i++) {
        const folder = imageFolders[i];
        
        try {
            const counts = await quickCountFolder(folder);
            
            if (counts && counts.missing > 0) {
                incompleteFolders.push({
                    name: folder,
                    vpsCount: counts.vpsCount,
                    supabaseCount: counts.supabaseCount,
                    missing: counts.missing
                });
                totalMissing += counts.missing;
                console.log(`   ⚠️  ${folder}: ${counts.missing.toLocaleString()} images manquantes`);
            }
            
            if ((i + 1) % 20 === 0) {
                console.log(`   ✓ ${i + 1}/${imageFolders.length} dossiers vérifiés...`);
            }
        } catch (err) {
            console.error(`   ❌ ${folder}: Erreur`);
        }
    }
    
    // Sauvegarder le cache
    await fs.writeFile(CACHE_FILE, JSON.stringify({
        timestamp: new Date().toISOString(),
        incompleteFolders,
        totalMissing
    }, null, 2));
    
    console.log('');
    console.log('📊 RÉSULTAT DE L\'IDENTIFICATION:');
    console.log('=' .repeat(70));
    console.log(`✅ Dossiers complets: ${imageFolders.length - incompleteFolders.length}`);
    console.log(`⚠️  Dossiers incomplets: ${incompleteFolders.length}`);
    console.log(`📉 Total manquant: ${totalMissing.toLocaleString()} images`);
    console.log('');
    console.log('💾 Résultats sauvegardés dans: incomplete_folders_cache.json');
    console.log('');
    
    return incompleteFolders;
}

async function downloadAndUploadBatch(folderName, files, batchIndex) {
    const localFolder = path.join(TEMP_DIR, folderName);
    await fs.mkdir(localFolder, { recursive: true });
    
    const results = await Promise.allSettled(
        files.map(async (file) => {
            const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName, file.name);
            const localPath = path.join(localFolder, file.name);
            
            try {
                // Télécharger
                await sftp.get(remotePath, localPath);
                
                // Vérifier la taille
                const stats = await fs.stat(localPath);
                if (stats.size > MAX_FILE_SIZE) {
                    await fs.unlink(localPath);
                    globalStats.totalSkipped++;
                    return { status: 'skipped', reason: 'too_large' };
                }
                
                // Uploader
                const fileBuffer = await fs.readFile(localPath);
                const { error } = await supabase.storage
                    .from('rack-images')
                    .upload(`${folderName}/${file.name}`, fileBuffer, {
                        contentType: file.name.endsWith('.bmp') ? 'image/bmp' : 'image/jpeg',
                        upsert: false
                    });
                
                // Nettoyer
                await fs.unlink(localPath);
                
                if (error) {
                    if (error.message.includes('already exists')) {
                        globalStats.totalSkipped++;
                        return { status: 'skipped', reason: 'exists' };
                    }
                    throw error;
                }
                
                globalStats.totalUploaded++;
                return { status: 'success' };
                
            } catch (err) {
                globalStats.totalFailed++;
                try {
                    await fs.unlink(localPath);
                } catch {}
                return { status: 'failed', error: err.message };
            }
        })
    );
    
    globalStats.totalProcessed += files.length;
    
    const success = results.filter(r => r.value?.status === 'success').length;
    return success;
}

async function ultimateMigrationFolder(folderName) {
    console.log(`\n📁 Dossier ${folderName}`);
    
    try {
        // Récupérer les fichiers existants sur Supabase
        const supabaseFiles = await getSupabaseFilesSet(folderName);
        
        // Lister tous les fichiers VPS
        const vpsPath = `${VPS_IMAGES_PATH}/${folderName}`;
        const vpsFiles = await sftp.list(vpsPath);
        const imageFiles = vpsFiles.filter(f => 
            f.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(f.name)
        );
        
        // Identifier les manquants
        const missingFiles = imageFiles.filter(f => !supabaseFiles.has(f.name));
        
        if (missingFiles.length === 0) {
            console.log(`   ✅ Complet (${imageFiles.length} images)`);
            return;
        }
        
        console.log(`   📊 VPS: ${imageFiles.length} | Supabase: ${supabaseFiles.size} | Manquant: ${missingFiles.length}`);
        console.log(`   🚀 Migration en cours...`);
        
        // Traiter par lots
        for (let i = 0; i < missingFiles.length; i += BATCH_SIZE) {
            const batch = missingFiles.slice(i, i + BATCH_SIZE);
            await downloadAndUploadBatch(folderName, batch, Math.floor(i / BATCH_SIZE) + 1);
            
            if ((i + BATCH_SIZE) % 500 === 0) {
                console.log(`      ${i + BATCH_SIZE}/${missingFiles.length} traités...`);
            }
        }
        
        console.log(`   ✅ ${folderName}: +${globalStats.totalUploaded} images`);
        
    } catch (err) {
        console.error(`   ❌ Erreur: ${err.message}`);
    }
}

async function ultimateCompleteMigration() {
    console.log('🚀 MIGRATION ULTIME - COMPLÉTION À 100%');
    console.log('=' .repeat(70));
    console.log('Configuration:');
    console.log(`  - Taille max: ${MAX_FILE_SIZE / 1024 / 1024}MB`);
    console.log(`  - Downloads concurrents: ${CONCURRENT_DOWNLOADS}`);
    console.log(`  - Uploads concurrents: ${CONCURRENT_UPLOADS}`);
    console.log(`  - Taille batch: ${BATCH_SIZE}`);
    console.log('');
    console.log('🎯 Objectif: Migrer les ~511,000 images manquantes');
    console.log('');
    
    // PHASE 1: Identifier les dossiers incomplets
    const incompleteFolders = await identifyIncompleteFolders();
    
    if (incompleteFolders.length === 0) {
        console.log('🎉 Aucun dossier incomplet ! Migration à 100% !');
        return;
    }
    
    // Trier par nombre d'images manquantes (plus gros d'abord)
    incompleteFolders.sort((a, b) => b.missing - a.missing);
    
    console.log('');
    console.log('� PHASE 2: MIGRATION DES DOSSIERS INCOMPLETS');
    console.log('=' .repeat(70));
    console.log(`📊 ${incompleteFolders.length} dossiers à traiter\n`);
    
    if (!await connectToVPS()) {
        return;
    }
    
    const startTime = Date.now();
    
    for (let i = 0; i < incompleteFolders.length; i++) {
        const folderInfo = incompleteFolders[i];
        console.log(`\n📁 [${i + 1}/${incompleteFolders.length}] Dossier ${folderInfo.name}`);
        console.log(`   📊 Manquant: ${folderInfo.missing.toLocaleString()} images`);
        
        await ultimateMigrationFolder(folderInfo.name);
        
        // Rapport tous les 10 dossiers
        if ((i + 1) % 10 === 0) {
            const elapsed = ((Date.now() - startTime) / 1000 / 60).toFixed(1);
            console.log(`\n📊 Progression globale: ${i + 1}/${incompleteFolders.length} dossiers (${elapsed} min)`);
            console.log(`   ✅ Uploadé: ${globalStats.totalUploaded.toLocaleString()}`);
            console.log(`   ⏭️  Ignoré: ${globalStats.totalSkipped.toLocaleString()}`);
            console.log(`   ❌ Échoué: ${globalStats.totalFailed.toLocaleString()}\n`);
        }
        
        // Pause courte
        await new Promise(resolve => setTimeout(resolve, 500));
    }
    
    await sftp.end();
    
    const totalTime = ((Date.now() - startTime) / 1000 / 60).toFixed(1);
    
    console.log('');
    console.log('🎉 MIGRATION ULTIME TERMINÉE !');
    console.log('=' .repeat(70));
    console.log(`⏱️  Temps total: ${totalTime} minutes`);
    console.log(`📊 Images traitées: ${globalStats.totalProcessed.toLocaleString()}`);
    console.log(`✅ Images uploadées: ${globalStats.totalUploaded.toLocaleString()}`);
    console.log(`⏭️  Images ignorées: ${globalStats.totalSkipped.toLocaleString()}`);
    console.log(`❌ Images échouées: ${globalStats.totalFailed.toLocaleString()}`);
    console.log('');
    
    const newTotal = 2269851 + globalStats.totalUploaded;
    const newRate = ((newTotal / 2781188) * 100).toFixed(2);
    
    console.log('📊 NOUVEAU STATUT:');
    console.log(`   Avant: 2,269,851 images (81.61%)`);
    console.log(`   Après: ${newTotal.toLocaleString()} images (${newRate}%)`);
    console.log('');
    console.log('🔄 Vérifier le total exact avec:');
    console.log('   node quick_count.js');
}

ultimateCompleteMigration().catch(console.error);
