"""
utils.py - Utility Functions
Common helper functions and tools used across the application
"""

import os
import re
import json
import yaml
import hashlib
import logging
from datetime import datetime
from typing import Dict, List, Union, Optional, Any
from pathlib import Path


# === File System Utilities ===

def ensure_dir(path: str) -> str:
    """Ensure directory exists and return its absolute path"""
    abs_path = os.path.abspath(path)
    os.makedirs(abs_path, exist_ok=True)
    return abs_path

def get_file_hash(file_path: str, algorithm: str = 'sha256') -> str:
    """Calculate file hash using specified algorithm"""
    hash_func = getattr(hashlib, algorithm)()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            hash_func.update(chunk)
    return hash_func.hexdigest()

def find_files(
    root_dir: str,
    patterns: Optional[List[str]] = None,
    exclude_patterns: Optional[List[str]] = None,
    recursive: bool = True
) -> List[str]:
    """Find files matching patterns and not matching exclude patterns"""
    found_files = []
    patterns = patterns or ['*']
    exclude_patterns = exclude_patterns or []
    
    import fnmatch
    
    for root, _, files in os.walk(root_dir):
        if not recursive and root != root_dir:
            continue
        
        for file in files:
            file_path = os.path.join(root, file)
            
            # Check include patterns
            if not any(fnmatch.fnmatch(file, p) for p in patterns):
                continue
            
            # Check exclude patterns
            if any(fnmatch.fnmatch(file, p) for p in exclude_patterns):
                continue
            
            found_files.append(file_path)
    
    return found_files


# === Text Processing Utilities ===

def extract_date_from_text(text: str) -> Optional[datetime]:
    """Extract date from text using multiple formats"""
    date_patterns = [
        (r'\d{4}-\d{2}-\d{2}', '%Y-%m-%d'),
        (r'\d{2}/\d{2}/\d{4}', '%m/%d/%Y'),
        (r'\d{8}', '%Y%m%d'),
        (r'\d{2}-[A-Za-z]{3}-\d{4}', '%d-%b-%Y'),
    ]
    
    for pattern, date_format in date_patterns:
        if match := re.search(pattern, text):
            try:
                return datetime.strptime(match.group(), date_format)
            except ValueError:
                continue
    
    return None

def clean_filename(filename: str) -> str:
    """Clean filename of invalid characters"""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    
    # Replace spaces and other characters
    filename = re.sub(r'[\s]+', '_', filename)
    filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
    
    # Ensure it's not too long
    name, ext = os.path.splitext(filename)
    if len(filename) > 255:
        return name[:255-len(ext)] + ext
    
    return filename

def extract_keywords(text: str, min_length: int = 3) -> List[str]:
    """Extract potential keywords from text"""
    # Remove special characters and convert to lowercase
    clean_text = re.sub(r'[^\w\s]', ' ', text.lower())
    
    # Split into words
    words = clean_text.split()
    
    # Filter words
    keywords = set(word for word in words if len(word) >= min_length)
    
    return sorted(list(keywords))


# === Configuration Management ===

def load_config(path: str) -> Dict:
    """Load configuration from JSON or YAML file"""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Config file not found: {path}")
    
    ext = os.path.splitext(path)[1].lower()
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            if ext == '.json':
                return json.load(f)
            elif ext in ['.yaml', '.yml']:
                return yaml.safe_load(f)
            else:
                raise ValueError(f"Unsupported config format: {ext}")
    except Exception as e:
        raise ValueError(f"Failed to load config: {e}")

def save_config(config: Dict, path: str) -> None:
    """Save configuration to JSON or YAML file"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    ext = os.path.splitext(path)[1].lower()
    
    try:
        with open(path, 'w', encoding='utf-8') as f:
            if ext == '.json':
                json.dump(config, f, indent=2)
            elif ext in ['.yaml', '.yml']:
                yaml.dump(config, f, default_flow_style=False)
            else:
                raise ValueError(f"Unsupported config format: {ext}")
    except Exception as e:
        raise ValueError(f"Failed to save config: {e}")


# === Logging Utilities ===

def setup_logging(
    log_file: Optional[str] = None,
    level: str = 'INFO',
    format_str: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
) -> logging.Logger:
    """Set up logging configuration"""
    numeric_level = getattr(logging, level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {level}')
    
    logging.basicConfig(
        level=numeric_level,
        format=format_str,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_file) if log_file else logging.NullHandler()
        ]
    )
    
    return logging.getLogger(__name__)


# === String Utilities ===

def truncate_string(text: str, max_length: int = 80, suffix: str = '...') -> str:
    """Truncate string to max length with suffix"""
    if len(text) <= max_length:
        return text
    return text[:max_length-len(suffix)] + suffix

def generate_summary(text: str, max_words: int = 50) -> str:
    """Generate a summary of the text"""
    words = text.split()
    if len(words) <= max_words:
        return text
    
    summary = ' '.join(words[:max_words])
    if not summary.endswith('.'):
        summary += '...'
    
    return summary


# === Time Utilities ===

def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable string"""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} hours"

def parse_duration(duration_str: str) -> int:
    """Parse duration string to seconds"""
    units = {
        's': 1,
        'm': 60,
        'h': 3600,
        'd': 86400,
        'w': 604800
    }
    
    match = re.match(r'^(\d+)([smhdw])$', duration_str.lower())
    if not match:
        raise ValueError(f"Invalid duration format: {duration_str}")
    
    value, unit = match.groups()
    return int(value) * units[unit]


# === Data Processing Utilities ===

def merge_dicts(dict1: Dict, dict2: Dict, merge_lists: bool = False) -> Dict:
    """Deep merge two dictionaries"""
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result:
            if isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = merge_dicts(result[key], value, merge_lists)
            elif merge_lists and isinstance(result[key], list) and isinstance(value, list):
                result[key] = list(set(result[key] + value))
            else:
                result[key] = value
        else:
            result[key] = value
    
    return result

def flatten_dict(d: Dict, separator: str = '.', prefix: str = '') -> Dict:
    """Flatten nested dictionary with custom separator"""
    items = []
    for k, v in d.items():
        new_key = f"{prefix}{separator}{k}" if prefix else k
        
        if isinstance(v, dict):
            items.extend(flatten_dict(v, separator, new_key).items())
        else:
            items.append((new_key, v))
    
    return dict(items)


# === Validation Utilities ===

def validate_file_type(file_path: str, allowed_types: List[str]) -> bool:
    """Validate file type based on extension"""
    ext = os.path.splitext(file_path)[1].lower()
    return ext in [t.lower() if t.startswith('.') else f'.{t.lower()}' for t in allowed_types]

def is_valid_date_string(date_str: str, formats: Optional[List[str]] = None) -> bool:
    """Check if string is a valid date in any of the given formats"""
    formats = formats or ['%Y-%m-%d', '%Y%m%d', '%d/%m/%Y', '%m/%d/%Y']
    
    for fmt in formats:
        try:
            datetime.strptime(date_str, fmt)
            return True
        except ValueError:
            continue
    
    return False