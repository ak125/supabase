#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;
const path = require('path');

const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;
const TEMP_DIR = './temp_images';

const CONCURRENT_UPLOADS = 20;   // Plus agressif pour les uploads

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();

// Augmenter les listeners
sftp.client.setMaxListeners(30);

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

async function getSupabaseFiles(folderName) {
    const files = new Set();
    let offset = 0;
    
    while (true) {
        const { data } = await supabase.storage
            .from('rack-images')
            .list(folderName, { limit: 1000, offset });
        
        if (!data || data.length === 0) break;
        
        data.forEach(file => files.add(file.name));
        
        if (data.length < 1000) break;
        offset += 1000;
    }
    
    return files;
}

async function findMissingFiles(folderName) {
    console.log(`\n🔍 Analyse du dossier ${folderName}...`);
    
    // Récupérer les fichiers du VPS
    const vpsPath = `${VPS_IMAGES_PATH}/${folderName}`;
    const vpsFiles = await sftp.list(vpsPath);
    const vpsImages = vpsFiles.filter(f => 
        f.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(f.name)
    );
    
    // Récupérer les fichiers de Supabase
    const supabaseFiles = await getSupabaseFiles(folderName);
    
    // Identifier les manquants
    const missing = vpsImages.filter(f => !supabaseFiles.has(f.name));
    
    console.log(`   VPS: ${vpsImages.length} images`);
    console.log(`   Supabase: ${supabaseFiles.size} images`);
    console.log(`   ⚠️  Manquant: ${missing.length} images`);
    
    return missing;
}

async function migrateMissingFiles(folderName, missingFiles) {
    if (missingFiles.length === 0) {
        console.log(`   ✅ Dossier ${folderName} déjà complet !`);
        return { success: missingFiles.length, failed: 0 };
    }
    
    console.log(`\n🚀 Migration de ${missingFiles.length} images manquantes...`);
    
    // Créer le dossier temporaire
    const localFolder = path.join(TEMP_DIR, folderName);
    await fs.mkdir(localFolder, { recursive: true });
    
    let uploaded = 0;
    let failed = 0;
    
    // Traiter par lots
    for (let i = 0; i < missingFiles.length; i += CONCURRENT_UPLOADS) {
        const batch = missingFiles.slice(i, i + CONCURRENT_UPLOADS);
        
        // Télécharger + Upload en une seule passe
        const promises = batch.map(async (file) => {
            const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName, file.name);
            const localPath = path.join(localFolder, file.name);
            
            try {
                // Télécharger
                await sftp.get(remotePath, localPath);
                
                // Uploader immédiatement
                const fileBuffer = await fs.readFile(localPath);
                const { error } = await supabase.storage
                    .from('rack-images')
                    .upload(`${folderName}/${file.name}`, fileBuffer, {
                        contentType: 'image/jpeg',
                        upsert: false
                    });
                
                // Supprimer le fichier local
                await fs.unlink(localPath);
                
                if (error) throw error;
                
                uploaded++;
                return true;
            } catch (err) {
                failed++;
                console.error(`   ❌ ${file.name}: ${err.message}`);
                return false;
            }
        });
        
        await Promise.allSettled(promises);
        
        console.log(`   📤 ${uploaded}/${missingFiles.length} uploadés (${failed} échecs)`);
    }
    
    return { success: uploaded, failed };
}

async function smartComplete() {
    console.log('🎯 COMPLÉTION INTELLIGENTE - MIGRATION OPTIMISÉE');
    console.log('=' .repeat(60));
    console.log('');
    
    if (!await connectToVPS()) {
        return;
    }
    
    // Récupérer tous les dossiers du VPS
    const vpsFolders = await sftp.list(VPS_IMAGES_PATH);
    const imageFolders = vpsFolders
        .filter(item => item.type === 'd' && /^\d+$/.test(item.name))
        .map(item => item.name)
        .sort((a, b) => parseInt(a) - parseInt(b));
    
    console.log(`📊 Analyse de ${imageFolders.length} dossiers...`);
    console.log('');
    
    let totalMissing = 0;
    let totalUploaded = 0;
    let totalFailed = 0;
    
    for (let i = 0; i < imageFolders.length; i++) {
        const folder = imageFolders[i];
        
        try {
            // Trouver les fichiers manquants
            const missingFiles = await findMissingFiles(folder);
            totalMissing += missingFiles.length;
            
            if (missingFiles.length > 0) {
                // Migrer uniquement les manquants
                const result = await migrateMissingFiles(folder, missingFiles);
                totalUploaded += result.success;
                totalFailed += result.failed;
                
                console.log(`   ✅ ${folder}: +${result.success} images`);
            }
            
            // Pause courte
            if (missingFiles.length > 0) {
                await new Promise(resolve => setTimeout(resolve, 1000));
            }
            
        } catch (err) {
            console.error(`❌ Erreur dossier ${folder}:`, err.message);
        }
        
        // Afficher progression tous les 10 dossiers
        if ((i + 1) % 10 === 0) {
            console.log(`\n📊 Progression: ${i + 1}/${imageFolders.length} dossiers`);
            console.log(`   Total uploadé: ${totalUploaded.toLocaleString()} images`);
            console.log('');
        }
    }
    
    await sftp.end();
    
    console.log('');
    console.log('🎉 COMPLÉTION TERMINÉE !');
    console.log('=' .repeat(60));
    console.log(`✅ Images manquantes détectées: ${totalMissing.toLocaleString()}`);
    console.log(`✅ Images uploadées: ${totalUploaded.toLocaleString()}`);
    console.log(`❌ Échecs: ${totalFailed.toLocaleString()}`);
    console.log('');
    console.log('🔄 Vérifier le total final avec:');
    console.log('   node quick_count.js');
}

smartComplete().catch(console.error);
