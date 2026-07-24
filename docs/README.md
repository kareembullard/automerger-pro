# AutoMerger Pro v2.0

An intelligent file merging application with advanced classification and automation capabilities.

## Features

- Intelligent file classification engine
- Multiple merging strategies
- Automated workflows
- Advanced filtering system
- Customizable merge presets
- Scheduled tasks support
- Rich GUI interface

## Installation

1. Ensure you have Python 3.8 or higher installed
2. Clone this repository
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

1. Run the application:
   ```bash
   python -m src.main_app
   ```
   
   Or use the provided batch script:
   ```bash
   scripts\run_merger.bat
   ```

2. Select source directory containing files to merge
3. Choose output directory
4. Select merge strategy and options
5. Click "Start Merging"

## Configuration

- `config/classification_rules.yaml`: Define file classification rules
- `config/merge_presets.yaml`: Configure merge presets for different file types
- `config/workflow_schedules.yaml`: Set up automated workflow schedules

## Automated Tasks

To set up automated tasks:

1. Run PowerShell as Administrator
2. Execute the task scheduler script:
   ```powershell
   scripts\schedule_tasks.ps1
   ```

## License

MIT License