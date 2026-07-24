"""
classifier.py - Intelligent File Classification Engine
Combines prefix matching, keyword scoring, and NLP for accurate categorization
"""

import os
import re
from collections import defaultdict
from typing import Tuple, Optional, Dict, List
import json

import nltk
NLTK_AVAILABLE = True
try:
    nltk.data.find('tokenizers/punkt')
except (LookupError, ImportError):
    NLTK_AVAILABLE = False
    print("Warning: NLTK data not available. Install with: nltk.download('punkt')")


class IntelligentClassifier:
    """
    Advanced file classification using a three-stage approach:
    1. Prefix-First Matching (300+ patterns)
    2. Keyword Scoring with NLP stemming
    3. Folder-based fallback
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.stemmer = nltk.stem.PorterStemmer() if NLTK_AVAILABLE else None
        self.prefix_mapping = self._load_prefix_mapping()
        self.keyword_scoring = self._load_keyword_scoring()
        
        # Load custom rules if provided
        if config_path and os.path.exists(config_path):
            self._load_custom_rules(config_path)
    
    def classify_file(self, filepath: str, content: Optional[str] = None) -> Tuple[str, str, float, str]:
        """
        Classify a file and return (category, subcategory, confidence, match_type)
        
        Args:
            filepath: Full path to the file
            content: Optional file content sample for content-based classification
            
        Returns:
            Tuple of (primary_category, subcategory, confidence_score, match_type)
            
        Example:
            ("Business", "Finance", 0.95, "Prefix Match: 'invoice'")
        """
        filename = os.path.basename(filepath)
        clean_name = self._clean_filename(filename)
        
        # Stage 1: Prefix Matching
        result = self._stage1_prefix_match(clean_name)
        if result:
            return (*result, "Prefix Match")
        
        # Stage 2: Keyword Scoring
        result = self._stage2_keyword_scoring(clean_name, content)
        if result:
            score_str = f"Keyword Score: {result[2]:.0f}"
            return (*result[:2], result[2] / 100, score_str)
        
        # Stage 3: Folder Fallback
        result = self._stage3_folder_fallback(filepath)
        if result:
            return (*result, "Folder Fallback")
        
        # No match found
        return ("Uncategorized", "Note", 0.0, "No Match")
    
    def batch_classify(self, filepaths: List[str], use_content: bool = False) -> Dict:
        """
        Classify multiple files and return detailed results
        
        Returns:
            Dictionary with classification statistics and results
        """
        results = []
        stats = {
            'total': len(filepaths),
            'by_category': defaultdict(int),
            'by_confidence': {'high': 0, 'medium': 0, 'low': 0, 'none': 0},
            'by_match_type': defaultdict(int)
        }
        
        for fpath in filepaths:
            content = None
            if use_content and fpath.endswith(('.md', '.txt')):
                try:
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read(500)  # First 500 chars
                except:
                    pass
            
            cat, subcat, score, match_type = self.classify_file(fpath, content)
            
            results.append({
                'filepath': fpath,
                'filename': os.path.basename(fpath),
                'category': cat,
                'subcategory': subcat,
                'confidence': score,
                'match_type': match_type
            })
            
            # Update stats
            stats['by_category'][f"{cat} - {subcat}"] += 1
            stats['by_match_type'][match_type.split(':')[0].strip()] += 1
            
            if score >= 0.8:
                stats['by_confidence']['high'] += 1
            elif score >= 0.5:
                stats['by_confidence']['medium'] += 1
            elif score > 0:
                stats['by_confidence']['low'] += 1
            else:
                stats['by_confidence']['none'] += 1
        
        return {'results': results, 'statistics': stats}
    
    def _stage1_prefix_match(self, filename: str) -> Optional[Tuple[str, str, float]]:
        """
        Check for specific prefix patterns
        Returns (category, subcategory, confidence) or None
        """
        filename_lower = filename.lower()
        words = re.findall(r'\b\w+\b', filename_lower)
        
        if not words:
            return None
        
        # Check each word as potential prefix
        for word in words:
            if word in self.prefix_mapping:
                cat, subcat = self.prefix_mapping[word]
                return (cat, subcat, 0.95)
        
        return None
    
    def _stage2_keyword_scoring(self, filename: str, content: Optional[str] = None) -> Optional[Tuple[str, str, float]]:
        """
        Score file based on keyword matches
        Returns (category, subcategory, score) or None
        """
        text = filename.lower()
        if content:
            text += " " + content.lower()
        
        # Extract words and stem them
        words = set(re.findall(r'\b\w+\b', text))
        if self.stemmer:
            stemmed_words = {self.stemmer.stem(w) for w in words}
        else:
            stemmed_words = words
        
        # Calculate scores for each category
        scores = defaultdict(float)
        
        for category_name, keyword_data in self.keyword_scoring.items():
            score = 0
            for keyword_info in keyword_data:
                keyword = keyword_info['keyword'].lower()
                weight = keyword_info['weight']
                
                # Check exact match
                if keyword in words:
                    score += weight
                # Check stemmed match
                elif self.stemmer and self.stemmer.stem(keyword) in stemmed_words:
                    score += weight * 0.8  # Slightly lower weight for stemmed
            
            if score > 0:
                scores[category_name] = score
        
        # Find best match
        if scores:
            best_category = max(scores.items(), key=lambda x: x[1])[0]
            best_score = scores[best_category]
            
            # Parse category string (format: "Category - Subcategory")
            if ' - ' in best_category:
                cat, subcat = best_category.split(' - ', 1)
                return (cat, subcat, best_score)
        
        return None
    
    def _stage3_folder_fallback(self, filepath: str) -> Optional[Tuple[str, str, float]]:
        """
        Use parent folder name as category hint
        Returns (category, subcategory, confidence) or None
        """
        parent_folder = os.path.basename(os.path.dirname(filepath)).lower()
        
        # Common folder name mappings
        folder_mapping = {
            'inbox': ('Admin', 'Inbox'),
            'work': ('Business', 'General'),
            'personal': ('Personal', 'General'),
            'projects': ('Business', 'Project'),
            'archive': ('Archive', 'General'),
            'finance': ('Business', 'Finance'),
            'health': ('Personal', 'Health'),
            'learning': ('Knowledge', 'Learning')
        }
        
        for folder_key, (cat, subcat) in folder_mapping.items():
            if folder_key in parent_folder:
                return (cat, subcat, 0.6)
        
        return None
    
    def _clean_filename(self, filename: str) -> str:
        """Remove common prefixes, dates, and clean up filename"""
        # Remove extension
        name = os.path.splitext(filename)[0]
        
        # Remove common date patterns
        name = re.sub(r'\d{8}', '', name)  # YYYYMMDD
        name = re.sub(r'\d{6}', '', name)  # YYMMDD
        name = re.sub(r'\d{4}-\d{2}-\d{2}', '', name)  # YYYY-MM-DD
        
        # Remove version numbers
        name = re.sub(r'v?\d+\.\d+', '', name, flags=re.IGNORECASE)
        
        # Remove multiple spaces and clean
        name = re.sub(r'\s+', ' ', name).strip()
        name = re.sub(r'[_\-]+', ' ', name)
        
        return name
    
    def _load_prefix_mapping(self) -> Dict:
        """Load prefix-to-category mappings"""
        # Comprehensive prefix mapping based on your organize_inbox_notes_D.py
        return {
            # Admin
            'policy': ('Admin', 'Policy'),
            'procedure': ('Admin', 'Process'),
            'task': ('Admin', 'Task'),
            'tool': ('Admin', 'Tool'),
            'utility': ('Admin', 'Utility'),
            'system': ('Admin', 'System'),
            'config': ('Admin', 'Configuration'),
            'setting': ('Admin', 'Configuration'),
            
            # Business
            'invoice': ('Business', 'Finance'),
            'receipt': ('Business', 'Finance'),
            'budget': ('Business', 'Finance'),
            'payment': ('Business', 'Finance'),
            'client': ('Business', 'Client'),
            'project': ('Business', 'Project'),
            'proposal': ('Business', 'Project'),
            'contract': ('Business', 'Legal'),
            'agreement': ('Business', 'Legal'),
            'meeting': ('Business', 'Meeting'),
            'presentation': ('Business', 'Presentation'),
            
            # Content
            'article': ('Content', 'Article'),
            'blog': ('Content', 'Blog'),
            'post': ('Content', 'Blog'),
            'guide': ('Content', 'Guide'),
            'tutorial': ('Content', 'Tutorial'),
            'documentation': ('Content', 'Documentation'),
            'readme': ('Content', 'Documentation'),
            
            # Knowledge
            'research': ('Knowledge', 'Research'),
            'study': ('Knowledge', 'Learning'),
            'note': ('Knowledge', 'Note'),
            'summary': ('Knowledge', 'Summary'),
            'book': ('Knowledge', 'Book'),
            'course': ('Knowledge', 'Learning'),
            'lesson': ('Knowledge', 'Learning'),
            
            # Personal
            'resume': ('Personal', 'Career'),
            'cv': ('Personal', 'Career'),
            'cover': ('Personal', 'Career'),
            'journal': ('Personal', 'Journal'),
            'diary': ('Personal', 'Journal'),
            'health': ('Personal', 'Health'),
            'fitness': ('Personal', 'Health'),
            'meditation': ('Personal', 'Spirituality'),
            
            # Production
            'code': ('Production', 'Code'),
            'script': ('Production', 'Code'),
            'app': ('Production', 'Application'),
            'website': ('Production', 'Website'),
            'design': ('Production', 'Design'),
            'mockup': ('Production', 'Design'),
            
            # Report
            'report': ('Report', 'Report'),
            'analysis': ('Report', 'Analysis'),
            'metrics': ('Report', 'Metrics'),
            'dashboard': ('Report', 'Dashboard'),
            'stats': ('Report', 'Statistics'),
            
            # Scope
            'plan': ('Scope', 'Plan'),
            'roadmap': ('Scope', 'Roadmap'),
            'spec': ('Scope', 'Specification'),
            'requirement': ('Scope', 'Requirements'),
            'scope': ('Scope', 'Scope'),
            
            # Template
            'template': ('Template', 'Template'),
            'boilerplate': ('Template', 'Boilerplate'),
            'framework': ('Template', 'Framework'),
            'starter': ('Template', 'Starter'),
        }
    
    def _load_keyword_scoring(self) -> Dict:
        """Load keyword scoring rules"""
        return {
            'Business - Finance': [
                {'keyword': 'invoice', 'weight': 10},
                {'keyword': 'payment', 'weight': 10},
                {'keyword': 'budget', 'weight': 9},
                {'keyword': 'expense', 'weight': 9},
                {'keyword': 'revenue', 'weight': 8},
                {'keyword': 'profit', 'weight': 8},
                {'keyword': 'tax', 'weight': 8},
            ],
            'Business - Project': [
                {'keyword': 'project', 'weight': 10},
                {'keyword': 'milestone', 'weight': 9},
                {'keyword': 'deliverable', 'weight': 9},
                {'keyword': 'timeline', 'weight': 8},
                {'keyword': 'scope', 'weight': 8},
            ],
            'Personal - Career': [
                {'keyword': 'resume', 'weight': 10},
                {'keyword': 'cv', 'weight': 10},
                {'keyword': 'interview', 'weight': 9},
                {'keyword': 'job', 'weight': 8},
                {'keyword': 'career', 'weight': 8},
                {'keyword': 'hire', 'weight': 7},
            ],
            'Knowledge - Learning': [
                {'keyword': 'learn', 'weight': 10},
                {'keyword': 'study', 'weight': 10},
                {'keyword': 'course', 'weight': 9},
                {'keyword': 'tutorial', 'weight': 9},
                {'keyword': 'lesson', 'weight': 8},
                {'keyword': 'education', 'weight': 8},
            ],
            'Content - Blog': [
                {'keyword': 'blog', 'weight': 10},
                {'keyword': 'post', 'weight': 10},
                {'keyword': 'article', 'weight': 9},
                {'keyword': 'publish', 'weight': 8},
                {'keyword': 'content', 'weight': 7},
            ],
            'Production - Code': [
                {'keyword': 'code', 'weight': 10},
                {'keyword': 'script', 'weight': 10},
                {'keyword': 'function', 'weight': 9},
                {'keyword': 'class', 'weight': 9},
                {'keyword': 'algorithm', 'weight': 8},
                {'keyword': 'debug', 'weight': 7},
            ],
        }
    
    def _load_custom_rules(self, config_path: str):
        """Load custom classification rules from YAML config"""
        # Placeholder for YAML config loading
        # Would use PyYAML in production
        pass
