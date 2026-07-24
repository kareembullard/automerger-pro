"""
filters.py - Advanced Filtering System
Provides flexible and chainable filters for file processing
"""

import os
import re
from datetime import datetime
from typing import List, Dict, Callable, Optional, Any
from pathlib import Path


class FileFilter:
    """
    Advanced file filtering system with chainable filters
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.filters: List[Callable] = []
        self._load_default_filters()
    
    def _load_default_filters(self):
        """Initialize built-in filters"""
        self.extension_filter = lambda x: any(x.lower().endswith(ext) for ext in self.config.get('extensions', []))
        self.size_filter = lambda x: self._check_file_size(x)
        self.date_filter = lambda x: self._check_file_date(x)
        self.pattern_filter = lambda x: self._check_file_pattern(x)
        self.content_filter = lambda x: self._check_file_content(x)
    
    def add_filter(self, filter_func: Callable[[str], bool], name: Optional[str] = None) -> 'FileFilter':
        """Add a custom filter to the chain"""
        if name:
            setattr(self, f"{name}_filter", filter_func)
        self.filters.append(filter_func)
        return self  # Enable chaining
    
    def apply_filters(self, file_list: List[str]) -> List[str]:
        """Apply all filters to the file list"""
        if not self.filters:
            return file_list
        
        filtered_files = []
        for file_path in file_list:
            if self._passes_all_filters(file_path):
                filtered_files.append(file_path)
        
        return filtered_files
    
    def _passes_all_filters(self, file_path: str) -> bool:
        """Check if file passes all filters"""
        try:
            return all(f(file_path) for f in self.filters)
        except Exception as e:
            print(f"Filter error on {file_path}: {e}")
            return False
    
    def _check_file_size(self, file_path: str) -> bool:
        """Check if file size is within limits"""
        try:
            size = os.path.getsize(file_path)
            min_size = self.config.get('min_size', 0)
            max_size = self.config.get('max_size', float('inf'))
            return min_size <= size <= max_size
        except:
            return False
    
    def _check_file_date(self, file_path: str) -> bool:
        """Check if file date is within range"""
        try:
            mtime = os.path.getmtime(file_path)
            file_date = datetime.fromtimestamp(mtime)
            
            start_date = self.config.get('start_date')
            end_date = self.config.get('end_date')
            
            if start_date and file_date < start_date:
                return False
            if end_date and file_date > end_date:
                return False
            return True
        except:
            return False
    
    def _check_file_pattern(self, file_path: str) -> bool:
        """Check if filename matches pattern"""
        try:
            pattern = self.config.get('pattern')
            if not pattern:
                return True
            
            filename = os.path.basename(file_path)
            return bool(re.search(pattern, filename, re.IGNORECASE))
        except:
            return False
    
    def _check_file_content(self, file_path: str) -> bool:
        """Check if file content matches criteria"""
        content_pattern = self.config.get('content_pattern')
        if not content_pattern:
            return True
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            return bool(re.search(content_pattern, content, re.IGNORECASE))
        except:
            return False
    
    # === Convenience Methods for Common Filters ===
    
    def by_extension(self, extensions: List[str]) -> 'FileFilter':
        """Filter by file extensions"""
        self.config['extensions'] = [ext.lstrip('.') for ext in extensions]
        self.add_filter(self.extension_filter, 'extension')
        return self
    
    def by_size(self, min_size: int = 0, max_size: Optional[int] = None) -> 'FileFilter':
        """Filter by file size (in bytes)"""
        self.config['min_size'] = min_size
        self.config['max_size'] = max_size or float('inf')
        self.add_filter(self.size_filter, 'size')
        return self
    
    def by_date(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> 'FileFilter':
        """Filter by file modification date"""
        self.config['start_date'] = start_date
        self.config['end_date'] = end_date
        self.add_filter(self.date_filter, 'date')
        return self
    
    def by_pattern(self, pattern: str) -> 'FileFilter':
        """Filter by filename pattern (regex)"""
        self.config['pattern'] = pattern
        self.add_filter(self.pattern_filter, 'pattern')
        return self
    
    def by_content(self, content_pattern: str) -> 'FileFilter':
        """Filter by file content (regex)"""
        self.config['content_pattern'] = content_pattern
        self.add_filter(self.content_filter, 'content')
        return self
    
    def exclude_patterns(self, patterns: List[str]) -> 'FileFilter':
        """Exclude files matching patterns"""
        def exclude_filter(file_path: str) -> bool:
            filename = os.path.basename(file_path)
            return not any(re.search(p, filename, re.IGNORECASE) for p in patterns)
        
        self.add_filter(exclude_filter, 'exclude')
        return self
    
    def min_confidence(self, threshold: float) -> 'FileFilter':
        """Filter based on classification confidence"""
        from .classifier import IntelligentClassifier
        classifier = IntelligentClassifier()
        
        def confidence_filter(file_path: str) -> bool:
            try:
                _, _, confidence, _ = classifier.classify_file(file_path)
                return confidence >= threshold
            except:
                return False
        
        self.add_filter(confidence_filter, 'confidence')
        return self
    
    def custom_filter(self, filter_func: Callable[[str], bool], name: Optional[str] = None) -> 'FileFilter':
        """Add a custom filter function"""
        return self.add_filter(filter_func, name)


# === Usage Example ===
"""
# Create filter chain
filter_chain = FileFilter()
filtered_files = (
    filter_chain
    .by_extension(['.md', '.txt'])
    .by_size(min_size=1000)
    .by_pattern(r'^\\d{4}-\\d{2}')
    .by_content(r'#important')
    .exclude_patterns([r'\\.tmp$', r'~$'])
    .apply_filters(file_list)
)
"""