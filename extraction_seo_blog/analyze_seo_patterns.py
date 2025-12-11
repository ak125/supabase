#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Analyse automatique des patterns SEO dans les fichiers PHP
Extrait : title, meta description, keywords, robots, canonical, etc.
"""

import os
import re
import json
from pathlib import Path
from collections import defaultdict

class SEOPatternAnalyzer:
    def __init__(self, directory):
        self.directory = directory
        self.seo_patterns = defaultdict(list)
        self.file_analysis = {}
        
    def analyze_file(self, filepath):
        """Analyse un fichier PHP pour extraire les patterns SEO"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            filename = os.path.basename(filepath)
            analysis = {
                'filename': filename,
                'seo_elements': {}
            }
            
            # 1. Extraction du type de page
            type_match = re.search(r'\$typefile\s*=\s*["\']([^"\']+)["\']', content)
            if type_match:
                analysis['page_type'] = type_match.group(1)
            
            # 2. Extraction du fichier ariane
            ariane_match = re.search(r'\$arianefile\s*=\s*["\']([^"\']+)["\']', content)
            if ariane_match:
                analysis['ariane_file'] = ariane_match.group(1)
            
            # 3. Meta Title
            title_patterns = [
                r'<title>\s*<\?php\s+echo\s+\$([^;]+);',
                r'\$pagetitle\s*=\s*["\']([^"\']+)["\']',
                r'\$pagetitle\s*=\s*([^;]+);'
            ]
            for pattern in title_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    analysis['seo_elements']['title'] = matches
                    break
            
            # 4. Meta Description
            desc_patterns = [
                r'<meta\s+name="description"\s+content="<\?php\s+echo\s+\$([^;]+);',
                r'\$pagedescription\s*=\s*["\']([^"\']+)["\']',
                r'\$pagedescription\s*=\s*([^;]+);'
            ]
            for pattern in desc_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    analysis['seo_elements']['description'] = matches
                    break
            
            # 5. Meta Keywords
            kw_patterns = [
                r'<meta\s+name="keywords"\s+content="<\?php\s+echo\s+\$([^;]+);',
                r'\$pagekeywords\s*=\s*["\']([^"\']+)["\']',
                r'\$pagekeywords\s*=\s*([^;]+);'
            ]
            for pattern in kw_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    analysis['seo_elements']['keywords'] = matches
                    break
            
            # 6. Robots meta
            robots_patterns = [
                r'<meta\s+name="robots"\s+content="<\?php\s+echo\s+\$([^;]+);',
                r'\$pageRobots\s*=\s*["\']([^"\']+)["\']',
                r'if\(\$relfollow==1\)\s*\{\s*\$pageRobots\s*=\s*"([^"]+)"'
            ]
            for pattern in robots_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    analysis['seo_elements']['robots'] = matches
                    break
            
            # 7. Canonical
            canonical_match = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', content)
            if canonical_match:
                analysis['seo_elements']['canonical'] = canonical_match.group(1)
            
            # 8. H1
            h1_patterns = [
                r'<h1>([^<]+)</h1>',
                r'<h1><\?php\s+echo\s+\$([^;]+);',
                r'\$pageh1\s*=\s*["\']([^"\']+)["\']',
                r'\$pageh1\s*=\s*([^;]+);'
            ]
            for pattern in h1_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    analysis['seo_elements']['h1'] = matches
                    break
            
            # 9. Open Graph
            og_patterns = {
                'og:title': r'<meta\s+property="og:title"\s+content="([^"]+)"',
                'og:description': r'<meta\s+property="og:description"\s+content="([^"]+)"',
                'og:image': r'<meta\s+property="og:image"\s+content="([^"]+)"',
                'og:url': r'<meta\s+property="og:url"\s+content="([^"]+)"'
            }
            for og_name, pattern in og_patterns.items():
                matches = re.findall(pattern, content)
                if matches:
                    if 'open_graph' not in analysis['seo_elements']:
                        analysis['seo_elements']['open_graph'] = {}
                    analysis['seo_elements']['open_graph'][og_name] = matches
            
            # 10. Requêtes SQL SEO
            seo_queries = re.findall(r'SELECT\s+([^FROM]+)\s+FROM\s+(__SEO_\w+|___META_TAGS_ARIANE|__BLOG_META_TAGS_ARIANE)', content, re.IGNORECASE)
            if seo_queries:
                analysis['seo_sql_queries'] = seo_queries
            
            # 11. Variables SEO utilisées
            seo_vars = set(re.findall(r'\$page(title|description|keywords|h1|content|Robots)', content))
            if seo_vars:
                analysis['seo_variables_used'] = list(seo_vars)
            
            # 12. DNS Prefetch
            prefetch = re.findall(r'<link\s+rel="dns-prefetch"\s+href="([^"]+)"', content)
            if prefetch:
                analysis['seo_elements']['dns_prefetch'] = prefetch
            
            # 13. Preload
            preload = re.findall(r'<link\s+rel="preload"\s+as="([^"]+)"\s+href="([^"]+)"', content)
            if preload:
                analysis['seo_elements']['preload'] = preload
            
            self.file_analysis[filename] = analysis
            return analysis
            
        except Exception as e:
            print(f"❌ Erreur lors de l'analyse de {filepath}: {e}")
            return None
    
    def analyze_directory(self):
        """Analyse tous les fichiers PHP du répertoire"""
        php_files = list(Path(self.directory).rglob('*.php'))
        print(f"📂 Analyse de {len(php_files)} fichiers PHP...\n")
        
        for php_file in php_files:
            analysis = self.analyze_file(php_file)
            if analysis:
                print(f"✅ {analysis['filename']}")
        
        print(f"\n✅ Analyse terminée : {len(self.file_analysis)} fichiers analysés\n")
    
    def generate_report(self):
        """Génère un rapport détaillé"""
        report = {
            'summary': {
                'total_files': len(self.file_analysis),
                'files_with_seo': sum(1 for a in self.file_analysis.values() if a.get('seo_elements'))
            },
            'page_types': defaultdict(list),
            'seo_patterns': defaultdict(set),
            'files': self.file_analysis
        }
        
        # Grouper par type de page
        for filename, analysis in self.file_analysis.items():
            page_type = analysis.get('page_type', 'unknown')
            report['page_types'][page_type].append(filename)
            
            # Collecter les patterns SEO uniques
            for element, values in analysis.get('seo_elements', {}).items():
                if isinstance(values, list):
                    for v in values:
                        report['seo_patterns'][element].add(str(v))
                elif isinstance(values, dict):
                    for k, v in values.items():
                        report['seo_patterns'][f"{element}.{k}"].add(str(v))
                else:
                    report['seo_patterns'][element].add(str(values))
        
        # Convertir les sets en listes pour JSON
        report['seo_patterns'] = {k: list(v) for k, v in report['seo_patterns'].items()}
        
        return report
    
    def export_to_json(self, output_file):
        """Exporte les résultats en JSON"""
        report = self.generate_report()
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"📄 Rapport exporté : {output_file}")
    
    def print_summary(self):
        """Affiche un résumé de l'analyse"""
        report = self.generate_report()
        
        print("\n" + "="*60)
        print("📊 RÉSUMÉ DE L'ANALYSE SEO")
        print("="*60)
        
        print(f"\n📁 Fichiers analysés : {report['summary']['total_files']}")
        print(f"✅ Fichiers avec config SEO : {report['summary']['files_with_seo']}")
        
        print("\n📋 Types de pages identifiés :")
        for page_type, files in report['page_types'].items():
            print(f"  • {page_type} : {len(files)} fichiers")
        
        print("\n🏷️  Éléments SEO trouvés :")
        for element, patterns in sorted(report['seo_patterns'].items()):
            print(f"  • {element} : {len(patterns)} patterns uniques")
        
        print("\n" + "="*60)

def main():
    # Analyser tous les fichiers PHP téléchargés
    analyzer = SEOPatternAnalyzer('/workspaces/supabase/extraction_seo_blog')
    
    print("🔍 ANALYSE DES PATTERNS SEO")
    print("="*60 + "\n")
    
    analyzer.analyze_directory()
    analyzer.print_summary()
    analyzer.export_to_json('seo_analysis_complete.json')
    
    print("\n✅ EXTRACTION SEO TERMINÉE !\n")

if __name__ == "__main__":
    main()
