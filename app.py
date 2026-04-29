import threading
import time
import tkinter as tk
import os
from tkinter import filedialog, messagebox
import customtkinter as ctk

from config import (
    APP_VERSION, CREATOR, APP_TITLE, WINDOW_SIZE,
    APPEARANCE_MODE, COLOR_THEME, COLORS
)
from file_handler import find_duplicates
from file_operations import delete_files, move_files, export_duplicates_csv
from ui_components import Sidebar, TabView, ScanSettingsTab, ResultsTab
from utils import format_time


class DuplicateFinderApp(ctk.CTk):
    """Main application class for Duplicate File Finder."""
    
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode(APPEARANCE_MODE)
        ctk.set_default_color_theme(COLOR_THEME)
        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        
        # Scan control flag
        self._cancel_scan = False

        # Initialize components
        self.sidebar = Sidebar(self)
        self.tab_view = TabView(self)
        self.scan_settings = None
        self.results_tab = None
        self.duplicates = {}
        self._scan_thread = None

        self.create_layout()

    def create_layout(self):
        """Create main layout with sidebar and tabs."""
        # Create sidebar
        self.sidebar.create_widgets()
        self.sidebar.on_directories_changed = self._on_directories_changed
        self.sidebar.on_export_requested = self.export_csv
        
        # Create main content area (right side) with dynamic background
        main_content = ctk.CTkFrame(self, fg_color=COLORS["bg_white"])
        main_content.pack(side="right", fill="both", expand=True, padx=0, pady=0)
        
        # Create tabs
        self.tab_view.parent = main_content
        self.tab_view.create_widgets()
        
        # Add tabs first
        self.tab_view.add_tab("scan", "Scan")
        self.tab_view.add_tab("results", "Results")
        
        # Create tab content
        self.scan_settings = ScanSettingsTab(self.tab_view.get_tab_frame("scan"))
        self.scan_settings.create_widgets(self.sidebar, self.start_scan, self.cancel_scan)
        self.scan_settings.update_directory_count(self.sidebar.get_directory_count())
        
        self.results_tab = ResultsTab(self.tab_view.get_tab_frame("results"))
        self.results_tab.create_widgets()
        
        # Connect results tab buttons
        self.results_tab.delete_btn.configure(command=self.delete_selected)
        self.results_tab.move_btn.configure(command=self.move_selected)
        btn_text = "☀️ Light Mode" if APPEARANCE_MODE == "dark" else "🌙 Dark Mode"
        self.sidebar.theme_btn.configure(text=btn_text)

    def _on_directories_changed(self, count):
        """Keep scan setup hints in sync with folder list."""
        if self.scan_settings:
            self.scan_settings.update_directory_count(count)

    def update_progress(self, current, total, remaining):
        """Update progress bar and status label."""
        if self.scan_settings:
            progress = (current / total) if total else 0
            self.scan_settings.progress.set(progress)
            time_str = format_time(remaining)
            self.scan_settings.status_label.configure(
                text=f"Scanning {current}/{total} files | ETA: {time_str}" if total else "Preparing scan..."
            )

    def start_scan(self):
        """Start duplicate file scan in background thread."""
        active_dirs = self.sidebar.directories
        if not active_dirs:
            messagebox.showwarning("No Folders", "Please add at least one folder to scan.")
            return
        if self._scan_thread and self._scan_thread.is_alive():
            messagebox.showinfo("Scan Running", "A scan is already running.")
            return

        def scan_thread():
            """Background thread for file scanning."""
            self._cancel_scan = False
            try:
                self.duplicates = find_duplicates(
                    active_dirs, 
                    self.update_progress, 
                    lambda: self._cancel_scan
                )
                
                # Show results on main thread
                self.after(0, self._display_results)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Scan Error", f"Error during scan: {str(e)[:100]}"))
            finally:
                self.after(0, lambda: self.scan_settings.set_scanning_state(False))

        # Start scan in background
        self.scan_settings.set_scanning_state(True)
        self.scan_settings.progress.set(0)
        self.scan_settings.status_label.configure(text="Preparing scan...")
        self._scan_thread = threading.Thread(target=scan_thread, daemon=True)
        self._scan_thread.start()

    def cancel_scan(self):
        """Request cancellation of an active scan."""
        if self._scan_thread and self._scan_thread.is_alive():
            self._cancel_scan = True
            if self.scan_settings:
                self.scan_settings.status_label.configure(text="Cancelling scan...")
    
    def _display_results(self):
        """Display scan results and show completion message."""
        if self._cancel_scan:
            self.scan_settings.status_label.configure(text="Scan cancelled.")
            messagebox.showinfo("Scan Cancelled", "The scan was cancelled before completion.")
            return

        self.results_tab.show_results(self.duplicates)
        self.tab_view.switch_tab("results")
        
        found_count = len(self.duplicates)
        if found_count > 0:
            messagebox.showinfo(
                "Scan Complete", 
                f"Found {found_count} duplicate groups.\nSelect files to delete or move."
            )
        else:
            messagebox.showinfo("Scan Complete", "No duplicates found!")

    def delete_selected(self):
        """Delete checked duplicate files with confirmation."""
        checked_files = self.results_tab.get_checked_files()
        
        if not checked_files:
            messagebox.showwarning("No Selection", "Please check the files you want to delete.")
            return
        
        if not messagebox.askyesno(
            "Confirm Delete", 
            f"Delete {len(checked_files)} selected file(s)?\n\nThis cannot be undone."
        ):
            return
        
        deleted_count, errors = delete_files(checked_files)
        
        # Show error summary if any
        if errors:
            error_msg = "\n".join(errors[:5])
            if len(errors) > 5:
                error_msg += f"\n... and {len(errors) - 5} more errors"
            messagebox.showwarning("Delete Errors", f"Some files could not be deleted:\n\n{error_msg}")
        
        messagebox.showinfo("Delete Complete", f"Successfully deleted {deleted_count} file(s).")
        
        # Rescan to refresh results
        if deleted_count > 0:
            self.start_scan()

    def move_selected(self):
        """Move checked duplicate files to destination."""
        checked_files = self.results_tab.get_checked_files()
        
        if not checked_files:
            messagebox.showwarning("No Selection", "Please check the files you want to move.")
            return
        
        dest_dir = filedialog.askdirectory(title="Select Destination Folder")
        if not dest_dir:
            return
        
        moved_count, errors = move_files(checked_files, dest_dir)
        
        # Show error summary if any
        if errors:
            error_msg = "\n".join(errors[:5])
            if len(errors) > 5:
                error_msg += f"\n... and {len(errors) - 5} more errors"
            messagebox.showwarning("Move Errors", f"Some files could not be moved:\n\n{error_msg}")
        
        messagebox.showinfo("Move Complete", f"Successfully moved {moved_count} file(s).")
        
        # Rescan to refresh results
        if moved_count > 0:
            self.start_scan()

    def export_csv(self):
        """Export duplicate report to CSV file."""
        if not self.duplicates:
            messagebox.showwarning("No Data", "No duplicates to export. Please run a scan first.")
            return
        success, message = export_duplicates_csv(self.duplicates)
        if success:
            messagebox.showinfo("Export Complete", message)
        else:
            messagebox.showerror("Export Error", message)
    
    def toggle_theme(self):
        """Toggle between light and dark mode and update UI."""
        import config
        import ui_components
        
        # Call toggle_dark_mode in config module
        new_mode = config.toggle_dark_mode()
        ctk.set_appearance_mode(new_mode)
        
        # Update COLORS in ui_components module
        ui_components.COLORS = config.COLORS
        
        # Destroy and recreate all widgets
        for widget in self.winfo_children():
            widget.destroy()
        
        # Recreate layout with updated colors from config
        self.sidebar = Sidebar(self)
        self.tab_view = TabView(self)
        self.scan_settings = None
        self.results_tab = None
        
        self.create_layout()
        
        # Update button text
        btn_text = "☀️ Light Mode" if new_mode == "dark" else "🌙 Dark Mode"
        self.sidebar.theme_btn.configure(text=btn_text)

if __name__ == "__main__":
    app = DuplicateFinderApp()
    app.mainloop()