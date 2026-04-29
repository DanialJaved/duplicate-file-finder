# Application Configuration and Constants
APP_VERSION = "v1.0.0"
CREATOR = "Created by Danial404"
APP_TITLE = "Duplicate File Finder"
WINDOW_SIZE = "1400x900"

# UI Theme settings - supports "light" and "dark"
APPEARANCE_MODE = "light"  # Change to "dark" for dark mode
COLOR_THEME = "blue"

# Modern Color Palette (Light Mode - inspired by Apple/Google)
COLORS_LIGHT = {
    "primary_blue": "#0A84FF",
    "primary_blue_hover": "#0071E3",
    "secondary_green": "#34C759",
    "secondary_green_hover": "#30B84B",
    "danger_red": "#FF3B30",
    "danger_red_hover": "#E60012",
    "accent_purple": "#5856D6",
    "accent_purple_hover": "#4C51C9",
    "neutral_gray": "#8E8E93",
    "neutral_gray_hover": "#707070",
    
    # Background colors
    "bg_white": "#FFFFFF",
    "bg_light_gray": "#F2F2F7",
    "bg_lighter_gray": "#F7F7F7",
    
    # Text colors - HIGH CONTRAST for readability
    "text_primary": "#000000",      # Pure black for maximum readability
    "text_secondary": "#444444",    # Dark gray
    "text_tertiary": "#666666",     # Medium gray (for less important text)
    "text_disabled": "#999999",     # Light gray for disabled text
    
    # Borders
    "border_light": "#E8E8E8",
    "border_subtle": "#D1D1D6",
}

# Dark Mode Color Palette
COLORS_DARK = {
    "primary_blue": "#0A84FF",
    "primary_blue_hover": "#4DA3FF",
    "secondary_green": "#34C759",
    "secondary_green_hover": "#5FC778",
    "danger_red": "#FF453A",
    "danger_red_hover": "#FF6961",
    "accent_purple": "#5856D6",
    "accent_purple_hover": "#7B79E8",
    "neutral_gray": "#8E8E93",
    "neutral_gray_hover": "#A7A7B0",
    
    # Background colors
    "bg_white": "#1C1C1E",          # Dark background
    "bg_light_gray": "#2C2C2E",     # Slightly lighter dark background
    "bg_lighter_gray": "#3A3A3C",   # Even lighter for cards
    
    # Text colors - HIGH CONTRAST for readability in dark mode
    "text_primary": "#FFFFFF",      # Pure white
    "text_secondary": "#E5E5EA",    # Light gray
    "text_tertiary": "#EBEBF0",     # Very light gray for less important
    "text_disabled": "#8E8E93",     # Medium gray for disabled
    
    # Borders
    "border_light": "#3A3A3C",
    "border_subtle": "#545458",
}

# Select active color palette based on appearance mode
COLORS = COLORS_DARK if APPEARANCE_MODE == "dark" else COLORS_LIGHT

# Function to toggle dark mode - updates both module and customtkinter
def toggle_dark_mode(app_instance=None):
    """Toggle between light and dark mode. Returns the new mode."""
    global APPEARANCE_MODE, COLORS
    APPEARANCE_MODE = "dark" if APPEARANCE_MODE == "light" else "light"
    COLORS = COLORS_DARK if APPEARANCE_MODE == "dark" else COLORS_LIGHT
    
    # Update customtkinter appearance
    import customtkinter as ctk
    ctk.set_appearance_mode(APPEARANCE_MODE)
    
    return APPEARANCE_MODE

def set_appearance_mode(mode, app_instance=None):
    """Set appearance mode to 'light' or 'dark'. Returns success status."""
    global APPEARANCE_MODE, COLORS
    if mode not in ["light", "dark"]:
        return False
    
    APPEARANCE_MODE = mode
    COLORS = COLORS_DARK if APPEARANCE_MODE == "dark" else COLORS_LIGHT
    
    # Update customtkinter appearance
    import customtkinter as ctk
    ctk.set_appearance_mode(mode)
    
    return True

def get_colors():
    """Get current color palette."""
    return COLORS

# Color scheme for alternating rows
ALTERNATING_COLORS = ["#f0f8ff", "#e6f7ff"]

# File processing settings
CHUNK_SIZE = 8192
MAX_WORKERS = 8
