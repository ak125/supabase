#!/usr/bin/env node

require('dotenv').config();
const Client = require('ssh2-sftp-client');
const fs = require('fs').promises;

const VPS_HOST = process.env.VPS_HOST;
const VPS_USER = process.env.VPS_USER;
const VPS_IMAGES_PATH = process.env.VPS_IMAGES_PATH;
const SSH_KEY_PATH = process.env.SSH_KEY_PATH;

const sftp = new Client();

async function analyzeWhyMissing() {
    console.log('🔬 DIAGNOSTIC: POURQUOI LES IMAGES SONT MANQUANTES ?');
    console.log('=' .repeat(70));
    console.log('');
    
    try {
        const privateKey = await fs.readFile(SSH_KEY_PATH);
        await sftp.connect({
            host: VPS_HOST,
            port: 22,
            username: VPS_USER,
            privateKey: privateKey,
            passphrase: '07910554',
            keepaliveInterval: 30000
        });
        
        console.log('✅ Connexion VPS établie\n');
        
        // 1. Analyser les tailles de fichiers
        console.log('📊 ANALYSE 1: TAILLE DES FICHIERS');
        console.log('-' .repeat(70));
        
        const sizeAnalysis = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH} -type f \\( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.gif' -o -iname '*.bmp' -o -iname '*.webp' \\) -exec ls -lh {} \\; | awk '{print $5}' | sort | uniq -c | sort -rn | head -20`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(output); });
            });
        });
        
        console.log('Distribution des tailles (top 20):');
        console.log(sizeAnalysis);
        console.log('');
        
        // 2. Compter fichiers > 10MB
        console.log('📊 ANALYSE 2: FICHIERS > 10MB (exclus par limite)');
        console.log('-' .repeat(70));
        
        const largeFiles = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH} -type f \\( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.gif' -o -iname '*.bmp' -o -iname '*.webp' \\) -size +10M | wc -l`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(output.trim()); });
            });
        });
        
        console.log(`Fichiers > 10MB: ${parseInt(largeFiles).toLocaleString()}`);
        console.log('');
        
        // 3. Compter fichiers > 50MB
        const veryLargeFiles = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH} -type f \\( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.gif' -o -iname '*.bmp' -o -iname '*.webp' \\) -size +50M | wc -l`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(output.trim()); });
            });
        });
        
        console.log(`Fichiers > 50MB: ${parseInt(veryLargeFiles).toLocaleString()}`);
        console.log('');
        
        // 4. Analyser par type de fichier
        console.log('📊 ANALYSE 3: RÉPARTITION PAR TYPE');
        console.log('-' .repeat(70));
        
        const fileTypes = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH} -type f | sed 's/.*\\.//' | tr '[:upper:]' '[:lower:]' | sort | uniq -c | sort -rn`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(output); });
            });
        });
        
        console.log('Répartition par extension:');
        console.log(fileTypes);
        console.log('');
        
        // 5. Compter spécifiquement les BMP
        const bmpCount = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH} -type f -iname '*.bmp' | wc -l`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(output.trim()); });
            });
        });
        
        console.log('📊 ANALYSE 4: FICHIERS BMP (souvent volumineux)');
        console.log('-' .repeat(70));
        console.log(`Fichiers BMP: ${parseInt(bmpCount).toLocaleString()}`);
        console.log('');
        
        // 6. Taille moyenne des BMP
        const bmpAvgSize = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH} -type f -iname '*.bmp' -exec ls -l {} \\; | awk '{sum+=$5; count++} END {if(count>0) print sum/count/1024/1024}'`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(output.trim()); });
            });
        });
        
        console.log(`Taille moyenne BMP: ${parseFloat(bmpAvgSize).toFixed(2)} MB`);
        console.log('');
        
        // 7. Compter BMP > 10MB
        const largeBmp = await new Promise((resolve, reject) => {
            const cmd = `find ${VPS_IMAGES_PATH} -type f -iname '*.bmp' -size +10M | wc -l`;
            sftp.client.exec(cmd, (err, stream) => {
                if (err) return reject(err);
                let output = '';
                stream.on('data', (data) => { output += data.toString(); });
                stream.on('close', () => { resolve(output.trim()); });
            });
        });
        
        console.log(`BMP > 10MB (exclus): ${parseInt(largeBmp).toLocaleString()}`);
        console.log('');
        
        await sftp.end();
        
        // RÉSUMÉ
        console.log('');
        console.log('🎯 DIAGNOSTIC RÉSUMÉ');
        console.log('=' .repeat(70));
        console.log('');
        console.log('📊 CAUSES PROBABLES DES IMAGES MANQUANTES:');
        console.log('');
        
        const largeFilesCount = parseInt(largeFiles);
        const bmpCountNum = parseInt(bmpCount);
        const largeBmpCount = parseInt(largeBmp);
        
        console.log(`1. Fichiers > 10MB exclus: ~${largeFilesCount.toLocaleString()} fichiers`);
        console.log(`   └─ Dont BMP > 10MB: ${largeBmpCount.toLocaleString()}`);
        console.log('');
        console.log(`2. Total BMP (souvent gros): ${bmpCountNum.toLocaleString()} fichiers`);
        console.log(`   └─ Taille moyenne: ${parseFloat(bmpAvgSize).toFixed(2)} MB`);
        console.log('');
        console.log('3. Autres causes possibles:');
        console.log('   - Erreurs de permissions');
        console.log('   - Timeouts de connexion');
        console.log('   - Erreurs d\'upload Supabase');
        console.log('');
        console.log('💡 RECOMMANDATIONS:');
        console.log('');
        
        if (largeFilesCount > 100000) {
            console.log('❌ PROBLÈME MAJEUR: Beaucoup de fichiers > 10MB exclus');
            console.log('   Solution: Augmenter MAX_FILE_SIZE à 50MB ou 100MB');
        } else {
            console.log('✅ Limite 10MB semble OK');
        }
        console.log('');
        
        if (largeBmpCount > 50000) {
            console.log('⚠️  Beaucoup de BMP volumineux');
            console.log('   Solution: Convertir BMP en JPG ou augmenter limite');
        }
        
    } catch (err) {
        console.error('❌ Erreur:', err.message);
    }
}

analyzeWhyMissing().catch(console.error);
