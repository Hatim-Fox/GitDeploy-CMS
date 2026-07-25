import os
from pathlib import Path

# Base directory for storing application data
APP_DATA_DIR = Path.home() / ".gitcms"

# Files
PROJECTS_FILE = APP_DATA_DIR / "projects.json"
SETTINGS_FILE = APP_DATA_DIR / "settings.json"

# Ensure directories exist
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
