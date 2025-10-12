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

async function deepAudit() {
    console.log('🔬 AUDIT APPROFONDI - ANALYSE DÉTAILLÉE');
    console.log('=' .repeat(70));
    console.log('');

    if (!await connectToVPS()) {
        return;
    }

    // Récupérer tous les dossiers
    const vpsFolders = await sftp.list(VPS_IMAGES_PATH);
    const imageFolders = vpsFolders
        .filter(item => item.type === 'd' && /^\d+$/.test(item.name))
        .map(item => item.name)
        .sort((a, b) => parseInt(a) - parseInt(b));

    console.log(`📊 Analyse détaillée de ${imageFolders.length} dossiers...`);
    console.log('');

    let totalVPS = 0;
    let totalSupabase = 0;
    let totalMissing = 0;
    const topMissing = [];

    for (const folder of imageFolders) {
        try {
            // Compter VPS avec timeout
            const vpsPath = `${VPS_IMAGES_PATH}/${folder}`;
            const vpsFiles = await Promise.race([
                sftp.list(vpsPath),
                new Promise((_, reject) => setTimeout(() => reject(new Error('Timeout')), 15000))
            ]);
            const vpsCount = vpsFiles.filter(f => 
                f.type === '-' && /\.(jpg|jpeg|png|gif|webp|bmp)$/i.test(f.name)
            ).length;

            // Compter Supabase avec pagination complète
            let supabaseCount = 0;
            let offset = 0;
            while (true) {
                const { data } = await supabase.storage
                    .from('rack-images')
                    .list(folder, { limit: 1000, offset });
                
                if (!data || data.length === 0) break;
                supabaseCount += data.length;
                if (data.length < 1000) break;
                offset += 1000;
            }

            totalVPS += vpsCount;
            totalSupabase += supabaseCount;
            const missing = vpsCount - supabaseCount;
            totalMissing += missing;

            if (missing > 0) {
                topMissing.push({ folder, vpsCount, supabaseCount, missing });
            }

        } catch (err) {
            console.error(`⚠️  Dossier ${folder}: ${err.message}`);
        }
    }

    await sftp.end();

    // Trier par nombre manquant décroissant
    topMissing.sort((a, b) => b.missing - a.missing);

    console.log('');
    console.log('📊 RÉSULTATS DÉTAILLÉS');
    console.log('=' .repeat(70));
    console.log('');
    console.log(`VPS Total      : ${totalVPS.toLocaleString()} images`);
    console.log(`Supabase Total : ${totalSupabase.toLocaleString()} images`);
    console.log(`Manquant       : ${totalMissing.toLocaleString()} images`);
    console.log(`Taux migration : ${((totalSupabase / totalVPS) * 100).toFixed(2)}%`);
    console.log('');

    if (topMissing.length > 0) {
        console.log(`🎯 TOP ${Math.min(20, topMissing.length)} DOSSIERS INCOMPLETS`);
        console.log('=' .repeat(70));
        console.log('Dossier  | VPS        | Supabase   | Manquant   | %');
        console.log('-' .repeat(70));
        
        topMissing.slice(0, 20).forEach(item => {
            const pct = ((item.supabaseCount / item.vpsCount) * 100).toFixed(1);
            console.log(
                `${item.folder.padEnd(8)} | ` +
                `${item.vpsCount.toLocaleString().padStart(10)} | ` +
                `${item.supabaseCount.toLocaleString().padStart(10)} | ` +
                `${item.missing.toLocaleString().padStart(10)} | ` +
                `${pct}%`
            );
        });
    }

    console.log('');
    console.log('💡 NOTE: La différence peut être due à:');
    console.log('   - Fichiers > 10MB exclus');
    console.log('   - Fichiers avec permissions spéciales');
    console.log('   - Limites configurées dans les migrations précédentes');
}

deepAudit().catch(console.error);
