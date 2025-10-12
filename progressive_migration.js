#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;
const path = require('path');

// Configuration
const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const BUCKET_NAME = process.env.BUCKET_NAME;
const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;
const TEMP_DIR = process.env.TEMP_DIR || './temp_images';

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();

// Fichier de progression
const PROGRESS_FILE = './migration_progress.json';

async function loadProgress() {
    try {
        const data = await fs.readFile(PROGRESS_FILE, 'utf8');
        return JSON.parse(data);
    } catch (err) {
        return {
            completed: [],
            failed: [],
            totalMigrated: 0,
            totalSize: 0,
            startTime: new Date().toISOString(),
            lastUpdate: null
        };
    }
}

async function saveProgress(progress) {
    progress.lastUpdate = new Date().toISOString();
    await fs.writeFile(PROGRESS_FILE, JSON.stringify(progress, null, 2));
}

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

async function getFolderInfo(folderName) {
    try {
        const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName);
        const files = await sftp.list(remotePath);
        const imageFiles = files.filter(file => 
            file.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file.name)
        );
        
        const totalSize = imageFiles.reduce((sum, file) => sum + file.size, 0);
        
        return {
            name: folderName,
            fileCount: imageFiles.length,
            totalSize: totalSize,
            sizeMB: (totalSize / 1024 / 1024).toFixed(2)
        };
    } catch (err) {
        return {
            name: folderName,
            fileCount: 0,
            totalSize: 0,
            sizeMB: 0,
            error: err.message
        };
    }
}

async function listAllFolders() {
    try {
        const folders = await sftp.list(VPS_IMAGES_PATH);
        return folders.filter(item => 
            item.type === 'd' && 
            item.name !== '.' && 
            item.name !== '..' &&
            /^\d+$/.test(item.name) // Seulement les dossiers numériques
        ).map(folder => folder.name);
    } catch (err) {
        console.error('Erreur listage dossiers:', err.message);
        return [];
    }
}

async function migrateSingleFolder(folderName, maxFiles = 10000) {
    console.log(`\n📁 Migration du dossier: ${folderName}`);
    console.log('=' .repeat(40));
    
    const startTime = Date.now();
    
    try {
        // Téléchargement
        const downloaded = await downloadImages(folderName, maxFiles);
        if (downloaded === 0) {
            return { success: false, error: 'Aucune image téléchargée' };
        }
        
        // Upload
        const { uploaded, failed } = await uploadToSupabase(folderName);
        
        const duration = ((Date.now() - startTime) / 1000).toFixed(1);
        
        console.log(`✅ Dossier ${folderName} terminé en ${duration}s`);
        console.log(`   📊 ${uploaded} succès, ${failed} échecs`);
        
        return {
            success: true,
            folderName,
            uploaded,
            failed,
            duration: parseFloat(duration)
        };
        
    } catch (err) {
        console.error(`❌ Erreur migration ${folderName}:`, err.message);
        return { success: false, error: err.message, folderName };
    }
}

async function downloadImages(folderName, maxFiles) {
    const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName);
    const localFolderPath = path.join(TEMP_DIR, folderName);
    
    try {
        await fs.mkdir(localFolderPath, { recursive: true });
        
        const files = await sftp.list(remotePath);
        const imageFiles = files.filter(file => 
            file.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file.name)
        ).slice(0, maxFiles);

        console.log(`📥 Téléchargement de ${imageFiles.length} images...`);
        
        let downloaded = 0;
        for (const file of imageFiles) {
            const remoteFile = path.posix.join(remotePath, file.name);
            const localFile = path.join(localFolderPath, file.name);
            
            try {
                await sftp.get(remoteFile, localFile);
                downloaded++;
                if (downloaded % 25 === 0) {
                    console.log(`   ⬇️  ${downloaded}/${imageFiles.length} téléchargées...`);
                }
            } catch (err) {
                console.error(`❌ Erreur téléchargement ${file.name}`);
            }
        }
        
        return downloaded;
        
    } catch (err) {
        console.error(`Erreur téléchargement dossier ${folderName}:`, err.message);
        return 0;
    }
}

async function uploadToSupabase(folderName) {
    const localFolderPath = path.join(TEMP_DIR, folderName);
    
    try {
        const files = await fs.readdir(localFolderPath);
        const imageFiles = files.filter(file => 
            /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file)
        );

        console.log(`📤 Upload de ${imageFiles.length} images vers Supabase...`);
        
        let uploaded = 0;
        let failed = 0;
        
        for (const fileName of imageFiles) {
            const filePath = path.join(localFolderPath, fileName);
            const supabasePath = `${folderName}/${fileName}`;
            
            try {
                const fileBuffer = await fs.readFile(filePath);
                const ext = path.extname(fileName).toLowerCase();
                const contentType = {
                    '.jpg': 'image/jpeg',
                    '.jpeg': 'image/jpeg',
                    '.png': 'image/png',
                    '.gif': 'image/gif',
                    '.webp': 'image/webp',
                    '.bmp': 'image/bmp'
                }[ext] || 'application/octet-stream';

                const { data, error } = await supabase.storage
                    .from(BUCKET_NAME)
                    .upload(supabasePath, fileBuffer, {
                        contentType,
                        upsert: true
                    });

                if (error) {
                    failed++;
                } else {
                    uploaded++;
                    if (uploaded % 25 === 0) {
                        console.log(`   ⬆️  ${uploaded}/${imageFiles.length} uploadées...`);
                    }
                    // Supprimer le fichier local après upload réussi
                    await fs.unlink(filePath);
                }

            } catch (err) {
                failed++;
            }
        }
        
        return { uploaded, failed };
        
    } catch (err) {
        console.error(`Erreur upload dossier ${folderName}:`, err.message);
        return { uploaded: 0, failed: 0 };
    }
}

async function cleanupFolder(folderName) {
    try {
        const localFolderPath = path.join(TEMP_DIR, folderName);
        await fs.rmdir(localFolderPath, { recursive: true });
    } catch (err) {
        // Ignore cleanup errors
    }
}

async function showProgressiveOptions() {
    console.log('🚀 Migration Progressive des Images VPS → Supabase');
    console.log('=' .repeat(60));
    console.log('');
    
    if (!await connectToVPS()) {
        return;
    }
    
    // Charger la progression
    const progress = await loadProgress();
    
    console.log('📊 État actuel de la migration:');
    console.log(`   ✅ ${progress.completed.length} dossiers terminés`);
    console.log(`   ❌ ${progress.failed.length} dossiers échoués`);
    console.log(`   📈 ${progress.totalMigrated} images migrées au total`);
    console.log(`   💾 ${(progress.totalSize / 1024 / 1024).toFixed(2)} MB transférés`);
    console.log('');
    
    // Analyser les dossiers disponibles
    console.log('🔍 Analyse des dossiers disponibles...');
    const allFolders = await listAllFolders();
    const remainingFolders = allFolders.filter(folder => 
        !progress.completed.includes(folder) && 
        !progress.failed.includes(folder)
    );
    
    console.log(`📂 ${remainingFolders.length} dossiers restants à migrer`);
    console.log('');
    
    // Analyser quelques dossiers pour estimation
    console.log('📋 Analyse des premiers dossiers:');
    const foldersToAnalyze = remainingFolders.slice(0, 10);
    const folderInfos = [];
    
    for (const folder of foldersToAnalyze) {
        const info = await getFolderInfo(folder);
        folderInfos.push(info);
        console.log(`   📁 ${info.name}: ${info.fileCount} images (${info.sizeMB} MB)`);
    }
    
    // Trier par taille (plus petits d'abord)
    folderInfos.sort((a, b) => a.totalSize - b.totalSize);
    
    console.log('');
    console.log('💡 RECOMMANDATIONS pour la migration progressive:');
    console.log('');
    console.log('1️⃣  PETITS DOSSIERS (recommandé pour commencer):');
    const smallFolders = folderInfos.filter(f => f.fileCount < 1000);
    smallFolders.slice(0, 5).forEach(folder => {
        console.log(`   • ${folder.name} (${folder.fileCount} images, ${folder.sizeMB} MB)`);
    });
    
    console.log('');
    console.log('2️⃣  DOSSIERS MOYENS:');
    const mediumFolders = folderInfos.filter(f => f.fileCount >= 1000 && f.fileCount < 5000);
    mediumFolders.slice(0, 3).forEach(folder => {
        console.log(`   • ${folder.name} (${folder.fileCount} images, ${folder.sizeMB} MB)`);
    });
    
    console.log('');
    console.log('3️⃣  GROS DOSSIERS (pour plus tard):');
    const largeFolders = folderInfos.filter(f => f.fileCount >= 5000);
    largeFolders.slice(0, 3).forEach(folder => {
        console.log(`   • ${folder.name} (${folder.fileCount} images, ${folder.sizeMB} MB)`);
    });
    
    await sftp.end();
    
    console.log('');
    console.log('🎯 COMMANDES POUR MIGRATION PROGRESSIVE:');
    console.log('');
    console.log('# Commencer par un petit dossier:');
    if (smallFolders.length > 0) {
        console.log(`node progressive_migration.js migrate ${smallFolders[0].name}`);
    }
    console.log('');
    console.log('# Migrer plusieurs petits dossiers:');
    console.log('node progressive_migration.js batch small 5');
    console.log('');
    console.log('# Migrer un dossier spécifique:');
    console.log('node progressive_migration.js migrate [dossier] [max_images]');
    console.log('');
    console.log('# Voir le statut détaillé:');
    console.log('node progressive_migration.js status');
}

async function main() {
    const args = process.argv.slice(2);
    const command = args[0] || 'help';
    
    try {
        await fs.mkdir(TEMP_DIR, { recursive: true });
        
        switch (command) {
            case 'analyze':
            case 'plan':
                await showProgressiveOptions();
                break;
                
            case 'migrate':
                const folderName = args[1];
                const maxFiles = parseInt(args[2]) || 10000;
                
                if (!folderName) {
                    console.error('❌ Usage: node progressive_migration.js migrate [dossier] [max_images]');
                    break;
                }
                
                if (!await connectToVPS()) {
                    break;
                }
                
                const progress = await loadProgress();
                
                if (progress.completed.includes(folderName)) {
                    console.log(`⚠️  Le dossier ${folderName} a déjà été migré`);
                    break;
                }
                
                console.log(`🚀 Migration progressive - Dossier: ${folderName}`);
                const result = await migrateSingleFolder(folderName, maxFiles);
                
                if (result.success) {
                    progress.completed.push(folderName);
                    progress.totalMigrated += result.uploaded;
                } else {
                    progress.failed.push({ folder: folderName, error: result.error });
                }
                
                await saveProgress(progress);
                await cleanupFolder(folderName);
                await sftp.end();
                break;
                
            case 'status':
                const currentProgress = await loadProgress();
                
                console.log('📊 État de la migration progressive:');
                console.log('=' .repeat(40));
                console.log(`🕐 Début: ${new Date(currentProgress.startTime).toLocaleString()}`);
                console.log(`🕐 Dernière MAJ: ${currentProgress.lastUpdate ? new Date(currentProgress.lastUpdate).toLocaleString() : 'Jamais'}`);
                console.log(`✅ Terminés: ${currentProgress.completed.length} dossiers`);
                console.log(`❌ Échoués: ${currentProgress.failed.length} dossiers`);
                console.log(`📈 Total migré: ${currentProgress.totalMigrated} images`);
                console.log(`💾 Taille totale: ${(currentProgress.totalSize / 1024 / 1024).toFixed(2)} MB`);
                
                if (currentProgress.completed.length > 0) {
                    console.log('\n✅ Dossiers terminés:');
                    currentProgress.completed.forEach((folder, i) => {
                        console.log(`   ${i + 1}. ${folder}`);
                    });
                }
                
                if (currentProgress.failed.length > 0) {
                    console.log('\n❌ Dossiers échoués:');
                    currentProgress.failed.forEach((item, i) => {
                        console.log(`   ${i + 1}. ${item.folder}: ${item.error}`);
                    });
                }
                break;
                
            default:
                console.log('📚 Migration Progressive - Guide d\'utilisation');
                console.log('=' .repeat(50));
                console.log('');
                console.log('🎯 COMMANDES DISPONIBLES:');
                console.log('');
                console.log('  analyze              - Analyser et planifier la migration');
                console.log('  migrate [dossier]    - Migrer un dossier spécifique');
                console.log('  migrate [dossier] [max] - Migrer avec limite d\'images');
                console.log('  status               - Voir l\'état de la migration');
                console.log('');
                console.log('💡 RECOMMANDATION:');
                console.log('  Commencez par: node progressive_migration.js analyze');
        }
        
    } catch (err) {
        console.error('❌ Erreur:', err.message);
    }
}

main().catch(console.error);