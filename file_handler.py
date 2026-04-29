# File operations and duplicate detection logic
import os
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from config import CHUNK_SIZE, MAX_WORKERS


def compute_hash(file_path, chunk_size=None):
    """Compute SHA256 hash of a file efficiently."""
    if chunk_size is None:
        chunk_size = CHUNK_SIZE
    
    sha256 = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                sha256.update(chunk)
        return sha256.hexdigest()
    except (PermissionError, FileNotFoundError, OSError):
        return None


def get_file_info(path):
    """Get file size and modification time safely."""
    try:
        size = os.path.getsize(path)
        modified = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(path)))
        return size, modified
    except (OSError, ValueError):
        return 0, "Unknown"


def find_duplicates(directories, progress_callback, cancel_flag):
    """
    Find duplicate files across multiple directories using multi-threading.
    
    Args:
        directories: List of directory paths to scan
        progress_callback: Function to call with progress updates (current, total, remaining)
        cancel_flag: Function that returns True if scan should be cancelled
    
    Returns:
        Dictionary mapping file hashes to lists of (path, size, modified) tuples
    """
    hash_map = {}
    all_files = []
    
    # Collect all files efficiently
    for directory in directories:
        if not os.path.isdir(directory):
            continue
        for root, _, files in os.walk(directory):
            all_files.extend(os.path.join(root, file) for file in files)

    total_files = len(all_files)
    start_time = time.time()

    def process_file(file_path):
        """Process a single file and return its hash info."""
        if cancel_flag():
            return None
        file_hash = compute_hash(file_path)
        if file_hash:
            size, modified = get_file_info(file_path)
            return file_hash, file_path, size, modified
        return None

    # Process files with thread pool
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for idx, res in enumerate(executor.map(process_file, all_files), start=1):
            if cancel_flag():
                break
            if res:
                file_hash, file_path, size, modified = res
                hash_map.setdefault(file_hash, []).append((file_path, size, modified))
            
            # Calculate remaining time more efficiently
            elapsed = time.time() - start_time
            remaining = (elapsed / idx) * (total_files - idx) if total_files > 0 else 0
            progress_callback(idx, total_files, remaining)

    # Return only duplicates
    return {h: paths for h, paths in hash_map.items() if len(paths) > 1}
