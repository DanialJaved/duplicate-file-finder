# Utility functions for common operations
import os
import subprocess
from tkinter import messagebox


def open_file(file_path):
    """Open a file with the default application."""
    try:
        if os.name == 'nt':
            os.startfile(file_path)
        elif os.name == 'posix':
            subprocess.call(('xdg-open', file_path))
        return True, "File opened"
    except Exception as e:
        return False, f"Cannot open file: {e}"


def format_time(remaining_seconds):
    """Format remaining seconds into minutes and seconds."""
    mins, secs = divmod(int(remaining_seconds), 60)
    return f"{mins}m {secs}s"


def get_file_name(path):
    """Extract filename from path."""
    return os.path.basename(path)
