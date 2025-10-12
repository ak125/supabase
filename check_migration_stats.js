#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');

const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY);

async function checkMigrationStats() {
    console.log('📊 Statistiques de migration Supabase Storage');
    console.log('=' .repeat(50));
    console.log('');

    try {
        // Lister tous les dossiers dans le bucket
        const { data: folders, error } = await supabase.storage.from('rack-images').list();
        
        if (error) {
            console.error('❌ Erreur:', error.message);
            return;
        }

        console.log(`📂 ${folders.length} dossiers trouvés:`);
        console.log('');

        let totalFiles = 0;
        let totalSize = 0;

        for (const folder of folders) {
            const { data: files, error: filesError } = await supabase.storage
                .from('rack-images')
                .list(folder.name);

            if (filesError) {
                console.log(`❌ ${folder.name}: Erreur - ${filesError.message}`);
                continue;
            }

            const folderSize = files.reduce((sum, file) => sum + (file.metadata?.size || 0), 0);
            totalFiles += files.length;
            totalSize += folderSize;

            console.log(`📁 ${folder.name}:`);
            console.log(`   • ${files.length} fichiers`);
            console.log(`   • ${(folderSize / 1024 / 1024).toFixed(2)} MB`);
            
            if (files.length > 0) {
                console.log(`   • Exemple: ${files[0].name}`);
                console.log(`   • URL: ${process.env.SUPABASE_URL}/storage/v1/object/public/rack-images/${folder.name}/${files[0].name}`);
            }
            console.log('');
        }

        console.log('=' .repeat(50));
        console.log('📈 RÉSUMÉ TOTAL:');
        console.log(`   🗂️  ${folders.length} dossiers migrés`);
        console.log(`   🖼️  ${totalFiles} images au total`);
        console.log(`   💾 ${(totalSize / 1024 / 1024).toFixed(2)} MB stockés`);
        console.log('');
        console.log('🔗 URL de base du bucket:');
        console.log(`   ${process.env.SUPABASE_URL}/storage/v1/object/public/rack-images/`);

    } catch (err) {
        console.error('❌ Erreur:', err.message);
    }
}

checkMigrationStats();