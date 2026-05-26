import json
import os
from utils.logger import get_logger

logger = get_logger(__name__)
CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "rules": [],
    "exclusions": {
        "folders": [".git", "node_modules", "venv", "__pycache__"],
        "extensions": [".tmp", ".log"]
    },
    "categories": {
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".bmp"],
        "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".csv"],
        "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv"],
        "Audio": [".mp3", ".wav", ".flac", ".aac"],
        "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
        "SourceCode": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".go", ".rs"]
    },
    "size_thresholds": {
        "small_mb": 5,
        "medium_mb": 50
    }
}

class ConfigManager:
    def __init__(self):
        self.config = self.load_config()

    def load_config(self):
        if not os.path.exists(CONFIG_FILE):
            self.save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Config file corrupted: {e}. Resetting to defaults.")
            self.save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG

    def save_config(self, config_data=None):
        if config_data is None:
            config_data = self.config
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(config_data, f, indent=4)
        except Exception as e:
            logger.error(f"Error saving config: {e}")

    def get(self, key, default=None):
        return self.config.get(key, default)
