# Dark Mode Guide

This project supports both light and dark themes using `customtkinter` plus app-specific color palettes.

## Theme Behavior

- Theme mode is tracked in `config.py` via `APPEARANCE_MODE`.
- Active palette is exposed through `COLORS`.
- UI components read from `COLORS` for consistent styling.
- The sidebar theme toggle switches between light and dark and redraws the UI.

## Start in Dark Mode

Edit `config.py`:

```python
APPEARANCE_MODE = "dark"
```

Then run:

```bash
python app.py
```

## Test Dark Mode Quickly

Use the helper script:

```bash
python scripts/test_dark_mode.py
```

## Color Accessibility

- Light mode uses high-contrast dark text on light backgrounds.
- Dark mode uses high-contrast light text on dark backgrounds.
- Buttons and states preserve contrast across modes.

## Troubleshooting

- If custom styles look stale after switching themes, restart the app.
- Ensure `customtkinter` is installed in the active environment.
