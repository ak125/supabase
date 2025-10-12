#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY);

async function countFolder(folderName) {
    let total = 0;
    let offset = 0;
    
    while (true) {
        const { data } = await supabase.storage.from('rack-images').list(folderName, { limit: 1000, offset });
        if (!data || data.length === 0) break;
        total += data.length;
        if (data.length < 1000) break;
        offset += 1000;
    }
    
    return total;
}

async function fastCount() {
    console.log('⚡ COMPTAGE RAPIDE (20 dossiers en parallèle)...\n');
    
    const { data: folders } = await supabase.storage.from('rack-images').list('', { limit: 1000 });
    console.log(`📂 ${folders.length} dossiers\n`);
    
    let totalImages = 0;
    const batchSize = 20;
    
    for (let i = 0; i < folders.length; i += batchSize) {
        const batch = folders.slice(i, i + batchSize);
        const counts = await Promise.all(batch.map(f => countFolder(f.name)));
        totalImages += counts.reduce((sum, c) => sum + c, 0);
        console.log(`   ✓ ${Math.min(i + batchSize, folders.length)}/${folders.length}: ${totalImages.toLocaleString()} images`);
    }
    
    console.log(`\n🎯 Supabase: ${totalImages.toLocaleString()} images`);
    console.log(`📊 VPS: 2,781,188 images`);
    console.log(`📉 Manquant: ${(2781188 - totalImages).toLocaleString()} images`);
    console.log(`📈 Taux: ${((totalImages / 2781188) * 100).toFixed(2)}%`);
}

fastCount();
