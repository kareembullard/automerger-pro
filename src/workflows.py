"""
workflows.py - Automation Workflows Manager
Handles scheduled tasks and automated file processing
"""

import os
import time
import schedule
import logging
from datetime import datetime
from typing import Dict, List, Optional, Callable
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from .merger import EnhancedMerger
from .classifier import IntelligentClassifier


class AutomationWorkflow:
    """
    Manages automated workflows and scheduled tasks
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.observer = Observer()
        self.handlers = {}
        self.scheduled_tasks = {}
        self.classifier = IntelligentClassifier()
        
        # Set up logging
        self._setup_logging()
    
    def _setup_logging(self):
        """Configure logging for workflow operations"""
        log_config = self.config.get('logging', {})
        log_file = log_config.get('file', 'workflow_logs.txt')
        log_level = getattr(logging, log_config.get('level', 'INFO'))
        
        logging.basicConfig(
            filename=log_file,
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('AutomationWorkflow')
    
    def _load_config(self, config_path: Optional[str]) -> Dict:
        """Load workflow configuration"""
        if not config_path or not os.path.exists(config_path):
            return {
                'workflows': {},
                'logging': {
                    'level': 'INFO',
                    'file': 'workflow_logs.txt'
                },
                'notification': {
                    'enabled': False,
                    'email': None,
                    'slack_webhook': None
                }
            }
        
        import yaml
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def add_watch_folder(self, folder_path: str, handler: Optional[FileSystemEventHandler] = None) -> None:
        """Add a folder to watch for changes"""
        if not os.path.exists(folder_path):
            self.logger.error(f"Watch folder does not exist: {folder_path}")
            return
        
        if not handler:
            handler = self.create_default_handler(folder_path)
        
        self.observer.schedule(handler, folder_path, recursive=True)
        self.handlers[folder_path] = handler
        self.logger.info(f"Added watch folder: {folder_path}")
    
    def create_default_handler(self, source_path: str) -> FileSystemEventHandler:
        """Create a default event handler for file system events"""
        class DefaultHandler(FileSystemEventHandler):
            def __init__(self, workflow, source):
                self.workflow = workflow
                self.source = source
                self.processing = False
            
            def on_created(self, event):
                if event.is_directory:
                    return
                
                if self.processing:
                    return
                
                self.processing = True
                try:
                    self.workflow.logger.info(f"New file detected: {event.src_path}")
                    self.workflow.process_new_file(event.src_path, self.source)
                finally:
                    self.processing = False
        
        return DefaultHandler(self, source_path)
    
    def process_new_file(self, file_path: str, source_path: str) -> None:
        """Process a newly detected file"""
        try:
            # Wait briefly to ensure file is completely written
            time.sleep(1)
            
            # Classify file
            category, subcategory, confidence, _ = self.classifier.classify_file(file_path)
            
            if confidence >= 0.6:  # Configurable threshold
                # Determine target location
                relative_path = os.path.relpath(file_path, source_path)
                target_dir = os.path.join(source_path, category, subcategory)
                target_path = os.path.join(target_dir, relative_path)
                
                # Create target directory if needed
                os.makedirs(os.path.dirname(target_path), exist_ok=True)
                
                # Move file
                if not os.path.exists(target_path):
                    os.rename(file_path, target_path)
                    self.logger.info(f"Moved {file_path} to {target_path}")
                else:
                    self.logger.warning(f"Target already exists: {target_path}")
            else:
                self.logger.info(f"Low confidence classification for: {file_path}")
        
        except Exception as e:
            self.logger.error(f"Error processing {file_path}: {e}")
    
    def schedule_task(self, name: str, task_func: Callable, schedule_str: str) -> None:
        """Schedule a recurring task"""
        try:
            # Parse schedule string (e.g., "every day at 10:00")
            parts = schedule_str.lower().split()
            
            if 'every' not in parts:
                raise ValueError("Schedule must start with 'every'")
            
            schedule_obj = schedule.every()
            
            if 'minute' in parts or 'minutes' in parts:
                if parts[1].isdigit():
                    schedule_obj = schedule.every(int(parts[1])).minutes
                else:
                    schedule_obj = schedule.every().minute
            
            elif 'hour' in parts or 'hours' in parts:
                if parts[1].isdigit():
                    schedule_obj = schedule.every(int(parts[1])).hours
                else:
                    schedule_obj = schedule.every().hour
            
            elif 'day' in parts:
                schedule_obj = schedule.every().day
                if 'at' in parts:
                    time_idx = parts.index('at') + 1
                    if time_idx < len(parts):
                        schedule_obj = schedule_obj.at(parts[time_idx])
            
            elif 'week' in parts:
                schedule_obj = schedule.every().week
                for day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
                    if day in parts:
                        schedule_obj = getattr(schedule_obj, day)()
                        break
            
            # Register task
            job = schedule_obj.do(task_func)
            self.scheduled_tasks[name] = job
            self.logger.info(f"Scheduled task: {name} - {schedule_str}")
            
        except Exception as e:
            self.logger.error(f"Failed to schedule task {name}: {e}")
    
    def create_merge_task(self, task_config: Dict) -> Callable:
        """Create a merge operation task"""
        def merge_task():
            try:
                merger = EnhancedMerger({
                    'source_dir': task_config['source_dir'],
                    'output_dir': task_config['output_dir'],
                    'strategy': task_config.get('strategy', 'intelligent_classification'),
                    'file_types': task_config.get('file_types', ['.md', '.txt']),
                    'recursive': task_config.get('recursive', True)
                })
                
                results = merger.run()
                self.logger.info(
                    f"Merge task completed - Files: {results['total_files']}, "
                    f"Groups: {len(results['groups'])}"
                )
                
                # Cleanup if configured
                if task_config.get('cleanup_after', False):
                    self._cleanup_merged_files(results['groups'])
                
                # Send notification if configured
                if self.config['notification']['enabled']:
                    self._send_notification(
                        f"Merge task completed successfully\n"
                        f"Files processed: {results['total_files']}\n"
                        f"Output files: {len(results['output_files'])}"
                    )
                
            except Exception as e:
                self.logger.error(f"Merge task failed: {e}")
                if self.config['notification']['enabled']:
                    self._send_notification(f"Merge task failed: {e}", error=True)
        
        return merge_task
    
    def _cleanup_merged_files(self, groups: Dict[str, List[str]]) -> None:
        """Clean up source files after successful merge"""
        try:
            for group_files in groups.values():
                for file_path in group_files:
                    try:
                        os.remove(file_path)
                        self.logger.debug(f"Cleaned up: {file_path}")
                    except Exception as e:
                        self.logger.warning(f"Failed to clean up {file_path}: {e}")
        except Exception as e:
            self.logger.error(f"Cleanup operation failed: {e}")
    
    def _send_notification(self, message: str, error: bool = False) -> None:
        """Send notification through configured channels"""
        notification_config = self.config['notification']
        
        # Email notification
        if notification_config.get('email'):
            try:
                # Implement email sending logic
                pass
            except Exception as e:
                self.logger.error(f"Failed to send email notification: {e}")
        
        # Slack notification
        if notification_config.get('slack_webhook'):
            try:
                import requests
                webhook_url = notification_config['slack_webhook']
                color = "#ff0000" if error else "#36a64f"
                
                payload = {
                    "attachments": [{
                        "color": color,
                        "title": "AutoMerger Workflow Notification",
                        "text": message,
                        "footer": f"AutoMerger Pro • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                    }]
                }
                
                response = requests.post(webhook_url, json=payload)
                if response.status_code != 200:
                    raise ValueError(f"Slack API returned {response.status_code}")
                
            except Exception as e:
                self.logger.error(f"Failed to send Slack notification: {e}")
    
    def start(self) -> None:
        """Start watching folders and running scheduled tasks"""
        try:
            if self.handlers:
                self.observer.start()
                self.logger.info("Started file system observer")
            
            while True:
                schedule.run_pending()
                time.sleep(1)
                
        except KeyboardInterrupt:
            self.logger.info("Stopping workflow manager...")
            self.observer.stop()
            self.observer.join()
        
        except Exception as e:
            self.logger.error(f"Workflow manager error: {e}")
            self.observer.stop()
            self.observer.join()
            raise


# === Example Usage ===
"""
workflow = AutomationWorkflow('config/workflow_schedules.yaml')

# Add watch folder
workflow.add_watch_folder('path/to/inbox')

# Schedule daily merge
merge_config = {
    'source_dir': 'path/to/documents',
    'output_dir': 'path/to/output',
    'strategy': 'intelligent_classification',
    'cleanup_after': True
}
merge_task = workflow.create_merge_task(merge_config)
workflow.schedule_task('daily_merge', merge_task, 'every day at 23:00')

# Start automation
workflow.start()
"""