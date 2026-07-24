# AutoMerger Pro User Guide

## Overview

AutoMerger Pro is a sophisticated file merging application that helps you organize and combine files intelligently. This guide covers all the features and how to use them effectively.

## Main Features

### 1. Intelligent Classification

The application automatically classifies files based on:
- Content analysis
- File naming patterns
- Metadata
- User-defined rules

### 2. Merge Strategies

Available merge strategies:
- Prefix-based grouping
- Content tag matching
- Date stamp grouping
- Custom regex patterns

### 3. Advanced Filtering

Filter files by:
- File type
- Content patterns
- Date ranges
- Custom criteria

### 4. Automation Workflows

Set up automated tasks for:
- Regular backups
- Documentation merging
- Code consolidation
- Data synchronization

## Using the Application

1. **Starting the Application**
   - Launch using `run_merger.bat`
   - Or run `python -m src.main_app`

2. **Basic Operation**
   - Select source directory
   - Choose output location
   - Pick merge strategy
   - Configure options
   - Start merge process

3. **Advanced Features**
   - Custom regex patterns
   - Content tag definitions
   - Filter configurations
   - Workflow scheduling

4. **Configuration Files**
   - Edit YAML files in `config/` directory
   - Modify JSON mappings in `data/` directory

## Troubleshooting

Common issues and solutions:
1. File access errors
   - Check permissions
   - Verify file isn't locked
2. Merge conflicts
   - Review merge strategy
   - Check file compatibility
3. Scheduling issues
   - Verify admin privileges
   - Check Python environment

## Support

For additional help:
- Check documentation in `docs/`
- Review configuration examples
- Contact support team