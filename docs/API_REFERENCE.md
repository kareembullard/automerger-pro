# AutoMerger Pro API Reference

## Core Classes

### UniversalMergerApp

Main application class that provides the GUI interface.

```python
class UniversalMergerApp(tk.Tk):
    def __init__(self)
    def run()
    def configure_app(config_dict)
```

### FileClassifier

Handles intelligent file classification.

```python
class FileClassifier:
    def __init__(self, rules_file)
    def classify_file(file_path)
    def get_confidence_score(file_path)
    def update_rules(new_rules)
```

### TextFileMerger

Core merging functionality.

```python
class TextFileMerger:
    def __init__(self, config)
    def run()
    def add_merge_strategy(strategy)
    def validate_merge(merged_content)
```

### FileFilter

Advanced filtering system.

```python
class FileFilter:
    def __init__(self, filter_config)
    def apply_filters(file_list)
    def add_filter(filter_func)
    def remove_filter(filter_name)
```

### AutomationWorkflow

Handles automated tasks and scheduling.

```python
class AutomationWorkflow:
    def __init__(self, schedule_config)
    def schedule_task(task_config)
    def run_workflow(workflow_name)
    def monitor_status()
```

## Configuration

### Classification Rules

```yaml
content_patterns:
  pattern: str
  extensions: List[str]
  score: float

filename_patterns:
  pattern: str
  type: str
  format: str
```

### Merge Presets

```yaml
preset:
  name: str
  description: str
  file_types: List[str]
  header_template: str
  separator: str
```

### Workflow Schedules

```yaml
schedule:
  name: str
  schedule: str  # cron format
  source_dir: str
  output_dir: str
  preset: str
```

## Utility Functions

### File Operations

```python
def get_file_metadata(file_path: str) -> dict
def validate_file_type(file_path: str, allowed_types: List[str]) -> bool
def create_backup(file_path: str) -> str
```

### Content Processing

```python
def extract_content_tags(content: str) -> List[str]
def analyze_content_structure(content: str) -> dict
def merge_contents(contents: List[str], separator: str) -> str
```

### Configuration Management

```python
def load_config(config_path: str) -> dict
def validate_config(config: dict, schema: dict) -> bool
def update_config(config_path: str, updates: dict) -> None
```