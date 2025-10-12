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

const CONCURRENT_UPLOADS = 25;

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();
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
            readyTimeout: 20000
        });
        return true;
    } catch (err) {
        console.error('❌ Erreur connexion VPS:', err.message);
        return false;
    }
}

async function getSupabaseFilesSet(folderName) {
    console.log(`   📥 Récupération liste Supabase...`);
    const files = new Set();
    let offset = 0;
    let batch = 0;
    
    while (true) {
        const { data } = await supabase.storage
            .from('rack-images')
            .list(folderName, { limit: 1000, offset });
        
        if (!data || data.length === 0) break;
        
        data.forEach(file => files.add(file.name));
        batch++;
        
        if (batch % 10 === 0) {
            console.log(`      ${files.size.toLocaleString()} fichiers récupérés...`);
        }
        
        if (data.length < 1000) break;
        offset += 1000;
    }
    
    console.log(`   ✅ ${files.size.toLocaleString()} fichiers Supabase`);
    return files;
}

async function getVPSFilesPaginated(folderName) {
    console.log(`   📥 Analyse VPS par pagination...`);
    
    const vpsPath = `${VPS_IMAGES_PATH}/${folderName}`;
    const allFiles = [];
    let offset = 0;
    const limit = 5000; // Lire par paquets de 5000
    
    while (true) {
        try {
            // Utiliser ls avec pagination via SSH
            const command = `ls -1 ${vpsPath} | tail -n +${offset + 1} | head -n ${limit}`;
            const result = await new Promise((resolve, reject) => {
                sftp.client.exec(command, (err, stream) => {
                    if (err) return reject(err);
                    
                    let output = '';
                    stream.on('data', (data) => {
                        output += data.toString();
                    });
                    stream.on('close', () => {
                        resolve(output);
                    });
                    stream.on('error', reject);
                });
            });
            
            const files = result.trim().split('\n').filter(f => 
                f && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(f)
            );
            
            if (files.length === 0) break;
            
            allFiles.push(...files);
            offset += limit;
            
            console.log(`      ${allFiles.length.toLocaleString()} fichiers VPS scannés...`);
            
            if (files.length < limit) break;
            
        } catch (err) {
            console.error(`   ⚠️  Erreur pagination: ${err.message}`);
            break;
        }
    }
    
    console.log(`   ✅ ${allFiles.length.toLocaleString()} fichiers VPS`);
    return allFiles;
}

async function migrateHugeFolder(folderName) {
    console.log(`\n🔥 MIGRATION MASSIVE: Dossier ${folderName}`);
    console.log('=' .repeat(70));
    
    try {
        // Récupérer les listes complètes
        const [supabaseFiles, vpsFiles] = await Promise.all([
            getSupabaseFilesSet(folderName),
            getVPSFilesPaginated(folderName)
        ]);
        
        // Identifier les manquants
        const missing = vpsFiles.filter(f => !supabaseFiles.has(f));
        
        console.log('');
        console.log(`📊 RÉSULTAT:`);
        console.log(`   VPS: ${vpsFiles.length.toLocaleString()} images`);
        console.log(`   Supabase: ${supabaseFiles.size.toLocaleString()} images`);
        console.log(`   ⚠️  Manquant: ${missing.length.toLocaleString()} images`);
        
        if (missing.length === 0) {
            console.log(`   ✅ Dossier déjà complet !`);
            return { success: 0, failed: 0 };
        }
        
        console.log('');
        console.log(`🚀 Migration des ${missing.length.toLocaleString()} images manquantes...`);
        
        // Créer le dossier temporaire
        const localFolder = path.join(TEMP_DIR, folderName);
        await fs.mkdir(localFolder, { recursive: true });
        
        let uploaded = 0;
        let failed = 0;
        
        // Traiter par lots
        for (let i = 0; i < missing.length; i += CONCURRENT_UPLOADS) {
            const batch = missing.slice(i, i + CONCURRENT_UPLOADS);
            
            const promises = batch.map(async (fileName) => {
                const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName, fileName);
                const localPath = path.join(localFolder, fileName);
                
                try {
                    // Télécharger
                    await sftp.get(remotePath, localPath);
                    
                    // Uploader
                    const fileBuffer = await fs.readFile(localPath);
                    const { error } = await supabase.storage
                        .from('rack-images')
                        .upload(`${folderName}/${fileName}`, fileBuffer, {
                            contentType: 'image/jpeg',
                            upsert: false
                        });
                    
                    // Nettoyer
                    await fs.unlink(localPath);
                    
                    if (error) throw error;
                    
                    uploaded++;
                    return true;
                } catch (err) {
                    failed++;
                    if (failed % 100 === 0) {
                        console.error(`   ⚠️  ${failed} échecs cumulés`);
                    }
                    return false;
                }
            });
            
            await Promise.allSettled(promises);
            
            // Afficher progression tous les 100 images
            if ((i + CONCURRENT_UPLOADS) % 100 === 0 || i + CONCURRENT_UPLOADS >= missing.length) {
                console.log(`   📤 ${uploaded.toLocaleString()}/${missing.length.toLocaleString()} uploadés (${failed} échecs)`);
            }
        }
        
        return { success: uploaded, failed };
        
    } catch (err) {
        console.error(`❌ Erreur: ${err.message}`);
        return { success: 0, failed: 0 };
    }
}

async function processHugeFolders() {
    console.log('🎯 MIGRATION DES GROS DOSSIERS');
    console.log('=' .repeat(70));
    console.log('');
    
    if (!await connectToVPS()) {
        return;
    }
    
    // Les dossiers problématiques identifiés
    const hugeFolders = ['13', '30'];
    
    let totalUploaded = 0;
    let totalFailed = 0;
    
    for (const folder of hugeFolders) {
        const result = await migrateHugeFolder(folder);
        totalUploaded += result.success;
        totalFailed += result.failed;
        
        console.log('');
        console.log(`✅ Dossier ${folder}: +${result.success.toLocaleString()} images (${result.failed} échecs)`);
        console.log('');
        
        // Pause entre dossiers
        await new Promise(resolve => setTimeout(resolve, 2000));
    }
    
    await sftp.end();
    
    console.log('');
    console.log('🎉 MIGRATION DES GROS DOSSIERS TERMINÉE !');
    console.log('=' .repeat(70));
    console.log(`✅ Total uploadé: ${totalUploaded.toLocaleString()} images`);
    console.log(`❌ Total échecs: ${totalFailed.toLocaleString()}`);
    console.log('');
    console.log('🔄 Vérifier le total avec: node quick_count.js');
}

processHugeFolders().catch(console.error);
