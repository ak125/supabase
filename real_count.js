#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');
const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY);

async function realCount() {
    console.log('📊 COMPTAGE RÉEL - SANS AUCUNE LIMITE\n');
    
    const { data: folders } = await supabase.storage.from('rack-images').list('', { limit: 1000 });
    
    let total = 0;
    
    for (let i = 0; i < folders.length; i++) {
        let folderCount = 0;
        let offset = 0;
        
        // Pagination infinie jusqu'à ce qu'il n'y ait plus de fichiers
        while (true) {
            const { data: files } = await supabase.storage
                .from('rack-images')
                .list(folders[i].name, { limit: 1000, offset });
            
            if (!files || files.length === 0) break;
            
            folderCount += files.length;
            offset += 1000;
            
            if (files.length < 1000) break; // Dernière page
        }
        
        total += folderCount;
        
        if ((i + 1) % 20 === 0) {
            console.log(`✓ ${i + 1}/${folders.length} dossiers: ${total.toLocaleString()} images`);
        }
    }
    
    console.log(`\n🎯 TOTAL RÉEL SUPABASE: ${total.toLocaleString()} images`);
    console.log(`📊 VPS Total: 2,781,188 images`);
    console.log(`📉 MANQUANT: ${(2781188 - total).toLocaleString()} images`);
    console.log(`📈 TAUX: ${((total / 2781188) * 100).toFixed(2)}%`);
}

realCount();
