#!/usr/bin/env python3
"""
Quick test script to verify dark mode works correctly.
This starts the app in dark mode to test the color scheme.
"""

# Monkey-patch config to start in dark mode
import config
config.APPEARANCE_MODE = "dark"
config.COLORS = config.COLORS_DARK

# Now run the app
from app import DuplicateFinderApp

if __name__ == "__main__":
    app = DuplicateFinderApp()
    app.mainloop()
