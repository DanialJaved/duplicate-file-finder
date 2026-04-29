# UI components and widgets - Modern Apple/Google Design with Sidebar
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk

from config import ALTERNATING_COLORS, APP_VERSION, CREATOR
import config

# Module-level reference to COLORS that gets updated
COLORS = config.COLORS

# UI Constants for consistent styling
FONT_TITLE = ("Helvetica", 14, "bold")
FONT_SUBTITLE = ("Helvetica", 12)
FONT_BODY = ("Helvetica", 11)
FONT_SMALL = ("Helvetica", 10)
FONT_TINY = ("Helvetica", 9)
FONT_TINY_BOLD = ("Helvetica", 9, "bold")

BUTTON_HEIGHT = 36
BUTTON_HEIGHT_SM = 32
BUTTON_HEIGHT_XS = 28

CORNER_RADIUS_LG = 8
CORNER_RADIUS_SM = 6
CORNER_RADIUS_XS = 4

SIDEBAR_WIDTH = 320


class Sidebar:
    """Modern sidebar with directory management."""
    
    def __init__(self, parent):
        self.parent = parent
        self.directories = []
        self.dir_vars = []
        self.checkboxes = []
        self.dir_list_frame = None
        self.sidebar_frame = None
        self.on_directories_changed = None
        self.on_export_requested = None
    
    def create_widgets(self):
        """Create sidebar with directory list and buttons."""
        # Main sidebar container
        self.sidebar_frame = ctk.CTkFrame(self.parent, fg_color=COLORS["bg_light_gray"], width=SIDEBAR_WIDTH)
        self.sidebar_frame.pack(side="left", fill="both", padx=0, pady=0)
        self.sidebar_frame.pack_propagate(False)
        
        # Header
        header_frame = ctk.CTkFrame(self.sidebar_frame, fg_color=COLORS["bg_light_gray"])
        header_frame.pack(fill="x", padx=16, pady=(16, 12))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Scan Locations",
            font=FONT_TITLE,
            text_color=COLORS["text_primary"]
        )
        title_label.pack(anchor="w")
        
        # Directory list scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(
            self.sidebar_frame,
            fg_color=COLORS["bg_white"],
            corner_radius=CORNER_RADIUS_LG
        )
        scroll_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        
        self.dir_list_frame = scroll_frame
        self._render_directory_empty_state()
        
        # Bottom buttons and footer frame
        bottom_frame = ctk.CTkFrame(self.sidebar_frame, fg_color=COLORS["bg_light_gray"])
        bottom_frame.pack(fill="x", padx=12, pady=(0, 12))
        
        add_btn = ctk.CTkButton(
            bottom_frame,
            text="+ Add Folder",
            command=self.add_directory,
            fg_color=COLORS["primary_blue"],
            text_color=COLORS["bg_white"],
            height=BUTTON_HEIGHT,
            font=FONT_BODY,
            hover_color=COLORS["primary_blue_hover"]
        )
        add_btn.pack(fill="x", pady=(0, 8))
        
        remove_btn = ctk.CTkButton(
            bottom_frame,
            text="− Remove Selected",
            command=self.remove_directory,
            fg_color=COLORS["danger_red"],
            text_color=COLORS["bg_white"],
            height=BUTTON_HEIGHT,
            font=FONT_BODY,
            hover_color=COLORS["danger_red_hover"]
        )
        remove_btn.pack(fill="x", pady=(0, 12))

        export_btn = ctk.CTkButton(
            bottom_frame,
            text="Export CSV Report",
            command=self._handle_export,
            fg_color=COLORS["neutral_gray"],
            text_color=COLORS["bg_white"],
            height=BUTTON_HEIGHT_SM,
            font=FONT_SMALL,
            hover_color=COLORS["neutral_gray_hover"]
        )
        export_btn.pack(fill="x", pady=(0, 10))
        
        # Footer with version, credits, and dark mode toggle
        footer_frame = ctk.CTkFrame(self.sidebar_frame, fg_color=COLORS["bg_lighter_gray"], corner_radius=CORNER_RADIUS_SM)
        footer_frame.pack(fill="x", padx=12, pady=(0, 0))
        
        version_label = ctk.CTkLabel(
            footer_frame,
            text=APP_VERSION,
            font=FONT_TINY_BOLD,
            text_color=COLORS["text_tertiary"]
        )
        version_label.pack(anchor="center", pady=(8, 2))
        
        credits_label = ctk.CTkLabel(
            footer_frame,
            text=CREATOR,
            font=FONT_TINY,
            text_color=COLORS["text_tertiary"]
        )
        credits_label.pack(anchor="center", pady=(0, 6))
        
        # Dark mode toggle button
        theme_btn = ctk.CTkButton(
            footer_frame,
            text="🌙 Dark Mode",
            command=self.toggle_theme,
            fg_color=COLORS["accent_purple"],
            text_color=COLORS["bg_white"],
            height=BUTTON_HEIGHT_XS,
            font=FONT_TINY_BOLD,
            hover_color=COLORS["accent_purple_hover"],
            corner_radius=CORNER_RADIUS_XS
        )
        theme_btn.pack(fill="x", padx=8, pady=(0, 8))
        self.theme_btn = theme_btn  # Store reference for updating label
    
    def add_directory(self):
        """Add a new directory to the list."""
        directory = filedialog.askdirectory()
        if directory and os.path.isdir(directory):
            if directory in self.directories:
                messagebox.showinfo("Already Added", "This folder is already in the scan list.")
                return
            var = tk.BooleanVar(value=False)
            
            # Create modern checkbox row
            row = ctk.CTkFrame(self.dir_list_frame, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=6, anchor="w")
            
            chk = ctk.CTkCheckBox(
                row,
                text=os.path.basename(directory) or directory,
                variable=var,
                font=FONT_SMALL,
                text_color=COLORS["text_primary"],
                hover_color=COLORS["bg_light_gray"]
            )
            chk.pack(side="left", fill="x", expand=True)
            
            self.directories.append(directory)
            self.dir_vars.append(var)
            self.checkboxes.append((row, chk))
            self._notify_directories_changed()

    def remove_directory(self):
        """Remove selected (checked) directories from the list."""
        removed = False
        for i in range(len(self.directories)-1, -1, -1):
            if self.dir_vars[i].get():  # If CHECKED, remove it
                self.directories.pop(i)
                self.dir_vars.pop(i)
                row, _ = self.checkboxes.pop(i)
                row.destroy()
                removed = True
        
        if not removed:
            messagebox.showinfo("No Selection", "Please check the folders you want to remove.")
            return
        self._notify_directories_changed()
    
    def get_active_directories(self):
        """Get list of directories (all added directories are scanned)."""
        return self.directories
    
    def get_directory_count(self):
        """Get number of directories added."""
        return len(self.directories)
    
    def toggle_theme(self):
        """Toggle between light and dark mode."""
        # Find the root app window
        root = self.parent
        while hasattr(root, 'master') and root.master is not None:
            root = root.master
        
        # Call app's toggle_theme method if it exists
        if hasattr(root, 'toggle_theme'):
            root.toggle_theme()
        else:
            # Fallback if we can't find the app
            from config import toggle_dark_mode
            toggle_dark_mode()
            messagebox.showinfo("Theme Changed", "Theme switched. Please restart the app for full effect.")

    def _notify_directories_changed(self):
        """Update visual state and notify listeners after list changes."""
        self._render_directory_empty_state()
        if callable(self.on_directories_changed):
            self.on_directories_changed(self.get_directory_count())

    def _render_directory_empty_state(self):
        """Show a gentle placeholder when no folders are configured."""
        for widget in self.dir_list_frame.winfo_children():
            if getattr(widget, "_is_empty_state", False):
                widget.destroy()
        if self.directories:
            return

        empty = ctk.CTkLabel(
            self.dir_list_frame,
            text="No folders added yet.\nClick + Add Folder to begin.",
            font=FONT_SMALL,
            text_color=COLORS["text_tertiary"],
            justify="center"
        )
        empty._is_empty_state = True
        empty.pack(fill="x", padx=12, pady=18)

    def _handle_export(self):
        """Delegate export request to the owning app."""
        if callable(self.on_export_requested):
            self.on_export_requested()


class TabView:
    """Tab navigation system."""
    
    def __init__(self, parent):
        self.parent = parent
        self.tab_buttons = {}
        self.tab_frames = {}
        self.current_tab = None
    
    def create_widgets(self):
        """Create tab header and container."""
        # Tab header
        self.tab_header = ctk.CTkFrame(self.parent, fg_color=COLORS["bg_white"], height=50)
        self.tab_header.pack(fill="x", padx=0, pady=0)
        self.tab_header.pack_propagate(False)
        
        # Border under header
        sep = ctk.CTkFrame(self.parent, height=1, fg_color=COLORS["border_light"])
        sep.pack(fill="x")
        
        # Tab container
        self.tab_container = ctk.CTkFrame(self.parent, fg_color=COLORS["bg_white"])
        self.tab_container.pack(fill="both", expand=True, padx=0, pady=0)
    
    def add_tab(self, name, label):
        """Add a new tab."""
        # Tab button
        btn = ctk.CTkButton(
            self.tab_header,
            text=label,
            command=lambda: self.switch_tab(name),
            fg_color="transparent",
            text_color=COLORS["primary_blue"] if self.current_tab == name else COLORS["text_secondary"],
            hover_color=COLORS["bg_light_gray"],
            height=50,
            font=("Helvetica", 12, "bold"),
            border_width=0
        )
        btn.pack(side="left", padx=16, pady=0)
        
        # Tab frame
        frame = ctk.CTkFrame(self.tab_container, fg_color=COLORS["bg_white"])
        
        self.tab_buttons[name] = btn
        self.tab_frames[name] = frame
        
        # If this is the first tab, show it
        if self.current_tab is None:
            self.current_tab = name
            frame.pack(fill="both", expand=True, padx=0, pady=0)
        else:
            frame.pack_forget()
    
    def switch_tab(self, name):
        """Switch to a different tab."""
        if self.current_tab and self.current_tab != name:
            self.tab_frames[self.current_tab].pack_forget()
            self.tab_buttons[self.current_tab].configure(text_color=COLORS["text_secondary"])
        
        self.current_tab = name
        self.tab_frames[name].pack(fill="both", expand=True, padx=0, pady=0)
        self.tab_buttons[name].configure(text_color=COLORS["primary_blue"])
    
    def get_tab_frame(self, name):
        """Get the frame for a specific tab."""
        return self.tab_frames.get(name)


class ScanSettingsTab:
    """Settings tab for scan configuration."""
    
    def __init__(self, parent):
        self.parent = parent
        self.scan_btn = None
        self.cancel_btn = None
        self.scan_hint_label = None
        self.is_scanning = False
    
    def create_widgets(self, sidebar, scan_callback, cancel_callback):
        """Create scan settings UI."""
        # Main container with padding
        main_frame = ctk.CTkFrame(self.parent, fg_color=COLORS["bg_white"])
        main_frame.pack(fill="both", expand=True)
        
        # Header with title
        header = ctk.CTkFrame(main_frame, fg_color=COLORS["bg_white"])
        header.pack(fill="x", padx=24, pady=(24, 0))
        
        title = ctk.CTkLabel(
            header,
            text="Duplicate File Finder",
            font=("Helvetica", 28, "bold"),
            text_color=COLORS["text_primary"]
        )
        title.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            header,
            text="Find and manage duplicate files on your system",
            font=("Helvetica", 12),
            text_color=COLORS["text_secondary"]
        )
        subtitle.pack(anchor="w", pady=(4, 0))
        
        # Separator
        sep1 = ctk.CTkFrame(main_frame, height=1, fg_color=COLORS["border_light"])
        sep1.pack(fill="x", pady=(16, 0))
        
        # Content area
        content = ctk.CTkFrame(main_frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=24)
        
        # Section title
        title2 = ctk.CTkLabel(
            content,
            text="Ready to Scan",
            font=("Helvetica", 18, "bold"),
            text_color=COLORS["text_primary"]
        )
        title2.pack(anchor="w", pady=(0, 8))
        
        # Description
        desc = ctk.CTkLabel(
            content,
            text=f"You have {sidebar.get_directory_count()} location(s) to scan. Click Start Scan to begin.",
            font=("Helvetica", 12),
            text_color=COLORS["text_secondary"]
        )
        desc.pack(anchor="w", pady=(0, 24))
        self.scan_hint_label = desc
        
        # Info box
        info_box = ctk.CTkFrame(content, fg_color=COLORS["bg_light_gray"], corner_radius=8)
        info_box.pack(fill="x", pady=(0, 24))
        
        info_text = ctk.CTkLabel(
            info_box,
            text="💡 Tip: Select folders in the sidebar to remove them, then click the Remove button.",
            font=("Helvetica", 11),
            text_color=COLORS["text_secondary"],
            wraplength=400
        )
        info_text.pack(padx=16, pady=16)
        
        # Start scan button
        scan_btn = ctk.CTkButton(
            content,
            text="▶ Start Scan",
            command=scan_callback,
            fg_color=COLORS["primary_blue"],
            text_color=COLORS["bg_white"],
            height=44,
            font=("Helvetica", 13, "bold"),
            hover_color=COLORS["primary_blue_hover"],
            corner_radius=8
        )
        scan_btn.pack(fill="x", pady=(0, 12))
        self.scan_btn = scan_btn

        cancel_btn = ctk.CTkButton(
            content,
            text="Cancel Scan",
            command=cancel_callback,
            fg_color="transparent",
            text_color=COLORS["danger_red"],
            height=BUTTON_HEIGHT_SM,
            font=("Helvetica", 12, "bold"),
            hover_color=COLORS["bg_light_gray"],
            border_width=1,
            border_color=COLORS["border_light"],
            corner_radius=8,
            state="disabled"
        )
        cancel_btn.pack(fill="x", pady=(0, 8))
        self.cancel_btn = cancel_btn
        
        # Progress section
        self.progress_frame = ctk.CTkFrame(content, fg_color="transparent")
        self.progress_frame.pack(fill="x", pady=(24, 0))
        
        self.progress = ctk.CTkProgressBar(self.progress_frame, height=4)
        self.progress.pack(fill="x")
        self.progress.set(0)
        
        self.status_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=("Helvetica", 10),
            text_color=COLORS["text_secondary"]
        )
        self.status_label.pack(anchor="w", pady=(4, 0))

    def update_directory_count(self, count):
        """Refresh helper text when sidebar directory count changes."""
        if self.scan_hint_label:
            noun = "location" if count == 1 else "locations"
            self.scan_hint_label.configure(
                text=f"You have {count} {noun} to scan. Click Start Scan to begin."
            )

    def set_scanning_state(self, active):
        """Toggle scan and cancel button states based on scan status."""
        self.is_scanning = active
        if self.scan_btn:
            self.scan_btn.configure(
                state="disabled" if active else "normal",
                text="Scanning..." if active else "Start Scan"
            )
        if self.cancel_btn:
            self.cancel_btn.configure(state="normal" if active else "disabled")


class ResultsTab:
    """Modern results display tab with card-based layout."""
    
    def __init__(self, parent):
        self.parent = parent
        self.duplicates = {}
        self.checked_items = set()
        self.item_to_path = {}
        self.search_var = tk.StringVar()
        self.cards = []
        self.summary_labels = {}
    
    def create_widgets(self):
        """Create modern results UI."""
        # Toolbar
        toolbar = ctk.CTkFrame(self.parent, fg_color=COLORS["bg_light_gray"], height=60)
        toolbar.pack(fill="x", padx=0, pady=0)
        toolbar.pack_propagate(False)
        
        # Search bar in toolbar
        search_container = ctk.CTkFrame(toolbar, fg_color="transparent")
        search_container.pack(side="left", fill="both", expand=True, padx=24, pady=12)
        
        search_entry = ctk.CTkEntry(
            search_container,
            textvariable=self.search_var,
            placeholder_text="🔍 Search files...",
            height=36,
            font=("Helvetica", 11),
            fg_color=COLORS["bg_white"],
            border_color=COLORS["border_light"],
            border_width=1,
            corner_radius=6,
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_tertiary"]
        )
        search_entry.pack(fill="x")
        search_entry.bind("<KeyRelease>", lambda e: self.filter_results())
        
        # Action buttons in toolbar
        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.pack(side="right", padx=24, pady=12)

        self.clear_btn = ctk.CTkButton(
            btn_frame,
            text="Clear Selection",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            height=36,
            font=("Helvetica", 10, "bold"),
            hover_color=COLORS["bg_lighter_gray"],
            border_width=1,
            border_color=COLORS["border_subtle"],
            corner_radius=6,
            command=self.clear_selection
        )
        self.clear_btn.pack(side="right", padx=(0, 8))
        
        self.smart_select_btn = ctk.CTkButton(
            btn_frame,
            text="✨ Smart Select",
            fg_color=COLORS["accent_purple"],
            text_color=COLORS["bg_white"],
            height=36,
            font=("Helvetica", 10, "bold"),
            hover_color=COLORS["accent_purple_hover"],
            corner_radius=6,
            command=self.smart_select_duplicates
        )
        self.smart_select_btn.pack(side="right", padx=(0, 8))
        
        self.delete_btn = ctk.CTkButton(
            btn_frame,
            text="🗑 Delete",
            fg_color=COLORS["danger_red"],
            text_color=COLORS["bg_white"],
            height=36,
            font=("Helvetica", 10, "bold"),
            hover_color=COLORS["danger_red_hover"],
            corner_radius=6,
            command=None  # Will be set by app
        )
        self.delete_btn.pack(side="right", padx=(8, 0))
        
        self.move_btn = ctk.CTkButton(
            btn_frame,
            text="📂 Move",
            fg_color=COLORS["secondary_green"],
            text_color=COLORS["bg_white"],
            height=36,
            font=("Helvetica", 10, "bold"),
            hover_color=COLORS["secondary_green_hover"],
            corner_radius=6,
            command=None  # Will be set by app
        )
        self.move_btn.pack(side="right", padx=(0, 8))

        # Summary strip
        summary = ctk.CTkFrame(self.parent, fg_color=COLORS["bg_white"])
        summary.pack(fill="x", padx=0, pady=(0, 1))
        self.summary_labels["groups"] = self._metric_label(summary, "Groups", "0")
        self.summary_labels["files"] = self._metric_label(summary, "Duplicate Files", "0")
        self.summary_labels["waste"] = self._metric_label(summary, "Recoverable Space", "0 KB")
        
        # Main content area with scrollable frame
        self.content_frame = ctk.CTkScrollableFrame(
            self.parent,
            fg_color=COLORS["bg_white"],
            corner_radius=0
        )
        self.content_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        self.empty_state = ctk.CTkLabel(
            self.content_frame,
            text="👀 No duplicates to display\n\nRun a scan to find duplicate files",
            font=("Helvetica", 14),
            text_color=COLORS["text_tertiary"]
        )
        self.empty_state.pack(expand=True, pady=40)
    
    def show_results(self, duplicates):
        """Display duplicate results with modern card layout."""
        self.duplicates = duplicates
        self.checked_items.clear()
        self.item_to_path.clear()
        self.cards = []
        
        # Clear existing content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        if not duplicates:
            self._update_summary_metrics()
            self.empty_state.pack(expand=True, pady=40)
            return
        
        # Add cards for each duplicate group
        for group_num, (file_hash, paths) in enumerate(duplicates.items(), start=1):
            self.create_group_card(group_num, paths)
        self._update_summary_metrics()
    
    def create_group_card(self, group_num, paths):
        """Create a card for a duplicate group."""
        # Group card container
        card = ctk.CTkFrame(
            self.content_frame,
            fg_color=COLORS["bg_light_gray"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border_light"]
        )
        card.pack(fill="x", padx=24, pady=12)
        
        # Card header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(12, 8))
        
        group_label = ctk.CTkLabel(
            header,
            text=f"Group {group_num}",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS["text_primary"]
        )
        group_label.pack(side="left")
        
        count_label = ctk.CTkLabel(
            header,
            text=f"{len(paths)} files",
            font=("Helvetica", 10),
            text_color=COLORS["text_tertiary"]
        )
        count_label.pack(side="left", padx=(8, 0))

        reclaimable = sum(size for _, size, _ in paths[1:])
        reclaimable_label = ctk.CTkLabel(
            header,
            text=f"Reclaimable: {self._format_size(reclaimable)}",
            font=("Helvetica", 10, "bold"),
            text_color=COLORS["accent_purple"]
        )
        reclaimable_label.pack(side="right")
        
        # Files in group
        for path, size, modified in paths:
            self.create_file_row(card, group_num, path, size, modified)
    
    def create_file_row(self, parent_card, group_num, path, size, modified):
        """Create a file row in the card."""
        row = ctk.CTkFrame(parent_card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(0, 8), anchor="w")
        
        # Checkbox
        var = tk.BooleanVar(value=False)
        chk = ctk.CTkCheckBox(
            row,
            text="",
            variable=var,
            font=("Helvetica", 10),
            hover_color=COLORS["bg_light_gray"]
        )
        chk.pack(side="left", padx=(0, 12))
        
        # File info frame
        info_frame = ctk.CTkFrame(row, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True)
        
        # Filename
        filename = ctk.CTkLabel(
            info_frame,
            text=os.path.basename(path),
            font=("Helvetica", 11),
            text_color=COLORS["text_primary"]
        )
        filename.pack(anchor="w")
        
        # Details row
        details_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        details_frame.pack(anchor="w", pady=(2, 0))
        
        size_label = ctk.CTkLabel(
            details_frame,
            text=f"{size/1024:.2f} KB",
            font=("Helvetica", 9),
            text_color=COLORS["text_tertiary"]
        )
        size_label.pack(side="left")
        
        modified_label = ctk.CTkLabel(
            details_frame,
            text=f"  •  {modified}",
            font=("Helvetica", 9),
            text_color=COLORS["text_tertiary"]
        )
        modified_label.pack(side="left")
        
        path_label = ctk.CTkLabel(
            details_frame,
            text=f"  •  {path}",
            font=("Helvetica", 9),
            text_color=COLORS["text_secondary"]
        )
        path_label.pack(side="left", fill="x", expand=True)
        
        # Store checkbox state
        def on_check():
            if var.get():
                self.checked_items.add(path)
            else:
                self.checked_items.discard(path)
        
        chk.configure(command=on_check)
        self.item_to_path[path] = (chk, var)
        self.cards.append((path, chk, var))
    
    def filter_results(self):
        """Filter results based on search query."""
        query = self.search_var.get().lower()
        
        # Rebuild display with filtered results
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        if not self.duplicates:
            return
        
        has_results = False
        for group_num, (file_hash, paths) in enumerate(self.duplicates.items(), start=1):
            filtered_paths = [
                (p, s, m) for p, s, m in paths
                if query in os.path.basename(p).lower() or query in p.lower()
            ]
            if filtered_paths:
                has_results = True
                self.create_group_card(group_num, filtered_paths)
        
        if not has_results:
            no_results = ctk.CTkLabel(
                self.content_frame,
                text="🔍 No matching files found",
                font=("Helvetica", 14),
                text_color=COLORS["text_secondary"]
            )
            no_results.pack(expand=True, pady=40)
        self._update_summary_metrics()
    
    def get_checked_files(self):
        """Get list of checked file paths."""
        return list(self.checked_items)
    
    def smart_select_duplicates(self):
        """Intelligently select all duplicates, keeping one from each group unchecked."""
        if not self.duplicates:
            messagebox.showwarning("No Data", "No duplicates to select. Run a scan first.")
            return
        
        # Clear current selection
        self.checked_items.clear()
        
        # For each duplicate group, select all but the first one
        for group_num, (file_hash, paths) in enumerate(self.duplicates.items(), start=1):
            # Skip first file, select all others
            for i, (path, size, modified) in enumerate(paths):
                if i > 0:  # Skip the first file in each group
                    self.checked_items.add(path)
        
        # Update checkboxes in the UI
        for path, (chk, var) in self.item_to_path.items():
            if path in self.checked_items:
                var.set(True)
                chk.select()
            else:
                var.set(False)
                chk.deselect()
        
        # Show confirmation message
        selected_count = len(self.checked_items)
        messagebox.showinfo(
            "Smart Select Complete",
            f"Selected {selected_count} duplicate file(s) for removal.\n\nOne file from each group will be kept.\nYou can now delete or move these files."
        )

    def clear_selection(self):
        """Uncheck every selected file."""
        self.checked_items.clear()
        for _, (chk, var) in self.item_to_path.items():
            var.set(False)
            chk.deselect()

    def _metric_label(self, parent, label, value):
        """Create one metric block in the summary strip."""
        block = ctk.CTkFrame(parent, fg_color="transparent")
        block.pack(side="left", padx=24, pady=10)
        title = ctk.CTkLabel(
            block,
            text=label,
            font=("Helvetica", 9, "bold"),
            text_color=COLORS["text_tertiary"]
        )
        title.pack(anchor="w")
        value_label = ctk.CTkLabel(
            block,
            text=value,
            font=("Helvetica", 14, "bold"),
            text_color=COLORS["text_primary"]
        )
        value_label.pack(anchor="w")
        return value_label

    def _update_summary_metrics(self):
        """Update summary metrics using currently loaded duplicate data."""
        groups = len(self.duplicates)
        files = sum(len(paths) for paths in self.duplicates.values())
        reclaimable = 0
        for paths in self.duplicates.values():
            reclaimable += sum(size for _, size, _ in paths[1:])
        if self.summary_labels:
            self.summary_labels["groups"].configure(text=str(groups))
            self.summary_labels["files"].configure(text=str(files))
            self.summary_labels["waste"].configure(text=self._format_size(reclaimable))

    @staticmethod
    def _format_size(size_bytes):
        """Human-readable size formatter."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        if size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        if size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
    
    def bind_double_click(self, callback):
        """Bind double-click event to callback."""
        pass  # Not needed for card-based layout
