#!/usr/bin/env node

require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');

const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const BUCKET_NAME = process.env.BUCKET_NAME || 'rack-images';

console.log('🔧 Test de configuration Supabase pour migration d\'images');
console.log('=' .repeat(60));
console.log('');

if (!SUPABASE_URL || !SUPABASE_SERVICE_ROLE_KEY) {
    console.error('❌ Variables manquantes dans .env:');
    console.error('   - SUPABASE_URL:', SUPABASE_URL ? '✅' : '❌');
    console.error('   - SUPABASE_SERVICE_ROLE_KEY:', SUPABASE_SERVICE_ROLE_KEY ? '✅' : '❌');
    process.exit(1);
}

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);

async function testSupabaseConnection() {
    try {
        console.log('1️⃣  Test de connexion Supabase...');
        
        // Test de base
        const { data, error } = await supabase.from('dummy_table').select('*').limit(1);
        if (error && error.code === 'PGRST116') {
            console.log('✅ Connexion Supabase réussie (table inexistante = normal)');
        } else {
            console.log('✅ Connexion Supabase réussie');
        }

        console.log('');
        console.log('2️⃣  Test de Supabase Storage...');
        
        // Lister les buckets existants
        const { data: buckets, error: bucketsError } = await supabase.storage.listBuckets();
        if (bucketsError) {
            console.error('❌ Erreur listage buckets:', bucketsError.message);
            return false;
        }
        
        console.log('📦 Buckets existants:');
        buckets.forEach(bucket => {
            console.log(`   • ${bucket.name} (${bucket.public ? 'public' : 'privé'})`);
        });

        console.log('');
        console.log('3️⃣  Vérification/Création du bucket pour images...');
        
        // Vérifier si le bucket existe
        const bucketExists = buckets.some(bucket => bucket.name === BUCKET_NAME);
        
        if (!bucketExists) {
            console.log(`📁 Création du bucket "${BUCKET_NAME}"...`);
            const { error: createError } = await supabase.storage.createBucket(BUCKET_NAME, {
                public: true,
                allowedMimeTypes: ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp', 'image/bmp'],
                fileSizeLimit: 50 * 1024 * 1024 // 50MB
            });
            
            if (createError) {
                console.error(`❌ Erreur création bucket: ${createError.message}`);
                return false;
            }
            console.log(`✅ Bucket "${BUCKET_NAME}" créé avec succès`);
        } else {
            console.log(`✅ Bucket "${BUCKET_NAME}" existe déjà`);
        }

        console.log('');
        console.log('4️⃣  Test d\'upload...');
        
        // Test d'upload avec un petit fichier
        const testContent = Buffer.from('Test image migration');
        const testFileName = `test-${Date.now()}.jpg`;
        
        const { data: uploadData, error: uploadError } = await supabase.storage
            .from(BUCKET_NAME)
            .upload(testFileName, testContent, {
                contentType: 'image/jpeg'
            });
            
        if (uploadError) {
            console.error(`❌ Erreur test upload: ${uploadError.message}`);
            return false;
        }
        
        console.log(`✅ Test upload réussi: ${testFileName}`);
        
        // Nettoyer le fichier test
        await supabase.storage.from(BUCKET_NAME).remove([testFileName]);
        console.log('🧹 Fichier test supprimé');

        console.log('');
        console.log('5️⃣  URL publique de base:');
        console.log(`🔗 ${SUPABASE_URL}/storage/v1/object/public/${BUCKET_NAME}/`);

        return true;

    } catch (err) {
        console.error('❌ Erreur:', err.message);
        return false;
    }
}

async function main() {
    const success = await testSupabaseConnection();
    
    console.log('');
    console.log('=' .repeat(60));
    if (success) {
        console.log('🎉 Configuration Supabase prête pour la migration !');
        console.log('');
        console.log('📋 Prochaines étapes:');
        console.log('   1. Choisir quelle partie migrer (test recommandé)');
        console.log('   2. Lancer la migration des images');
        console.log('   3. Vérifier les résultats');
    } else {
        console.log('❌ Configuration incomplète. Vérifiez les erreurs ci-dessus.');
    }
}

main().catch(console.error);