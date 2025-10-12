#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;
const path = require('path');

// Configuration depuis .env
const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const BUCKET_NAME = process.env.BUCKET_NAME;
const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;
const TEMP_DIR = process.env.TEMP_DIR || './temp_images';
const BATCH_SIZE = parseInt(process.env.BATCH_SIZE) || 50;

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();

// Arguments de ligne de commande
const args = process.argv.slice(2);
const migrationMode = args[0] || 'help';
const targetFolder = args[1] || '';
const maxFiles = parseInt(args[2]) || 100;

async function ensureTempDir() {
    try {
        await fs.mkdir(TEMP_DIR, { recursive: true });
        console.log(`✅ Dossier temporaire créé: ${TEMP_DIR}`);
    } catch (err) {
        console.error('Erreur création dossier temp:', err.message);
    }
}

async function connectToVPS() {
    try {
        const privateKey = await fs.readFile(SSH_KEY_PATH);
        await sftp.connect({
            host: VPS_HOST,
            port: 22,
            username: VPS_USER,
            privateKey: privateKey,
            passphrase: '07910554' // Mot de passe de la clé SSH
        });
        console.log(`✅ Connecté au VPS: ${VPS_HOST}`);
        return true;
    } catch (err) {
        console.error('❌ Erreur connexion VPS:', err.message);
        return false;
    }
}

async function listVPSFolders() {
    try {
        const folders = await sftp.list(VPS_IMAGES_PATH);
        return folders.filter(item => item.type === 'd' && item.name !== '.' && item.name !== '..');
    } catch (err) {
        console.error('Erreur listage dossiers VPS:', err.message);
        return [];
    }
}

async function downloadImages(folderName, maxFiles = 100) {
    const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName);
    const localFolderPath = path.join(TEMP_DIR, folderName);
    
    try {
        await fs.mkdir(localFolderPath, { recursive: true });
        
        const files = await sftp.list(remotePath);
        const imageFiles = files.filter(file => 
            file.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file.name)
        ).slice(0, maxFiles);

        console.log(`📥 Téléchargement de ${imageFiles.length} images depuis ${folderName}...`);
        
        let downloaded = 0;
        for (const file of imageFiles) {
            const remoteFile = path.posix.join(remotePath, file.name);
            const localFile = path.join(localFolderPath, file.name);
            
            try {
                await sftp.get(remoteFile, localFile);
                downloaded++;
                if (downloaded % 10 === 0) {
                    console.log(`   ⬇️  ${downloaded}/${imageFiles.length} téléchargées...`);
                }
            } catch (err) {
                console.error(`❌ Erreur téléchargement ${file.name}:`, err.message);
            }
        }
        
        console.log(`✅ ${downloaded} images téléchargées dans ${localFolderPath}`);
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
                    console.error(`❌ ${fileName}: ${error.message}`);
                    failed++;
                } else {
                    uploaded++;
                    if (uploaded % 10 === 0) {
                        console.log(`   ⬆️  ${uploaded}/${imageFiles.length} uploadées...`);
                    }
                    // Supprimer le fichier local après upload réussi
                    await fs.unlink(filePath);
                }

            } catch (err) {
                console.error(`❌ Erreur traitement ${fileName}:`, err.message);
                failed++;
            }
        }
        
        console.log(`✅ Upload terminé: ${uploaded} succès, ${failed} échecs`);
        return { uploaded, failed };
        
    } catch (err) {
        console.error(`Erreur upload dossier ${folderName}:`, err.message);
        return { uploaded: 0, failed: 0 };
    }
}

async function cleanupTempDir() {
    try {
        const files = await fs.readdir(TEMP_DIR);
        if (files.length === 0) {
            await fs.rmdir(TEMP_DIR);
            console.log('🧹 Dossier temporaire nettoyé');
        }
    } catch (err) {
        // Ignore cleanup errors
    }
}

async function showHelp() {
    console.log('🚀 Script de migration d\'images VPS → Supabase Storage');
    console.log('=' .repeat(60));
    console.log('');
    console.log('📋 UTILISATION:');
    console.log('  node migrate_images.js <mode> [dossier] [max_files]');
    console.log('');
    console.log('🎯 MODES DISPONIBLES:');
    console.log('  list                    - Lister les dossiers sur le VPS');
    console.log('  test [dossier] [nb]     - Test avec quelques images');
    console.log('  folder [dossier] [nb]   - Migrer un dossier complet');
    console.log('  sample [nb]             - Migrer un échantillon aléatoire');
    console.log('');
    console.log('💡 EXEMPLES:');
    console.log('  node migrate_images.js list');
    console.log('  node migrate_images.js test 109 50');
    console.log('  node migrate_images.js folder 10 1000');
    console.log('  node migrate_images.js sample 200');
    console.log('');
}

async function main() {
    console.log('🔄 Migration d\'images VPS → Supabase Storage');
    console.log('=' .repeat(50));
    console.log('');

    if (migrationMode === 'help' || migrationMode === '--help' || migrationMode === '-h') {
        await showHelp();
        return;
    }

    // Vérifier la configuration
    if (!SUPABASE_URL || !SUPABASE_SERVICE_ROLE_KEY || !BUCKET_NAME) {
        console.error('❌ Configuration manquante dans .env');
        return;
    }

    await ensureTempDir();

    if (!await connectToVPS()) {
        console.error('❌ Impossible de se connecter au VPS');
        return;
    }

    try {
        switch (migrationMode) {
            case 'list':
                console.log('📂 Dossiers disponibles sur le VPS:');
                const folders = await listVPSFolders();
                folders.slice(0, 20).forEach((folder, i) => {
                    console.log(`   ${i + 1}. ${folder.name}`);
                });
                if (folders.length > 20) {
                    console.log(`   ... et ${folders.length - 20} autres dossiers`);
                }
                break;

            case 'test':
                if (!targetFolder) {
                    console.error('❌ Spécifiez un dossier: node migrate_images.js test [dossier]');
                    break;
                }
                console.log(`🧪 Test de migration: dossier "${targetFolder}" (max ${maxFiles} images)`);
                const testDownloaded = await downloadImages(targetFolder, maxFiles);
                if (testDownloaded > 0) {
                    const { uploaded, failed } = await uploadToSupabase(targetFolder);
                    console.log(`📊 Résultat test: ${uploaded} succès, ${failed} échecs`);
                }
                break;

            case 'folder':
                if (!targetFolder) {
                    console.error('❌ Spécifiez un dossier: node migrate_images.js folder [dossier]');
                    break;
                }
                console.log(`📁 Migration complète du dossier "${targetFolder}"`);
                const folderDownloaded = await downloadImages(targetFolder, maxFiles || 10000);
                if (folderDownloaded > 0) {
                    const { uploaded, failed } = await uploadToSupabase(targetFolder);
                    console.log(`📊 Migration terminée: ${uploaded} succès, ${failed} échecs`);
                }
                break;

            case 'sample':
                console.log(`🎲 Migration d'un échantillon aléatoire (${maxFiles} images)`);
                const sampleFolders = await listVPSFolders();
                const randomFolder = sampleFolders[Math.floor(Math.random() * sampleFolders.length)];
                console.log(`📂 Dossier sélectionné: ${randomFolder.name}`);
                const sampleDownloaded = await downloadImages(randomFolder.name, maxFiles);
                if (sampleDownloaded > 0) {
                    const { uploaded, failed } = await uploadToSupabase(randomFolder.name);
                    console.log(`📊 Échantillon migré: ${uploaded} succès, ${failed} échecs`);
                }
                break;

            default:
                console.error(`❌ Mode inconnu: ${migrationMode}`);
                await showHelp();
        }

    } catch (err) {
        console.error('❌ Erreur durant la migration:', err.message);
    } finally {
        await sftp.end();
        await cleanupTempDir();
        console.log('\n✨ Migration terminée');
    }
}

main().catch(console.error);