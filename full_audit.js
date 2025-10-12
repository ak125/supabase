#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;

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
            passphrase: '07910554'
        });
        return true;
    } catch (err) {
        console.error('❌ Erreur connexion VPS:', err.message);
        return false;
    }
}

async function countVPSImages() {
    console.log('🔍 Comptage RÉEL des images sur le VPS...');
    
    const folders = await sftp.list(VPS_IMAGES_PATH);
    const imageFolders = folders.filter(item => 
        item.type === 'd' && 
        item.name !== '.' && 
        item.name !== '..' &&
        /^\d+$/.test(item.name)
    );

    console.log(`📂 ${imageFolders.length} dossiers trouvés sur le VPS`);
    console.log('');

    let totalVPSImages = 0;
    let totalVPSSize = 0;
    const folderStats = [];

    for (let i = 0; i < imageFolders.length; i++) {
        const folder = imageFolders[i];
        
        try {
            const remotePath = VPS_IMAGES_PATH + '/' + folder.name;
            const files = await sftp.list(remotePath);
            const imageFiles = files.filter(file => 
                file.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file.name)
            );
            
            const folderSize = imageFiles.reduce((sum, file) => sum + file.size, 0);
            totalVPSImages += imageFiles.length;
            totalVPSSize += folderSize;
            
            folderStats.push({
                name: folder.name,
                images: imageFiles.length,
                size: folderSize
            });

            if ((i + 1) % 10 === 0) {
                console.log(`   📊 Analysé ${i + 1}/${imageFolders.length} dossiers... (${totalVPSImages.toLocaleString()} images)`);
            }
            
        } catch (err) {
            console.error(`❌ Erreur dossier ${folder.name}:`, err.message);
            folderStats.push({
                name: folder.name,
                images: 0,
                size: 0,
                error: err.message
            });
        }
    }

    return { totalVPSImages, totalVPSSize, folderStats };
}

async function countSupabaseImages() {
    console.log('🔍 Comptage RÉEL des images sur Supabase...');
    
    // Récupérer tous les dossiers
    const { data: folders, error } = await supabase.storage
        .from('rack-images')
        .list('', { limit: 1000 });
        
    if (error) {
        console.error('❌ Erreur Supabase:', error.message);
        return { totalSupabaseImages: 0, folderStats: [] };
    }

    console.log(`📂 ${folders.length} dossiers trouvés sur Supabase`);
    console.log('');

    let totalSupabaseImages = 0;
    const folderStats = [];

    for (let i = 0; i < folders.length; i++) {
        const folder = folders[i];
        
        try {
            // Compter TOUS les fichiers dans le dossier (pas seulement 100)
            let allFiles = [];
            let offset = 0;
            const limit = 1000;
            
            while (true) {
                const { data: files, error: filesError } = await supabase.storage
                    .from('rack-images')
                    .list(folder.name, { 
                        limit: limit,
                        offset: offset
                    });
                    
                if (filesError) {
                    console.error(`❌ Erreur dossier ${folder.name}:`, filesError.message);
                    break;
                }
                
                if (!files || files.length === 0) {
                    break;
                }
                
                allFiles = allFiles.concat(files);
                offset += limit;
                
                if (files.length < limit) {
                    break; // Dernière page
                }
            }
            
            totalSupabaseImages += allFiles.length;
            folderStats.push({
                name: folder.name,
                images: allFiles.length
            });

            if ((i + 1) % 10 === 0) {
                console.log(`   📊 Analysé ${i + 1}/${folders.length} dossiers... (${totalSupabaseImages.toLocaleString()} images)`);
            }
            
        } catch (err) {
            console.error(`❌ Erreur dossier ${folder.name}:`, err.message);
            folderStats.push({
                name: folder.name,
                images: 0,
                error: err.message
            });
        }
    }

    return { totalSupabaseImages, folderStats };
}

async function fullAudit() {
    console.log('🔍 AUDIT COMPLET - COMPARAISON VPS vs SUPABASE');
    console.log('=' .repeat(70));
    console.log('');

    if (!await connectToVPS()) {
        console.error('❌ Impossible de se connecter au VPS');
        return;
    }

    // Comptage VPS
    console.log('1️⃣  ANALYSE VPS (source originale)');
    console.log('=' .repeat(40));
    const vpsResults = await countVPSImages();
    
    console.log('');
    console.log('2️⃣  ANALYSE SUPABASE (destination)');
    console.log('=' .repeat(40));
    const supabaseResults = await countSupabaseImages();

    await sftp.end();

    console.log('');
    console.log('📊 RÉSULTATS DE L\'AUDIT COMPLET');
    console.log('=' .repeat(50));
    console.log(`📂 VPS - Dossiers: ${vpsResults.folderStats.length}`);
    console.log(`🖼️  VPS - Images: ${vpsResults.totalVPSImages.toLocaleString()}`);
    console.log(`💾 VPS - Taille: ${(vpsResults.totalVPSSize / 1024 / 1024 / 1024).toFixed(2)} GB`);
    console.log('');
    console.log(`📂 Supabase - Dossiers: ${supabaseResults.folderStats.length}`);
    console.log(`🖼️  Supabase - Images: ${supabaseResults.totalSupabaseImages.toLocaleString()}`);
    console.log('');
    
    // Calcul du pourcentage migré
    const migrationPercentage = ((supabaseResults.totalSupabaseImages / vpsResults.totalVPSImages) * 100).toFixed(2);
    console.log(`📈 TAUX DE MIGRATION: ${migrationPercentage}%`);
    
    if (migrationPercentage < 100) {
        const missingImages = vpsResults.totalVPSImages - supabaseResults.totalSupabaseImages;
        console.log(`⚠️  Images manquantes: ${missingImages.toLocaleString()}`);
    }

    console.log('');
    console.log('📁 TOP 10 DOSSIERS LES PLUS VOLUMINEUX (VPS):');
    console.log('-' .repeat(50));
    const topFolders = vpsResults.folderStats
        .sort((a, b) => b.images - a.images)
        .slice(0, 10);
        
    topFolders.forEach((folder, i) => {
        const supabaseFolder = supabaseResults.folderStats.find(f => f.name === folder.name);
        const supabaseCount = supabaseFolder ? supabaseFolder.images : 0;
        const status = supabaseCount >= folder.images ? '✅' : '⚠️';
        
        console.log(`${(i + 1).toString().padStart(2)}. ${folder.name.padEnd(8)} | VPS: ${folder.images.toLocaleString().padStart(8)} | Supabase: ${supabaseCount.toLocaleString().padStart(8)} ${status}`);
    });

    console.log('');
    console.log('🔗 URL de vérification manuelle:');
    console.log(`${SUPABASE_URL}/storage/v1/object/public/rack-images/`);
    
    return {
        vpsTotal: vpsResults.totalVPSImages,
        supabaseTotal: supabaseResults.totalSupabaseImages,
        migrationPercentage: parseFloat(migrationPercentage)
    };
}

fullAudit().catch(console.error);