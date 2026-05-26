import os
from datetime import datetime
from core.rules import RuleEngine

class Organizer:
    def __init__(self, config):
        self.config = config
        self.categories = config.get("categories", {})
        self.rules_engine = RuleEngine(config.get("rules", []))
        self.size_thresholds = config.get("size_thresholds", {"small_mb": 5, "medium_mb": 50})
        
    def categorize_by_extension(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        for category, extensions in self.categories.items():
            if ext in extensions:
                return category
        return "Others"
        
    def categorize_by_date(self, file_path, use_mtime=True):
        try:
            timestamp = os.path.getmtime(file_path) if use_mtime else os.path.getctime(file_path)
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime("%Y-%m")
        except Exception:
            return "UnknownDate"
            
    def categorize_by_size(self, file_path):
        try:
            size_mb = os.path.getsize(file_path) / (1024 * 1024)
            if size_mb < self.size_thresholds.get("small_mb", 5):
                return "Small"
            elif size_mb < self.size_thresholds.get("medium_mb", 50):
                return "Medium"
            else:
                return "Large"
        except Exception:
            return "UnknownSize"

    def plan_organization(self, files, base_dir, method="extension"):
        plan = []
        for file in files:
            dest_folder = self.rules_engine.apply_rules(file)
            
            if not dest_folder:
                if method == "extension":
                    dest_folder = self.categorize_by_extension(file)
                elif method == "date":
                    dest_folder = self.categorize_by_date(file)
                elif method == "size":
                    dest_folder = self.categorize_by_size(file)
                else:
                    dest_folder = "Others"
                    
            dest_path = os.path.join(base_dir, dest_folder, os.path.basename(file))
            if file != dest_path:
                plan.append({"src": file, "dest": dest_path})
                
        return plan
