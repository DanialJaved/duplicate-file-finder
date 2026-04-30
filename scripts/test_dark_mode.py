#!/usr/bin/env python3
"""
Quick test script to verify dark mode works correctly.
This starts the app in dark mode to test the color scheme.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config

# Monkey-patch config to start in dark mode
config.APPEARANCE_MODE = "dark"
config.COLORS = config.COLORS_DARK

# Now run the app
from app import DuplicateFinderApp


if __name__ == "__main__":
    app = DuplicateFinderApp()
    app.mainloop()
