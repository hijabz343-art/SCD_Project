import os
import shutil
import json
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)

class FileOperation:
    def __init__(self):
        self.history = []
        self.log_file = "activity_log.json"
        self._load_history()

    def _load_history(self):
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, 'r') as f:
                    self.history = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load history: {e}")

    def _save_history(self):
        try:
            with open(self.log_file, 'w') as f:
                json.dump(self.history, f, indent=4)
        except Exception as e:
            logger.error(f"Failed to save history: {e}")

    def move_file(self, src, dest):
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.move(src, dest)
            logger.info(f"Moved {src} to {dest}")
            self.history.append({
                "timestamp": datetime.now().isoformat(),
                "src": src,
                "dest": dest,
                "action": "move"
            })
            self._save_history()
            return True
        except PermissionError:
            logger.warning(f"Permission denied: {src}")
            return False
        except FileNotFoundError:
            logger.error(f"File not found: {src}")
            return False
        except OSError as e:
            if e.errno == 28: # No space left on device
                logger.error(f"Disk full during move: {e}")
                raise
            logger.error(f"OS error moving {src} to {dest}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error moving {src} to {dest}: {e}")
            return False

    def undo_last_operation(self, batch_size=None):
        if not self.history:
            return 0
        count = 0
        to_undo = self.history[-batch_size:] if batch_size else self.history
        for op in reversed(to_undo):
            if op['action'] == 'move':
                src = op['dest']
                dest = op['src']
                if os.path.exists(src):
                    try:
                        os.makedirs(os.path.dirname(dest), exist_ok=True)
                        shutil.move(src, dest)
                        count += 1
                        logger.info(f"Undo move: {src} -> {dest}")
                    except Exception as e:
                        logger.error(f"Undo failed for {src}: {e}")
        
        if batch_size:
            self.history = self.history[:-batch_size]
        else:
            self.history = []
        self._save_history()
        return count
        
    def export_log(self, format="csv", dest_path="activity_log_export.csv"):
        if format == "csv":
            import csv
            try:
                with open(dest_path, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=["timestamp", "src", "dest", "action"])
                    writer.writeheader()
                    writer.writerows(self.history)
                logger.info(f"Log exported to {dest_path}")
            except Exception as e:
                logger.error(f"Export failed: {e}")
