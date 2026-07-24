"""
merger.py - Core Merging Engine with 12+ Strategies
Handles all file grouping and merging logic
"""

import os
import re
from datetime import date, datetime
from collections import defaultdict
from typing import Dict, List, Optional
from pathlib import Path


class EnhancedMerger:
    """
    Advanced file merging engine with multiple strategies
    """
    
    def __init__(self, config: Dict):
        self.source_dir = config.get('source_dir', '')
        self.output_dir = config.get('output_dir', '')
        self.strategy = config.get('strategy', 'filename_prefix')
        self.file_types = [ft.lstrip('.') for ft in config.get('file_types', ['md', 'txt'])]
        self.options = config
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Initialize classifier if needed
        if self.strategy in ['intelligent_classification', 'smart_rename_and_merge']:
            from src.classifier import IntelligentClassifier
            self.classifier = IntelligentClassifier()
    
    def run(self) -> Dict:
        """
        Execute the merge operation and return results
        """
        strategies = {
            'filename_prefix': self._group_by_filename_prefix,
            'content_tag': self._group_by_content_tag,
            'date_stamp': self._group_by_date_stamp,
            'custom_regex': self._group_by_custom_regex,
            'file_size': self._group_by_file_size,
            'file_extension': self._group_by_extension,
            'directory_structure': self._group_by_directory,
            'keyword_density': self._group_by_keyword_density,
            'intelligent_classification': self._group_by_intelligent_classification,
            'para_smart_merge': self._group_by_para_method,
            'work_package_consolidation': self._group_by_work_package,
            'status_workflow_snapshot': self._group_by_status,
            'timeline_reconstruction': self._group_by_timeline,
        }
        
        strategy_func = strategies.get(self.strategy, self._group_by_filename_prefix)
        grouped_files = strategy_func()
        
        results = {'groups': {}, 'total_files': 0, 'output_files': []}
        
        if grouped_files:
            output_files = self._merge_groups(grouped_files)
            results['groups'] = {k: len(v) for k, v in grouped_files.items()}
            results['total_files'] = sum(len(v) for v in grouped_files.values())
            results['output_files'] = output_files
        
        return results
    
    def _get_valid_files(self):
        """Get files matching criteria with advanced filtering"""
        walk_func = os.walk if self.options.get('recursive', True) else lambda x: [(self.source_dir, [], os.listdir(self.source_dir))]
        
        for root, _, files in walk_func(self.source_dir):
            for file in files:
                # Check extension
                if not any(file.lower().endswith(f".{ext}") for ext in self.file_types):
                    continue
                
                fpath = os.path.join(root, file)
                
                # File size filter
                try:
                    size_kb = os.path.getsize(fpath) / 1024
                    min_size = self.options.get('min_file_size', 0)
                    max_size = self.options.get('max_file_size', 10000)
                    if not (min_size <= size_kb <= max_size):
                        continue
                except:
                    continue
                
                # Exclude pattern
                exclude = self.options.get('exclude_pattern', '')
                if exclude and re.search(exclude, file):
                    continue
                
                yield fpath
    
    def _group_by_filename_prefix(self) -> Dict[str, List[str]]:
        """Group files by prefix pattern (e.g., 'Project - Notes.md')"""
        groups = defaultdict(list)
        pattern_str = r'^(.+?) - .*?\.(' + '|'.join(self.file_types) + ')$'
        flags = 0 if self.options.get('case_sensitive') else re.IGNORECASE
        pattern = re.compile(pattern_str, flags)
        
        for fpath in self._get_valid_files():
            if match := pattern.match(os.path.basename(fpath)):
                groups[match.group(1)].append(fpath)
        return dict(groups)
    
    def _group_by_content_tag(self) -> Dict[str, List[str]]:
        """Group files by hashtags found in content"""
        groups = defaultdict(list)
        tags = self.options.get('tags', [])
        if not tags:
            raise ValueError("Content Tag strategy requires tags.")
        
        flags = 0 if self.options.get('case_sensitive') else re.IGNORECASE
        tag_patterns = {tag: re.compile(rf'#?{re.escape(tag)}\b', flags) for tag in tags}
        
        for fpath in self._get_valid_files():
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                for tag, pattern in tag_patterns.items():
                    if pattern.search(content):
                        groups[tag].append(fpath)
            except Exception as e:
                print(f"Skipping {fpath}: {e}")
        return dict(groups)
    
    def _group_by_date_stamp(self) -> Dict[str, List[str]]:
        """Group files by date stamps in filename"""
        groups = defaultdict(list)
        pattern = re.compile(r'(\d{8}|\d{6})')
        
        for fpath in self._get_valid_files():
            if match := pattern.search(os.path.basename(fpath)):
                groups[match.group(1)].append(fpath)
        return dict(groups)
    
    def _group_by_custom_regex(self) -> Dict[str, List[str]]:
        """Group files using custom regex pattern"""
        groups = defaultdict(list)
        pattern_str = self.options.get('pattern')
        if not pattern_str:
            raise ValueError("Custom regex requires a pattern.")
        
        flags = 0 if self.options.get('case_sensitive') else re.IGNORECASE
        pattern = re.compile(pattern_str, flags)
        group_index = self.options.get('group_index', 1)
        
        for fpath in self._get_valid_files():
            if match := pattern.match(os.path.basename(fpath)):
                try:
                    groups[match.group(group_index)].append(fpath)
                except IndexError:
                    pass
        return dict(groups)
    
    def _group_by_file_size(self) -> Dict[str, List[str]]:
        """Group by file size ranges"""
        groups = defaultdict(list)
        
        for fpath in self._get_valid_files():
            size_kb = os.path.getsize(fpath) / 1024
            
            if size_kb < 10:
                category = "Small (< 10 KB)"
            elif size_kb < 100:
                category = "Medium (10-100 KB)"
            elif size_kb < 1000:
                category = "Large (100KB-1MB)"
            else:
                category = "Very Large (> 1MB)"
            
            groups[category].append(fpath)
        return dict(groups)
    
    def _group_by_extension(self) -> Dict[str, List[str]]:
        """Group by file extension"""
        groups = defaultdict(list)
        
        for fpath in self._get_valid_files():
            ext = os.path.splitext(fpath)[1].lstrip('.')
            groups[ext.upper()].append(fpath)
        return dict(groups)
    
    def _group_by_directory(self) -> Dict[str, List[str]]:
        """Group by parent directory"""
        groups = defaultdict(list)
        
        for fpath in self._get_valid_files():
            parent_dir = os.path.basename(os.path.dirname(fpath))
            groups[parent_dir if parent_dir else "root"].append(fpath)
        return dict(groups)
    
    def _group_by_keyword_density(self) -> Dict[str, List[str]]:
        """Group by most frequent keyword"""
        groups = defaultdict(list)
        keywords = self.options.get('tags', [])
        if not keywords:
            raise ValueError("Keyword density requires tags.")
        
        for fpath in self._get_valid_files():
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read().lower()
                
                max_count = 0
                max_keyword = keywords[0]
                
                for keyword in keywords:
                    count = content.count(keyword.lower())
                    if count > max_count:
                        max_count = count
                        max_keyword = keyword
                
                if max_count > 0:
                    groups[f"{max_keyword} ({max_count} occurrences)"].append(fpath)
            except:
                pass
        return dict(groups)
    
    def _group_by_intelligent_classification(self) -> Dict[str, List[str]]:
        """Use AI classifier to group files"""
        groups = defaultdict(list)
        
        for fpath in self._get_valid_files():
            # Optional: Read content sample
            content = None
            if self.options.get('use_content_analysis', False):
                try:
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read(500)
                except:
                    pass
            
            category, subcategory, score, match_type = self.classifier.classify_file(fpath, content)
            
            if score >= self.options.get('min_confidence', 0.5):
                group_key = f"{category} - {subcategory}"
                groups[group_key].append(fpath)
            else:
                groups["Low Confidence"].append(fpath)
        
        return dict(groups)
    
    def _group_by_para_method(self) -> Dict[str, List[str]]:
        """Group by PARA methodology (Project, Area, Resource, Archive)"""
        groups = {'Projects': [], 'Areas': [], 'Resources': [], 'Archives': []}
        
        para_patterns = {
            'Projects': re.compile(r'#project|\bWP\d+\b|🚀', re.IGNORECASE),
            'Areas': re.compile(r'#area|📋', re.IGNORECASE),
            'Resources': re.compile(r'#resource|#template|📚', re.IGNORECASE),
            'Archives': re.compile(r'#archive|#complete|📦', re.IGNORECASE),
        }
        
        for fpath in self._get_valid_files():
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                matched = False
                for para_type, pattern in para_patterns.items():
                    if pattern.search(content):
                        groups[para_type].append(fpath)
                        matched = True
                        break
                
                if not matched:
                    groups.setdefault('Uncategorized', []).append(fpath)
            except:
                groups.setdefault('Uncategorized', []).append(fpath)
        
        return {k: v for k, v in groups.items() if v}
    
    def _group_by_work_package(self) -> Dict[str, List[str]]:
        """Group by work package identifiers (WP01, WP02, etc.)"""
        groups = defaultdict(list)
        wp_pattern = re.compile(r'\bWP(\d+)\b', re.IGNORECASE)
        
        for fpath in self._get_valid_files():
            basename = os.path.basename(fpath)
            if match := wp_pattern.search(basename):
                wp_num = match.group(1)
                groups[f"WP{wp_num}"].append(fpath)
            else:
                # Check content
                try:
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read(1000)
                    if match := wp_pattern.search(content):
                        wp_num = match.group(1)
                        groups[f"WP{wp_num}"].append(fpath)
                except:
                    pass
        
        return dict(groups)
    
    def _group_by_status(self) -> Dict[str, List[str]]:
        """Group by status tags (#active, #next, #complete, etc.)"""
        groups = defaultdict(list)
        status_patterns = {
            'Urgent': re.compile(r'#urgent|⚠️', re.IGNORECASE),
            'Active': re.compile(r'#active|#current|🔥', re.IGNORECASE),
            'Next': re.compile(r'#next|#todo|📌', re.IGNORECASE),
            'Backlog': re.compile(r'#backlog|#later|📋', re.IGNORECASE),
            'Complete': re.compile(r'#complete|#done|✅', re.IGNORECASE),
        }
        
        for fpath in self._get_valid_files():
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                for status, pattern in status_patterns.items():
                    if pattern.search(content):
                        groups[status].append(fpath)
                        break
            except:
                pass
        
        return dict(groups)
    
    def _group_by_timeline(self) -> Dict[str, List[str]]:
        """Group by date and sort chronologically"""
        files_with_dates = []
        
        for fpath in self._get_valid_files():
            # Try to extract date from filename
            basename = os.path.basename(fpath)
            date_match = re.search(r'(\d{8}|\d{4}-\d{2}-\d{2})', basename)
            
            if date_match:
                date_str = date_match.group(1)
                try:
                    if '-' in date_str:
                        file_date = datetime.strptime(date_str, '%Y-%m-%d')
                    else:
                        file_date = datetime.strptime(date_str, '%Y%m%d')
                    files_with_dates.append((file_date, fpath))
                except:
                    pass
            else:
                # Use file modification date
                try:
                    mtime = os.path.getmtime(fpath)
                    file_date = datetime.fromtimestamp(mtime)
                    files_with_dates.append((file_date, fpath))
                except:
                    pass
        
        # Sort by date
        files_with_dates.sort(key=lambda x: x[0])
        
        # Group by year-month
        groups = defaultdict(list)
        for file_date, fpath in files_with_dates:
            year_month = file_date.strftime('%Y-%m')
            groups[year_month].append(fpath)
        
        return dict(groups)
    
    def _merge_groups(self, groups: Dict[str, List[str]]) -> List[str]:
        """Merge grouped files into output documents"""
        today = date.today().strftime('%Y-%m-%d')
        output_format = self.options.get('output_format', 'txt')
        output_files = []
        
        for group_name, file_paths in groups.items():
            if not file_paths:
                continue
            
            file_paths.sort()
            safe_name = re.sub(r'[^\w\-]', '_', group_name)
            output_file = os.path.join(self.output_dir, f"merged_{safe_name}_{today}.{output_format}")
            
            try:
                self._write_merged_file(output_file, group_name, file_paths, output_format)
                output_files.append(output_file)
                print(f"✓ Created {output_file}")
            except Exception as e:
                print(f"✗ Error creating {output_file}: {e}")
        
        return output_files
    
    def _write_merged_file(self, output_file: str, group_name: str, file_paths: List[str], format: str):
        """Write merged content to output file"""
        today = date.today().strftime('%Y-%m-%d')
        
        with open(output_file, 'w', encoding='utf-8') as outfile:
            if format == 'html':
                self._write_html_header(outfile, group_name, today, len(file_paths))
            elif format == 'md':
                self._write_markdown_header(outfile, group_name, today, len(file_paths))
            else:
                self._write_text_header(outfile, group_name, today, len(file_paths))
            
            for i, path in enumerate(file_paths):
                if i > 0:
                    if format == 'html':
                        outfile.write("\n<hr>\n")
                    else:
                        outfile.write("\n\n---\n\n")
                
                self._write_file_content(outfile, path, format)
            
            if format == 'html':
                outfile.write("\n</body></html>")
    
    def _write_html_header(self, file, title, date, count):
        file.write(f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; padding: 20px; }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        pre {{ background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }}
        .metadata {{ color: #7f8c8d; font-size: 0.9em; margin-bottom: 20px; }}
    </style>
</head>
<body>
    <h1>Merged: {title}</h1>
    <div class="metadata">
        <strong>Date:</strong> {date} | <strong>Files:</strong> {count}
    </div>
""")
    
    def _write_markdown_header(self, file, title, date, count):
        file.write(f"""# Merged: {title}

*Date: {date} | Files: {count} | Strategy: {self.strategy}*

---

""")
    
    def _write_text_header(self, file, title, date, count):
        file.write(f"""# Merged: {title}
*Date: {date} | Files: {count}*

---

""")
    
    def _write_file_content(self, outfile, fpath, format):
        """Write individual file content"""
        basename = os.path.basename(fpath)
        
        if format == 'html':
            outfile.write(f"<h2>Source: {basename}</h2>\n<pre>\n")
        else:
            outfile.write(f"## Source: {basename}\n\n")
        
        try:
            with open(fpath, 'r', encoding='utf-8', errors='ignore') as infile:
                content = infile.read()
                outfile.write(content)
        except Exception as e:
            outfile.write(f"\n*ERROR READING FILE: {e}*\n")
        
        if format == 'html':
            outfile.write("</pre>\n")
