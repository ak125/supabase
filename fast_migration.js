#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;
const path = require('path');

// Configuration optimisée
const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const BUCKET_NAME = process.env.BUCKET_NAME;
const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;
const TEMP_DIR = process.env.TEMP_DIR || './temp_images';

// OPTIMISATIONS POUR VITESSE
const CONCURRENT_DOWNLOADS = 8;  // Téléchargements parallèles
const CONCURRENT_UPLOADS = 12;   // Uploads parallèles
const BATCH_SIZE = 50;           // Taille des lots
const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB max par fichier

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const sftp = new Client();

// Augmenter la limite des listeners pour éviter les warnings
sftp.client.setMaxListeners(20);

class FastMigrator {
    constructor() {
        this.stats = {
            downloaded: 0,
            uploaded: 0,
            failed: 0,
            totalSize: 0,
            startTime: Date.now()
        };
    }

    async connectToVPS() {
        try {
            const privateKey = await fs.readFile(SSH_KEY_PATH);
            await sftp.connect({
                host: VPS_HOST,
                port: 22,
                username: VPS_USER,
                privateKey: privateKey,
                passphrase: '07910554',
                // Optimisations SSH
                keepaliveInterval: 30000,
                readyTimeout: 10000,
                algorithms: {
                    kex: ['ecdh-sha2-nistp256', 'ecdh-sha2-nistp384', 'diffie-hellman-group14-sha256'],
                    cipher: ['aes128-ctr', 'aes128-gcm', 'aes256-ctr'],
                    hmac: ['hmac-sha2-256', 'hmac-sha2-512'],
                    compress: ['none']
                }
            });
            console.log(`✅ Connexion VPS optimisée établie`);
            return true;
        } catch (err) {
            console.error('❌ Erreur connexion VPS:', err.message);
            return false;
        }
    }

    async downloadBatch(folderName, files, batchIndex) {
        const localFolderPath = path.join(TEMP_DIR, folderName);
        const promises = [];
        
        for (const file of files) {
            const promise = this.downloadSingleFile(folderName, file, localFolderPath);
            promises.push(promise);
        }
        
        const results = await Promise.allSettled(promises);
        const successful = results.filter(r => r.status === 'fulfilled').length;
        
        console.log(`   📥 Lot ${batchIndex}: ${successful}/${files.length} téléchargés`);
        return successful;
    }

    async downloadSingleFile(folderName, file, localFolderPath) {
        const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName, file.name);
        const localPath = path.join(localFolderPath, file.name);
        
        try {
            // Vérifier la taille du fichier
            if (file.size > MAX_FILE_SIZE) {
                console.log(`   ⚠️  Fichier trop volumineux ignoré: ${file.name} (${(file.size/1024/1024).toFixed(1)}MB)`);
                return false;
            }
            
            await sftp.get(remotePath, localPath);
            this.stats.downloaded++;
            this.stats.totalSize += file.size;
            return true;
        } catch (err) {
            console.error(`❌ Téléchargement échoué: ${file.name}`);
            this.stats.failed++;
            return false;
        }
    }

    async uploadBatch(folderName, files, batchIndex) {
        const localFolderPath = path.join(TEMP_DIR, folderName);
        const promises = [];
        
        for (const fileName of files) {
            const promise = this.uploadSingleFile(folderName, fileName, localFolderPath);
            promises.push(promise);
        }
        
        const results = await Promise.allSettled(promises);
        const successful = results.filter(r => r.status === 'fulfilled' && r.value).length;
        
        console.log(`   📤 Lot ${batchIndex}: ${successful}/${files.length} uploadés`);
        return successful;
    }

    async uploadSingleFile(folderName, fileName, localFolderPath) {
        const filePath = path.join(localFolderPath, fileName);
        const supabasePath = `${folderName}/${fileName}`;
        
        try {
            // Vérifier que le fichier existe
            const stats = await fs.stat(filePath);
            if (stats.size === 0) {
                await fs.unlink(filePath);
                return false;
            }

            const fileBuffer = await fs.readFile(filePath);
            const ext = path.extname(fileName).toLowerCase();
            const contentType = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp',
                '.bmp': 'image/bmp'
            }[ext] || 'image/jpeg';

            const { data, error } = await supabase.storage
                .from(BUCKET_NAME)
                .upload(supabasePath, fileBuffer, {
                    contentType,
                    upsert: true,
                    // Optimisations Supabase
                    cacheControl: '3600',
                    duplex: 'half'
                });

            if (error) {
                console.error(`❌ Upload échoué: ${fileName} - ${error.message}`);
                this.stats.failed++;
                return false;
            } else {
                this.stats.uploaded++;
                // Supprimer immédiatement après upload réussi
                await fs.unlink(filePath);
                return true;
            }

        } catch (err) {
            console.error(`❌ Erreur upload: ${fileName} - ${err.message}`);
            this.stats.failed++;
            return false;
        }
    }

    async fastMigrateSingleFolder(folderName, maxFiles = 5000) {
        console.log(`\n🚀 Migration RAPIDE du dossier: ${folderName}`);
        console.log('=' .repeat(50));
        
        const startTime = Date.now();
        
        try {
            await fs.mkdir(path.join(TEMP_DIR, folderName), { recursive: true });
            
            // Lister les fichiers
            const remotePath = path.posix.join(VPS_IMAGES_PATH, folderName);
            const allFiles = await sftp.list(remotePath);
            const imageFiles = allFiles.filter(file => 
                file.type === '-' && 
                /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file.name) &&
                file.size > 0 && 
                file.size <= MAX_FILE_SIZE
            ).slice(0, maxFiles);

            console.log(`📊 ${imageFiles.length} images à migrer (taille max: ${MAX_FILE_SIZE/1024/1024}MB)`);
            
            if (imageFiles.length === 0) {
                return { success: false, error: 'Aucune image valide trouvée' };
            }

            // PHASE 1: Téléchargement parallèle par lots
            console.log('\n📥 PHASE 1: Téléchargement parallèle...');
            const downloadBatches = [];
            for (let i = 0; i < imageFiles.length; i += BATCH_SIZE) {
                downloadBatches.push(imageFiles.slice(i, i + BATCH_SIZE));
            }

            for (let i = 0; i < downloadBatches.length; i += CONCURRENT_DOWNLOADS) {
                const currentBatches = downloadBatches.slice(i, i + CONCURRENT_DOWNLOADS);
                const batchPromises = currentBatches.map((batch, idx) => 
                    this.downloadBatch(folderName, batch, i + idx + 1)
                );
                
                await Promise.all(batchPromises);
                console.log(`   🔄 ${Math.min(i + CONCURRENT_DOWNLOADS, downloadBatches.length)}/${downloadBatches.length} lots téléchargés`);
            }

            // PHASE 2: Upload parallèle par lots
            console.log('\n📤 PHASE 2: Upload parallèle vers Supabase...');
            const localFiles = await fs.readdir(path.join(TEMP_DIR, folderName));
            const validFiles = localFiles.filter(file => 
                /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(file)
            );

            const uploadBatches = [];
            for (let i = 0; i < validFiles.length; i += BATCH_SIZE) {
                uploadBatches.push(validFiles.slice(i, i + BATCH_SIZE));
            }

            for (let i = 0; i < uploadBatches.length; i += CONCURRENT_UPLOADS) {
                const currentBatches = uploadBatches.slice(i, i + CONCURRENT_UPLOADS);
                const batchPromises = currentBatches.map((batch, idx) => 
                    this.uploadBatch(folderName, batch, i + idx + 1)
                );
                
                await Promise.all(batchPromises);
                console.log(`   🔄 ${Math.min(i + CONCURRENT_UPLOADS, uploadBatches.length)}/${uploadBatches.length} lots uploadés`);
            }

            const duration = ((Date.now() - startTime) / 1000).toFixed(1);
            const speed = (this.stats.uploaded / (duration / 60)).toFixed(0);
            
            console.log(`\n✅ Migration RAPIDE terminée en ${duration}s`);
            console.log(`📊 ${this.stats.uploaded} succès, ${this.stats.failed} échecs`);
            console.log(`⚡ Vitesse: ${speed} images/minute`);
            console.log(`💾 Transféré: ${(this.stats.totalSize / 1024 / 1024).toFixed(2)} MB`);
            
            return {
                success: true,
                folderName,
                uploaded: this.stats.uploaded,
                failed: this.stats.failed,
                duration: parseFloat(duration),
                speed: parseInt(speed)
            };
            
        } catch (err) {
            console.error(`❌ Erreur migration rapide ${folderName}:`, err.message);
            return { success: false, error: err.message, folderName };
        } finally {
            // Nettoyer le dossier temporaire
            try {
                await fs.rmdir(path.join(TEMP_DIR, folderName), { recursive: true });
            } catch (err) {
                // Ignore cleanup errors
            }
        }
    }
}

async function main() {
    const args = process.argv.slice(2);
    const command = args[0] || 'help';
    const folderName = args[1];
    const maxFiles = parseInt(args[2]) || 5000;
    
    if (command === 'help' || !folderName) {
        console.log('🚀 Migration RAPIDE optimisée');
        console.log('=' .repeat(40));
        console.log('');
        console.log('Usage: node fast_migration.js migrate [dossier] [max_images]');
        console.log('');
        console.log('Optimisations:');
        console.log('• Téléchargements parallèles (8 simultanés)');
        console.log('• Uploads parallèles (12 simultanés)');
        console.log('• Traitement par lots de 50');
        console.log('• Limite de taille: 10MB par fichier');
        console.log('• Nettoyage automatique');
        console.log('');
        console.log('Exemple:');
        console.log('  node fast_migration.js migrate 4 2000');
        return;
    }

    try {
        await fs.mkdir(TEMP_DIR, { recursive: true });
        
        const migrator = new FastMigrator();
        
        if (!await migrator.connectToVPS()) {
            console.error('❌ Impossible de se connecter au VPS');
            return;
        }

        const result = await migrator.fastMigrateSingleFolder(folderName, maxFiles);
        
        if (result.success) {
            console.log(`\n🎉 Succès! Vitesse: ${result.speed} images/minute`);
        } else {
            console.log(`\n❌ Échec: ${result.error}`);
        }
        
        await sftp.end();
        
    } catch (err) {
        console.error('❌ Erreur:', err.message);
    }
}

main().catch(console.error);