# File management operations (delete, move, export)
import os
import csv
import shutil


def delete_files(file_paths):
    """Delete multiple files and return count of successfully deleted files."""
    deleted_count = 0
    errors = []
    
    for path in file_paths:
        if not os.path.exists(path):
            continue
        try:
            os.remove(path)
            deleted_count += 1
        except (OSError, PermissionError) as e:
            errors.append(f"Error deleting {os.path.basename(path)}: {str(e)[:50]}")
    
    return deleted_count, errors


def move_files(file_paths, destination_dir):
    """Move multiple files to destination directory, handling conflicts."""
    if not os.path.isdir(destination_dir):
        return 0, ["Destination directory does not exist"]
    
    moved_count = 0
    errors = []
    
    for path in file_paths:
        if not os.path.exists(path):
            continue
        try:
            dest_path = os.path.join(destination_dir, os.path.basename(path))
            # Handle file conflicts by renaming
            if os.path.exists(dest_path):
                base, ext = os.path.splitext(os.path.basename(path))
                counter = 1
                while os.path.exists(dest_path):
                    dest_path = os.path.join(destination_dir, f"{base}_{counter}{ext}")
                    counter += 1
            shutil.move(path, dest_path)
            moved_count += 1
        except (OSError, PermissionError) as e:
            errors.append(f"Error moving {os.path.basename(path)}: {str(e)[:50]}")
    
    return moved_count, errors


def export_duplicates_csv(duplicates, filename="duplicate_report.csv"):
    """Export duplicate report to CSV file."""
    if not duplicates:
        return False, "No duplicates to export"
    
    try:
        with open(filename, "w", newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Group', 'File Name', 'Size (bytes)', 'Modified', 'Full Path'])
            
            for group_num, (_, paths) in enumerate(duplicates.items(), start=1):
                for path, size, modified in paths:
                    writer.writerow([group_num, os.path.basename(path), size, modified, path])
        
        return True, f"Report saved as {os.path.abspath(filename)}"
    except (OSError, IOError) as e:
        return False, f"Error exporting CSV: {str(e)}"
