# Duplicate File Finder

A desktop app for scanning folders, finding duplicate files by content hash, and safely deleting or moving duplicates.

Built with Python + CustomTkinter for a modern UI, with multithreaded scanning for responsive performance.

## Features

- Fast duplicate detection using SHA256 hashes.
- Modern desktop UI with light and dark mode.
- Smart select mode (keeps one file per duplicate group).
- Delete or move selected duplicates.
- CSV export of scan results.
- Portable `.exe` packaging support for Windows.

## Prerequisites

- Python 3.10+ (tested on newer Python versions as well)
- Windows 10/11 (primary target)

## Setup

1. Clone the repository:

   ```bash
   git clone <your-repo-url>
   cd app
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install customtkinter
   ```

## Run the App

```bash
python app.py
```

## How to Use

1. Click **Add Folder** and add one or more directories.
2. Click **Start Scan**.
3. Review duplicate groups in the **Results** tab.
4. Use **Smart Select** to automatically select duplicates while keeping one file per group.
5. Choose:
   - **Delete** to permanently remove selected files, or
   - **Move** to move selected files into another folder.
6. Optionally click **Export CSV Report** from the sidebar.

## Project Structure

```text
app/
├─ app.py                 # Main application entrypoint
├─ config.py              # Theme and runtime constants
├─ file_handler.py        # Duplicate scan logic
├─ file_operations.py     # Delete/move/export actions
├─ ui_components.py       # UI widgets and layouts
├─ utils.py               # Shared helper functions
├─ docs/
│  └─ DARK_MODE_GUIDE.md
└─ scripts/
   └─ test_dark_mode.py
```

## Build a Portable EXE (Windows)

1. Install PyInstaller:

   ```bash
   pip install pyinstaller
   ```

2. Build:

   ```bash
   python -m PyInstaller --noconfirm --clean --windowed --name DuplicateFileFinder --onefile app.py
   ```

3. Output:
   - `dist/DuplicateFileFinder.exe`

## Notes

- Large scans may take time depending on disk speed and file count.
- Deleting files is irreversible; review selections before confirming.
- If Windows SmartScreen appears for unsigned binaries, use source run or sign the binary for trusted distribution.
