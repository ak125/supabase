<?php
// Script d'extraction SEO via PHP
require_once('config_sql.conf.php');

function exportToJSON($conn, $query, $filename) {
    $result = $conn->query($query);
    if ($result && $result->num_rows > 0) {
        $data = [];
        while($row = $result->fetch_assoc()) {
            $data[] = $row;
        }
        file_put_contents($filename, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE));
        echo "✅ $filename : " . count($data) . " lignes\n";
        return count($data);
    }
    echo "❌ $filename : Aucune donnée\n";
    return 0;
}

echo "🔍 EXTRACTION SEO EN COURS...\n\n";

// 1. Meta tags standards
exportToJSON($conn, "SELECT * FROM ___META_TAGS_ARIANE", "seo_database_export/meta_tags_ariane.json");

// 2. Meta tags blog
exportToJSON($conn, "SELECT * FROM __BLOG_META_TAGS_ARIANE", "seo_database_export/blog_meta_tags.json");

// 3. SEO Gammes
exportToJSON($conn, "SELECT * FROM __SEO_GAMME", "seo_database_export/seo_gamme.json");

// 4. SEO Types
exportToJSON($conn, "SELECT * FROM __SEO_TYPE LIMIT 500", "seo_database_export/seo_type.json");

// 5. Gammes
exportToJSON($conn, "SELECT PG_ID, PG_NAME, PG_NAME_META, PG_ALIAS, PG_RELFOLLOW FROM PIECES_GAMME", "seo_database_export/pieces_gamme.json");

// 6. Marques
exportToJSON($conn, "SELECT MARQUE_ID, MARQUE_NAME, MARQUE_NAME_META, MARQUE_NAME_META_TITLE, MARQUE_ALIAS, MARQUE_RELFOLLOW FROM AUTO_MARQUE WHERE MARQUE_DISPLAY=1", "seo_database_export/auto_marque.json");

echo "\n✅ EXTRACTION TERMINÉE !\n";
?>
