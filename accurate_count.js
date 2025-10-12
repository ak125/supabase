#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY);

async function accurateSupabaseCount() {
    console.log('📊 COMPTAGE PRÉCIS SUPABASE (SANS LIMITE)...');
    console.log('');
    
    const { data: folders } = await supabase.storage.from('rack-images').list('', { limit: 1000 });
    
    let grandTotal = 0;
    const bigFolders = [];
    
    for (let i = 0; i < folders.length; i++) {
        const folderName = folders[i].name;
        let folderTotal = 0;
        let offset = 0;
        
        // Compter avec pagination complète
        while (true) {
            const { data: files } = await supabase.storage
                .from('rack-images')
                .list(folderName, { limit: 1000, offset });
            
            if (!files || files.length === 0) break;
            
            folderTotal += files.length;
            offset += 1000;
            
            if (files.length < 1000) break;
        }
        
        grandTotal += folderTotal;
        
        // Afficher les gros dossiers
        if (folderTotal > 50000) {
            bigFolders.push({ name: folderName, count: folderTotal });
        }
        
        if ((i + 1) % 20 === 0) {
            console.log(`   ✓ ${i + 1}/${folders.length} dossiers: ${grandTotal.toLocaleString()} images`);
        }
    }
    
    console.log('');
    console.log('🎯 TOTAL PRÉCIS SUPABASE: ' + grandTotal.toLocaleString() + ' images');
    console.log('');
    
    if (bigFolders.length > 0) {
        console.log('📊 GROS DOSSIERS (>50k images):');
        bigFolders.sort((a, b) => b.count - a.count);
        bigFolders.forEach(f => {
            console.log(`   📁 ${f.name}: ${f.count.toLocaleString()} images`);
        });
        console.log('');
    }
    
    console.log('📊 COMPARAISON:');
    console.log(`   VPS Total: 2,781,188 images`);
    console.log(`   Supabase: ${grandTotal.toLocaleString()} images`);
    console.log(`   Manquant: ${(2781188 - grandTotal).toLocaleString()} images`);
    console.log(`   Taux: ${((grandTotal / 2781188) * 100).toFixed(2)}%`);
}

accurateSupabaseCount();
