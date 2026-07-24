"""AutoMerger Pro - An intelligent file merging application with advanced classification and automation"""

from .classifier import IntelligentClassifier
from .filters import FileFilter
from .merger import EnhancedMerger
from .workflows import AutomationWorkflow
from .main_app import AutoMergerProApp
from . import utils

__version__ = "2.0.0"
__author__ = "Your Name"

__all__ = [
    'IntelligentClassifier',
    'FileFilter',
    'EnhancedMerger',
    'AutomationWorkflow',
    'AutoMergerProApp',
    'utils'
]