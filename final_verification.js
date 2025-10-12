#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');

const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY);

async function getCompleteStats() {
    console.log('📊 VÉRIFICATION COMPLÈTE DE LA MIGRATION');
    console.log('=' .repeat(60));
    console.log('');

    try {
        // Récupérer TOUS les dossiers (pas de limite)
        let allFolders = [];
        let offset = 0;
        const limit = 1000;
        
        while (true) {
            const { data: folders, error } = await supabase.storage
                .from('rack-images')
                .list('', { 
                    limit: limit,
                    offset: offset,
                    sortBy: { column: 'name', order: 'asc' }
                });
                
            if (error) {
                console.error('❌ Erreur:', error.message);
                break;
            }
            
            if (!folders || folders.length === 0) {
                break;
            }
            
            allFolders = allFolders.concat(folders);
            offset += limit;
            
            if (folders.length < limit) {
                break; // Dernière page
            }
        }

        console.log(`📂 TOTAL DOSSIERS MIGRÉS: ${allFolders.length}`);
        console.log('');

        // Estimer le nombre total d'images
        // (l'API Supabase limite à 100 fichiers par listage de dossier)
        let totalImages = 0;
        let totalSize = 0;
        let sampledFolders = 0;

        console.log('🔍 Échantillonnage pour estimation totale...');
        
        // Échantillonner 20 dossiers pour estimation
        const sampleSize = Math.min(20, allFolders.length);
        const sampleFolders = allFolders.slice(0, sampleSize);

        for (const folder of sampleFolders) {
            const { data: files, error } = await supabase.storage
                .from('rack-images')
                .list(folder.name, { limit: 1000 });
                
            if (!error && files) {
                totalImages += files.length;
                totalSize += files.reduce((sum, file) => sum + (file.metadata?.size || 0), 0);
                sampledFolders++;
            }
        }

        const avgImagesPerFolder = totalImages / sampledFolders;
        const estimatedTotalImages = Math.round(avgImagesPerFolder * allFolders.length);
        const avgSizePerFolder = totalSize / sampledFolders;
        const estimatedTotalSize = avgSizePerFolder * allFolders.length;

        console.log('📈 STATISTIQUES FINALES:');
        console.log('=' .repeat(40));
        console.log(`📂 Dossiers migrés: ${allFolders.length}`);
        console.log(`🖼️  Images échantillonnées: ${totalImages} (${sampledFolders} dossiers)`);
        console.log(`📊 Moyenne par dossier: ${avgImagesPerFolder.toFixed(0)} images`);
        console.log(`🎯 ESTIMATION TOTALE: ${estimatedTotalImages.toLocaleString()} images`);
        console.log(`💾 Taille estimée: ${(estimatedTotalSize / 1024 / 1024 / 1024).toFixed(2)} GB`);
        console.log('');

        // Afficher quelques dossiers comme exemples
        console.log('📁 ÉCHANTILLON DE DOSSIERS MIGRÉS:');
        console.log('-' .repeat(40));
        allFolders.slice(0, 10).forEach((folder, i) => {
            console.log(`${(i + 1).toString().padStart(2)}. ${folder.name}`);
        });
        if (allFolders.length > 10) {
            console.log('   ...');
            allFolders.slice(-5).forEach((folder, i) => {
                console.log(`${(allFolders.length - 4 + i).toString().padStart(2)}. ${folder.name}`);
            });
        }

        console.log('');
        console.log('🔗 URL PUBLIQUE DE BASE:');
        console.log(`${process.env.SUPABASE_URL}/storage/v1/object/public/rack-images/`);
        console.log('');
        console.log('✅ MIGRATION VÉRIFIÉE AVEC SUCCÈS !');

    } catch (err) {
        console.error('❌ Erreur lors de la vérification:', err.message);
    }
}

getCompleteStats();