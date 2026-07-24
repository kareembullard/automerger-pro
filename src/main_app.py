"""
main_app.py - Main GUI Application for AutoMerger Pro
Complete interface with tabbed layout and all features
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import json
import os
from datetime import datetime

from src.classifier import IntelligentClassifier
from src.merger import EnhancedMerger


class AutoMergerProApp(tk.Tk):
    """
    Main application window with comprehensive features
    """
    
    # Preset templates for quick start
    PRESET_TEMPLATES = {
        "PARA Method": {
            "strategy": "para_smart_merge",
            "tags": "#project, #area, #resource, #archive",
            "file_types": ".md, .txt"
        },
        "Business Categories": {
            "strategy": "intelligent_classification",
            "tags": "#business, #marketing, #sales, #client",
            "file_types": ".md, .txt"
        },
        "Work Packages": {
            "strategy": "work_package_consolidation",
            "tags": "",
            "file_types": ".md, .txt"
        },
        "Status Workflow": {
            "strategy": "status_workflow_snapshot",
            "tags": "#active, #urgent, #next, #backlog",
            "file_types": ".md, .txt"
        },
        "Timeline Reconstruction": {
            "strategy": "timeline_reconstruction",
            "tags": "",
            "file_types": ".md, .txt, .log"
        },
        "Simple File Prefix": {
            "strategy": "filename_prefix",
            "tags": "",
            "file_types": ".md, .txt"
        },
        "Content Tags": {
            "strategy": "content_tag",
            "tags": "#important, #review, #draft, #final",
            "file_types": ".md, .txt"
        },
        "Date Based": {
            "strategy": "date_stamp",
            "tags": "",
            "file_types": ".md, .txt"
        },
        "Custom Regex": {
            "strategy": "custom_regex",
            "pattern": r"^(.+?)_.*\\.(md|txt)$",
            "file_types": ".md, .txt"
        },
        "File Size Groups": {
            "strategy": "file_size",
            "tags": "",
            "file_types": ".md, .txt"
        },
        "Extension Based": {
            "strategy": "file_extension",
            "tags": "",
            "file_types": ".md, .txt, .log, .json"
        },
        "Directory Structure": {
            "strategy": "directory_structure",
            "tags": "",
            "file_types": ".md, .txt"
        },
        "Keyword Analysis": {
            "strategy": "keyword_density",
            "tags": "project, meeting, report, notes",
            "file_types": ".md, .txt"
        }
    }
    
    # Common regex patterns
    REGEX_PATTERNS = {
        "Tool/System/Utility": r'^(Tool|System|Utility) - .+\.(md|txt)$',
        "Date YYYYMMDD": r'^.+?(\d{8})\..*$',
        "Date YYYY-MM-DD": r'^.+?(\d{4}-\d{2}-\d{2})\..*$',
        "Work Package": r'^.+?(WP\d{2}).*\.(md|txt)$',
        "Version Numbers": r'^.+?v?(\d+\.\d+).*\.(md|txt)$',
        "Category:Subcategory:Name": r'^([^:]+):([^:]+):(.+)\.(md|txt)$',
    }
    
    def __init__(self):
        super().__init__()
        self.title("AutoMerger Pro v4.0 - Knowledge Curator Edition")
        self.geometry("1100x800")
        self.resizable(True, True)
        
        # Initialize classifier
        self.classifier = None
        
        # Configure styles
        self._configure_styles()
        
        # Initialize variables
        self._init_variables()
        
        # Build interface
        self._build_interface()
        
        # Bind events
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _configure_styles(self):
        """Configure ttk styles for professional look"""
        style = ttk.Style(self)
        
        # Try modern theme
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        
        # Custom styles
        style.configure("TButton", padding=8, relief="flat")
        style.configure("Header.TLabel", font=('Arial', 11, 'bold'))
        style.configure("TNotebook", padding=5)
        style.configure("TLabelframe", padding=10)
        style.configure("TLabelframe.Label", font=('Arial', 10, 'bold'))
    
    def _init_variables(self):
        """Initialize all tkinter variables"""
        # Basic settings
        self.source_dir = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.strategy = tk.StringVar(value="intelligent_classification")
        self.file_types = tk.StringVar(value=".md, .txt")
        
        # Strategy options
        self.tags = tk.StringVar()
        self.pattern = tk.StringVar()
        self.group_index = tk.IntVar(value=1)
        
        # Output options
        self.output_format = tk.StringVar(value="md")
        
        # Filters
        self.exclude_pattern = tk.StringVar()
        self.min_file_size = tk.IntVar(value=0)
        self.max_file_size = tk.IntVar(value=10000)
        self.recursive_search = tk.BooleanVar(value=True)
        self.case_sensitive = tk.BooleanVar(value=False)
        
        # Classification options
        self.use_content_analysis = tk.BooleanVar(value=False)
        self.min_confidence = tk.DoubleVar(value=0.6)
        
        # Presets
        self.preset_choice = tk.StringVar(value="-- Select Preset --")
        
        # Inbox organizer
        self.inbox_dir = tk.StringVar()
        self.auto_rename = tk.BooleanVar(value=False)
    
    def _build_interface(self):
        """Build the complete interface"""
        # Menu bar
        self._create_menu_bar()
        
        # Main container
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create tabs
        self._create_merge_tab()
        self._create_organizer_tab()
        self._create_preview_tab()
        self._create_settings_tab()
        
        # Bottom status and action bar
        self._create_action_bar(main_frame)
    
    def _create_menu_bar(self):
        """Create application menu bar"""
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Configuration", command=self._reset_config)
        file_menu.add_command(label="Open Configuration...", command=self._load_config)
        file_menu.add_command(label="Save Configuration...", command=self._save_config)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_closing)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Batch Process", command=self._batch_process)
        tools_menu.add_command(label="Export Report", command=self._export_report)
        tools_menu.add_command(label="View Logs", command=self._view_logs)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation", command=self._show_docs)
        help_menu.add_command(label="About", command=self._show_about)
    
    def _create_merge_tab(self):
        """Create the main merge configuration tab"""
        merge_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(merge_frame, text="📂 Merge Files")
        
        # Preset selector at top
        preset_frame = ttk.LabelFrame(merge_frame, text="Quick Start", padding="10")
        preset_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(preset_frame, text="Template:").pack(side=tk.LEFT, padx=5)
        preset_combo = ttk.Combobox(
            preset_frame,
            textvariable=self.preset_choice,
            values=["-- Select Preset --"] + list(self.PRESET_TEMPLATES.keys()),
            state='readonly',
            width=30
        )
        preset_combo.pack(side=tk.LEFT, padx=5)
        preset_combo.bind('<<ComboboxSelected>>', self._apply_preset)
        
        ttk.Button(preset_frame, text="Apply", command=self._apply_preset).pack(side=tk.LEFT, padx=5)
        
        # Directory selection
        dir_frame = ttk.LabelFrame(merge_frame, text="1. Select Directories", padding="10")
        dir_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(dir_frame, text="Source Directory:").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(dir_frame, textvariable=self.source_dir, width=70).grid(row=1, column=0, sticky="ew", padx=(0, 5))
        ttk.Button(dir_frame, text="Browse...", command=self._browse_source).grid(row=1, column=1)
        
        ttk.Label(dir_frame, text="Output Directory:").grid(row=2, column=0, sticky="w", pady=(10, 2))
        ttk.Entry(dir_frame, textvariable=self.output_dir, width=70).grid(row=3, column=0, sticky="ew", padx=(0, 5))
        ttk.Button(dir_frame, text="Browse...", command=self._browse_output).grid(row=3, column=1)
        
        dir_frame.columnconfigure(0, weight=1)
        
        # Strategy selection
        strat_frame = ttk.LabelFrame(merge_frame, text="2. Select Strategy", padding="10")
        strat_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(strat_frame, text="File Types:").pack(anchor='w')
        ttk.Entry(strat_frame, textvariable=self.file_types, width=70).pack(fill=tk.X, pady=(0, 5))
        
        # Output format
        format_frame = ttk.Frame(strat_frame)
        format_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(format_frame, text="Output Format:").pack(side=tk.LEFT, padx=(0, 10))
        for fmt in ['txt', 'md', 'html']:
            ttk.Radiobutton(format_frame, text=fmt.upper(), variable=self.output_format, value=fmt).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(strat_frame, text="Merge Strategy:").pack(anchor='w', pady=(5, 0))
        
        strategies = [
            ("intelligent_classification", "🤖 Intelligent Classification (AI-powered)"),
            ("para_smart_merge", "📋 PARA Method (Projects/Areas/Resources/Archives)"),
            ("work_package_consolidation", "📦 Work Package Consolidation (WP01, WP02...)"),
            ("status_workflow_snapshot", "⚡ Status Workflow (#active, #urgent...)"),
            ("timeline_reconstruction", "📅 Timeline Reconstruction (Chronological)"),
            ("content_tag", "🏷️ Content Tags (#tag matching)"),
            ("filename_prefix", "📝 Filename Prefix (Category - Name)"),
            ("date_stamp", "📆 Date Stamp (YYYYMMDD)"),
            ("custom_regex", "🔧 Custom Regex Pattern"),
            ("file_size", "📊 File Size Ranges"),
            ("file_extension", "📄 File Extension"),
            ("directory_structure", "📁 Directory Structure"),
            ("keyword_density", "🔍 Keyword Density"),
        ]
        
        for value, text in strategies:
            ttk.Radiobutton(
                strat_frame,
                text=text,
                variable=self.strategy,
                value=value,
                command=self._toggle_strategy_options
            ).pack(anchor='w', pady=1)
        
        # Strategy-specific options
        self._create_strategy_options(merge_frame)
    
    def _create_strategy_options(self, parent):
        """Create dynamic strategy options panel"""
        self.options_frame = ttk.LabelFrame(parent, text="3. Strategy Options", padding="10")
        self.options_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Tags (for content_tag, keyword_density, status)
        self.tags_label = ttk.Label(self.options_frame, text="Tags (comma-separated):")
        self.tags_entry = ttk.Entry(self.options_frame, textvariable=self.tags, width=70)
        
        # Regex pattern
        regex_frame = ttk.Frame(self.options_frame)
        self.pattern_label = ttk.Label(regex_frame, text="Regex Pattern:")
        self.pattern_entry = ttk.Entry(regex_frame, textvariable=self.pattern, width=45)
        self.pattern_combo = ttk.Combobox(
            regex_frame,
            values=list(self.REGEX_PATTERNS.keys()),
            state='readonly',
            width=25
        )
        self.pattern_combo.bind('<<ComboboxSelected>>', self._apply_regex_pattern)
        
        # Group index
        self.group_index_label = ttk.Label(self.options_frame, text="Capture Group Index:")
        self.group_index_entry = ttk.Entry(self.options_frame, textvariable=self.group_index, width=10)
        
        # Classification confidence
        self.confidence_label = ttk.Label(self.options_frame, text="Minimum Confidence:")
        self.confidence_scale = ttk.Scale(
            self.options_frame,
            from_=0,
            to=1,
            variable=self.min_confidence,
            orient=tk.HORIZONTAL
        )
        self.confidence_value_label = ttk.Label(self.options_frame, text="60%")
        self.min_confidence.trace('w', self._update_confidence_label)
        
        # Content analysis checkbox
        self.content_analysis_check = ttk.Checkbutton(
            self.options_frame,
            text="Use content analysis (slower but more accurate)",
            variable=self.use_content_analysis
        )
        
        # Initially hide all
        self._toggle_strategy_options()
    
    def _create_organizer_tab(self):
        """Create inbox organizer tab"""
        org_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(org_frame, text="📥 Inbox Organizer")
        
        # Inbox selection
        inbox_select_frame = ttk.LabelFrame(org_frame, text="Inbox Folder", padding="10")
        inbox_select_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(inbox_select_frame, text="Inbox Directory:").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(inbox_select_frame, textvariable=self.inbox_dir, width=70).grid(row=1, column=0, sticky="ew", padx=(0, 5))
        ttk.Button(inbox_select_frame, text="Browse...", command=self._browse_inbox).grid(row=1, column=1)
        inbox_select_frame.columnconfigure(0, weight=1)
        
        # Classification options
        class_options_frame = ttk.LabelFrame(org_frame, text="Classification Options", padding="10")
        class_options_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Checkbutton(class_options_frame, text="Use prefix matching", variable=tk.BooleanVar(value=True)).pack(anchor='w')
        ttk.Checkbutton(class_options_frame, text="Use keyword scoring", variable=tk.BooleanVar(value=True)).pack(anchor='w')
        ttk.Checkbutton(class_options_frame, text="Analyze file content", variable=self.use_content_analysis).pack(anchor='w')
        ttk.Checkbutton(class_options_frame, text="Automatically rename files", variable=self.auto_rename).pack(anchor='w')
        
        # Classification preview
        preview_frame = ttk.LabelFrame(org_frame, text="Classification Preview", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Treeview for results
        columns = ('filename', 'category', 'subcategory', 'confidence', 'suggested_name')
        self.class_tree = ttk.Treeview(preview_frame, columns=columns, show='headings', height=15)
        
        self.class_tree.heading('filename', text='Current Filename')
        self.class_tree.heading('category', text='Category')
        self.class_tree.heading('subcategory', text='Subcategory')
        self.class_tree.heading('confidence', text='Confidence')
        self.class_tree.heading('suggested_name', text='Suggested Name')
        
        self.class_tree.column('filename', width=250)
        self.class_tree.column('category', width=120)
        self.class_tree.column('subcategory', width=120)
        self.class_tree.column('confidence', width=100)
        self.class_tree.column('suggested_name', width=300)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.class_tree.yview)
        self.class_tree.configure(yscrollcommand=scrollbar.set)
        
        self.class_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Action buttons
        action_frame = ttk.Frame(org_frame)
        action_frame.pack(fill=tk.X)
        
        ttk.Button(action_frame, text="🔍 Analyze Inbox", command=self._analyze_inbox).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="✏️ Apply Renames", command=self._apply_renames).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🔄 Organize & Merge", command=self._organize_and_merge).pack(side=tk.LEFT, padx=5)
    
    def _create_preview_tab(self):
        """Create preview and results tab"""
        preview_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(preview_frame, text="👁️ Preview & Results")
        
        # Preview text area
        text_frame = ttk.LabelFrame(preview_frame, text="File Preview", padding="10")
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.preview_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, height=25, width=100)
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        
        # Statistics
        stats_frame = ttk.LabelFrame(preview_frame, text="Statistics", padding="10")
        stats_frame.pack(fill=tk.X)
        
        self.stats_text = tk.Text(stats_frame, height=6, wrap=tk.WORD, relief=tk.FLAT, background='#f0f0f0')
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        self.stats_text.insert('1.0', "No preview generated yet. Configure settings and click 'Generate Preview'.")
        self.stats_text.config(state=tk.DISABLED)
        
        # Preview button
        ttk.Button(preview_frame, text="🔍 Generate Preview", command=self._generate_preview).pack(pady=5)
    
    def _create_settings_tab(self):
        """Create advanced settings tab"""
        settings_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(settings_frame, text="⚙️ Settings")
        
        # Filters
        filter_frame = ttk.LabelFrame(settings_frame, text="Advanced Filters", padding="10")
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="Exclude Pattern (regex):").pack(anchor='w')
        ttk.Entry(filter_frame, textvariable=self.exclude_pattern, width=70).pack(fill=tk.X, pady=(0, 10))
        
        size_frame = ttk.Frame(filter_frame)
        size_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(size_frame, text="File Size Range (KB):").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(size_frame, text="Min:").pack(side=tk.LEFT)
        ttk.Entry(size_frame, textvariable=self.min_file_size, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Label(size_frame, text="Max:").pack(side=tk.LEFT, padx=(10, 0))
        ttk.Entry(size_frame, textvariable=self.max_file_size, width=10).pack(side=tk.LEFT, padx=5)
        
        ttk.Checkbutton(filter_frame, text="Recursive search (include subdirectories)", variable=self.recursive_search).pack(anchor='w')
        ttk.Checkbutton(filter_frame, text="Case sensitive matching", variable=self.case_sensitive).pack(anchor='w')
    def _create_action_bar(self, parent):
        """Create bottom action bar with buttons and progress"""
        action_frame = ttk.Frame(parent, padding="10")
        action_frame.pack(fill=tk.X)
        
        # Left side buttons
        button_frame = ttk.Frame(action_frame)
        button_frame.pack(side=tk.LEFT)
        
        self.run_button = ttk.Button(
            button_frame,
            text="🚀 Start Merging",
            command=self._run_merge,
            style="Accent.TButton"
        )
        self.run_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="💾 Save Config", command=self._save_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="📂 Load Config", command=self._load_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔄 Reset", command=self._reset_config).pack(side=tk.LEFT, padx=5)
        
        # Right side progress
        self.progress = ttk.Progressbar(action_frame, mode='indeterminate', length=200)
        self.progress.pack(side=tk.RIGHT, padx=5)
        
        # Status label
        self.status_label = ttk.Label(action_frame, text="Ready", foreground="#666666")
        self.status_label.pack(side=tk.RIGHT, padx=10)
    
    # === Event Handlers ===
    
    def _browse_source(self):
        path = filedialog.askdirectory(title="Select Source Directory")
        if path:
            self.source_dir.set(path)
    
    def _browse_output(self):
        path = filedialog.askdirectory(title="Select Output Directory")
        if path:
            self.output_dir.set(path)
    
    def _browse_inbox(self):
        path = filedialog.askdirectory(title="Select Inbox Directory")
        if path:
            self.inbox_dir.set(path)
    
    def _apply_preset(self, event=None):
        preset_name = self.preset_choice.get()
        if preset_name in self.PRESET_TEMPLATES:
            preset = self.PRESET_TEMPLATES[preset_name]
            self.strategy.set(preset['strategy'])
            self.tags.set(preset['tags'])
            self.file_types.set(preset['file_types'])
            self._toggle_strategy_options()
            messagebox.showinfo("Preset Applied", f"'{preset_name}' template loaded successfully!")
    
    def _apply_regex_pattern(self, event=None):
        pattern_name = self.pattern_combo.get()
        if pattern_name in self.REGEX_PATTERNS:
            self.pattern.set(self.REGEX_PATTERNS[pattern_name])
    
    def _toggle_strategy_options(self):
        """Show/hide strategy-specific options based on selected strategy"""
        strat = self.strategy.get()
        
        # Hide all first
        for widget in [self.tags_label, self.tags_entry]:
            widget.pack_forget()
        for widget in [self.pattern_label, self.pattern_entry, self.pattern_combo]:
            widget.pack_forget()
        for widget in [self.group_index_label, self.group_index_entry]:
            widget.pack_forget()
        for widget in [self.confidence_label, self.confidence_scale, self.confidence_value_label]:
            widget.pack_forget()
        self.content_analysis_check.pack_forget()
        
        # Show based on strategy
        if strat in ['content_tag', 'keyword_density', 'status_workflow_snapshot']:
            self.tags_label.pack(anchor='w', pady=(5, 0))
            self.tags_entry.pack(fill=tk.X, pady=(0, 10))
        
        if strat == 'custom_regex':
            self.pattern_label.pack(anchor='w', pady=(5, 0))
            regex_frame = ttk.Frame(self.options_frame)
            regex_frame.pack(fill=tk.X, pady=(0, 10))
            self.pattern_entry.pack(in_=regex_frame, side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
            self.pattern_combo.pack(in_=regex_frame, side=tk.LEFT)
            
            self.group_index_label.pack(anchor='w')
            self.group_index_entry.pack(anchor='w', pady=(0, 10))
        
        if strat == 'intelligent_classification':
            self.confidence_label.pack(anchor='w', pady=(5, 0))
            scale_frame = ttk.Frame(self.options_frame)
            scale_frame.pack(fill=tk.X, pady=(0, 10))
            self.confidence_scale.pack(in_=scale_frame, side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
            self.confidence_value_label.pack(in_=scale_frame, side=tk.LEFT)
            self.content_analysis_check.pack(anchor='w')
    
    def _update_confidence_label(self, *args):
        """Update confidence percentage label"""
        value = self.min_confidence.get()
        self.confidence_value_label.config(text=f"{int(value * 100)}%")
    
    def _generate_preview(self):
        """Generate preview of files that will be merged"""
        config = self._build_config()
        
        if not config['source_dir']:
            messagebox.showerror("Error", "Please select a source directory.")
            return
        
        self.preview_text.delete('1.0', tk.END)
        self.status_label.config(text="Generating preview...")
        
        try:
            merger = EnhancedMerger(config)
            files = list(merger._get_valid_files())
            
            self.preview_text.insert('1.0', f"Found {len(files)} matching files:\n\n")
            
            for i, fpath in enumerate(files[:100], 1):
                size_kb = os.path.getsize(fpath) / 1024
                rel_path = os.path.relpath(fpath, config['source_dir'])
                self.preview_text.insert(tk.END, f"{i}. {rel_path} ({size_kb:.1f} KB)\n")
            
            if len(files) > 100:
                self.preview_text.insert(tk.END, f"\n... and {len(files) - 100} more files")
            
            # Update statistics
            total_size = sum(os.path.getsize(f) for f in files) / (1024 * 1024)
            stats_text = f"""
Preview Statistics:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Files Found: {len(files)}
Total Size: {total_size:.2f} MB
Average File Size: {total_size * 1024 / len(files) if files else 0:.2f} KB
Strategy: {self.strategy.get()}
Output Format: {self.output_format.get().upper()}
"""
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete('1.0', tk.END)
            self.stats_text.insert('1.0', stats_text)
            self.stats_text.config(state=tk.DISABLED)
            
            self.status_label.config(text="Preview generated")
            
        except Exception as e:
            messagebox.showerror("Preview Error", f"Failed to generate preview:\n{e}")
            self.status_label.config(text="Preview failed")
    
    def _analyze_inbox(self):
        """Analyze inbox files and show classification results"""
        if not self.inbox_dir.get():
            messagebox.showerror("Error", "Please select an inbox directory.")
            return
        
        self.status_label.config(text="Analyzing inbox...")
        self.progress.start()
        
        def analyze():
            try:
                # Initialize classifier
                if not self.classifier:
                    self.classifier = IntelligentClassifier()
                
                # Get files
                inbox_path = self.inbox_dir.get()
                files = [os.path.join(inbox_path, f) for f in os.listdir(inbox_path) 
                        if os.path.isfile(os.path.join(inbox_path, f))]
                
                # Classify
                results = self.classifier.batch_classify(
                    files,
                    use_content=self.use_content_analysis.get()
                )
                
                # Update UI in main thread
                self.after(0, lambda: self._update_classification_tree(results))
                self.after(0, lambda: self.status_label.config(text="Analysis complete"))
                self.after(0, lambda: self.progress.stop())
                
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", f"Analysis failed:\n{e}"))
                self.after(0, lambda: self.status_label.config(text="Analysis failed"))
                self.after(0, lambda: self.progress.stop())
        
        threading.Thread(target=analyze, daemon=True).start()
    
    def _update_classification_tree(self, results):
        """Update the classification treeview with results"""
        # Clear existing
        for item in self.class_tree.get_children():
            self.class_tree.delete(item)
        
        # Add results
        for item in results['results']:
            filename = item['filename']
            category = item['category']
            subcategory = item['subcategory']
            confidence = f"{item['confidence']:.0%}"
            
            # Generate suggested name
            if category != "Uncategorized":
                suggested = f"{category} - {subcategory} - {filename}"
            else:
                suggested = filename
            
            self.class_tree.insert('', tk.END, values=(
                filename,
                category,
                subcategory,
                confidence,
                suggested
            ))
    
    def _apply_renames(self):
        """Apply renaming based on classification results"""
        items = self.class_tree.get_children()
        if not items:
            messagebox.showwarning("Warning", "No files to rename. Run analysis first.")
            return
        
        if not self.auto_rename.get():
            response = messagebox.askyesno(
                "Confirm Rename",
                f"Rename {len(items)} files based on classification?\n\nThis cannot be undone."
            )
            if not response:
                return
        
        renamed_count = 0
        errors = []
        
        for item in items:
            values = self.class_tree.item(item)['values']
            old_name = values[0]
            new_name = values[4]
            
            if old_name != new_name:
                old_path = os.path.join(self.inbox_dir.get(), old_name)
                new_path = os.path.join(self.inbox_dir.get(), new_name)
                
                try:
                    os.rename(old_path, new_path)
                    renamed_count += 1
                except Exception as e:
                    errors.append(f"{old_name}: {e}")
        
        if errors:
            error_msg = "\n".join(errors[:10])
            messagebox.showwarning(
                "Partial Success",
                f"Renamed {renamed_count} files.\n\nErrors ({len(errors)}):\n{error_msg}"
            )
        else:
            messagebox.showinfo("Success", f"Successfully renamed {renamed_count} files!")
        
        # Refresh analysis
        self._analyze_inbox()
    
    def _organize_and_merge(self):
        """Full workflow: organize inbox then merge by category"""
        if not self.inbox_dir.get():
            messagebox.showerror("Error", "Please select an inbox directory.")
            return
        
        response = messagebox.askyesno(
            "Confirm Workflow",
            "This will:\n1. Classify all inbox files\n2. Rename them\n3. Merge by category\n\nContinue?"
        )
        
        if not response:
            return
        
        self.status_label.config(text="Running full workflow...")
        self.progress.start()
        
        def workflow():
            try:
                # Step 1: Analyze
                if not self.classifier:
                    self.classifier = IntelligentClassifier()
                
                inbox_path = self.inbox_dir.get()
                files = [os.path.join(inbox_path, f) for f in os.listdir(inbox_path) 
                        if os.path.isfile(os.path.join(inbox_path, f))]
                
                results = self.classifier.batch_classify(files, use_content=self.use_content_analysis.get())
                
                # Step 2: Rename (TODO: implement actual renaming)
                
                # Step 3: Merge
                config = {
                    'source_dir': inbox_path,
                    'output_dir': self.output_dir.get() or os.path.join(inbox_path, 'merged'),
                    'strategy': 'intelligent_classification',
                    'file_types': [ft.strip() for ft in self.file_types.get().split(',')],
                    'output_format': self.output_format.get(),
                    'min_confidence': self.min_confidence.get(),
                    'recursive': False
                }
                
                from .merger import EnhancedMerger
                merger = EnhancedMerger(config)
                merge_results = merger.run()
                
                self.after(0, lambda: messagebox.showinfo(
                    "Workflow Complete",
                    f"Processed {results['statistics']['total']} files\n"
                    f"Created {len(merge_results['output_files'])} merged documents"
                ))
                self.after(0, lambda: self.status_label.config(text="Workflow complete"))
                self.after(0, lambda: self.progress.stop())
                
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", f"Workflow failed:\n{e}"))
                self.after(0, lambda: self.status_label.config(text="Workflow failed"))
                self.after(0, lambda: self.progress.stop())
        
        threading.Thread(target=workflow, daemon=True).start()
    
    def _run_merge(self):
        """Execute the merge operation"""
        config = self._build_config()
        
        if not all([config['source_dir'], config['output_dir']]):
            messagebox.showerror("Error", "Source and Output directories are required.")
            return
        
        self.run_button.config(state=tk.DISABLED)
        self.status_label.config(text="Merging files...")
        self.progress.start()
        
        def merge():
            try:
                from .merger import EnhancedMerger
                merger = EnhancedMerger(config)
                results = merger.run()
                
                self.after(0, lambda: messagebox.showinfo(
                    "Success",
                    f"Merging complete!\n\n"
                    f"Total files processed: {results['total_files']}\n"
                    f"Groups created: {len(results['groups'])}\n"
                    f"Output files: {len(results['output_files'])}"
                ))
                self.after(0, lambda: self.status_label.config(text="Merge complete"))
                
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", f"Merge failed:\n{e}"))
                self.after(0, lambda: self.status_label.config(text="Merge failed"))
            
            finally:
                self.after(0, lambda: self.run_button.config(state=tk.NORMAL))
                self.after(0, lambda: self.progress.stop())
        
        threading.Thread(target=merge, daemon=True).start()
    
    def _build_config(self):
        """Build configuration dictionary from UI values"""
        return {
            'source_dir': self.source_dir.get(),
            'output_dir': self.output_dir.get(),
            'strategy': self.strategy.get(),
            'file_types': [ft.strip().lstrip('.') for ft in self.file_types.get().split(',')],
            'tags': [t.strip() for t in self.tags.get().split(',') if t.strip()],
            'pattern': self.pattern.get(),
            'group_index': self.group_index.get(),
            'output_format': self.output_format.get(),
            'exclude_pattern': self.exclude_pattern.get(),
            'min_file_size': self.min_file_size.get(),
            'max_file_size': self.max_file_size.get(),
            'recursive': self.recursive_search.get(),
            'case_sensitive': self.case_sensitive.get(),
            'use_content_analysis': self.use_content_analysis.get(),
            'min_confidence': self.min_confidence.get(),
        }
    
    def _save_config(self):
        """Save configuration to JSON file"""
        config = self._build_config()
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Save Configuration"
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    json.dump(config, f, indent=4)
                messagebox.showinfo("Success", f"Configuration saved to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save configuration:\n{e}")
    
    def _load_config(self):
        """Load configuration from JSON file"""
        file_path = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Load Configuration"
        )
        
        if file_path:
            try:
                with open(file_path, 'r') as f:
                    config = json.load(f)
                
                # Update UI
                self.source_dir.set(config.get('source_dir', ''))
                self.output_dir.set(config.get('output_dir', ''))
                self.strategy.set(config.get('strategy', 'filename_prefix'))
                self.file_types.set(', '.join(config.get('file_types', [])))
                self.tags.set(', '.join(config.get('tags', [])))
                self.pattern.set(config.get('pattern', ''))
                self.output_format.set(config.get('output_format', 'txt'))
                
                self._toggle_strategy_options()
                messagebox.showinfo("Success", "Configuration loaded successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load configuration:\n{e}")
    
    def _reset_config(self):
        """Reset all settings to defaults"""
        response = messagebox.askyesno("Confirm Reset", "Reset all settings to defaults?")
        if response:
            self.source_dir.set('')
            self.output_dir.set('')
            self.strategy.set('intelligent_classification')
            self.file_types.set('.md, .txt')
            self.tags.set('')
            self.pattern.set('')
            self._toggle_strategy_options()
            messagebox.showinfo("Reset", "Settings reset to defaults")
    
    def _batch_process(self):
        """Batch process multiple configurations"""
        messagebox.showinfo("Coming Soon", "Batch processing feature coming in next update!")
    
    def _export_report(self):
        """Export detailed HTML report"""
        messagebox.showinfo("Coming Soon", "Report export feature coming in next update!")
    
    def _view_logs(self):
        """View application logs"""
        messagebox.showinfo("Coming Soon", "Log viewer coming in next update!")
    
    def _show_docs(self):
        """Show documentation"""
        messagebox.showinfo(
            "Documentation",
            "AutoMerger Pro v4.0\n\n"
            "For full documentation, visit:\n"
            "github.com/yourrepo/automerger-pro\n\n"
            "Quick Tips:\n"
            "• Use presets for quick start\n"
            "• Preview files before merging\n"
            "• Organize inbox before merging\n"
            "• Save configurations for reuse"
        )
    
    def _show_about(self):
        """Show about dialog"""
        messagebox.showinfo(
            "About AutoMerger Pro",
            "AutoMerger Pro v4.0\n"
            "Knowledge Curator Edition\n\n"
            "Advanced file merging and organization\n"
            "with AI-powered classification.\n\n"
            "© 2025 - Open Source"
        )
    
    def _on_closing(self):
        """Handle application closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.destroy()


# === Main Entry Point ===

def main():
    """Main application entry point"""
    app = AutoMergerProApp()
    app.mainloop()


if __name__ == '__main__':
    main()
