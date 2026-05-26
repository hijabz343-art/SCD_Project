import os
from datetime import datetime

class RuleEngine:
    def __init__(self, rules):
        self.rules = rules

    def apply_rules(self, file_path):
        filename = os.path.basename(file_path)
        
        for rule in self.rules:
            condition = rule.get("condition")
            value = rule.get("value")
            dest = rule.get("destination")
            
            if not condition or not value or not dest:
                continue
                
            if condition == "name_contains":
                if str(value).lower() in filename.lower():
                    return dest
            elif condition == "older_than_days":
                try:
                    days = int(value)
                    mtime = os.path.getmtime(file_path)
                    file_age_days = (datetime.now().timestamp() - mtime) / (24 * 3600)
                    if file_age_days > days:
                        return dest
                except Exception:
                    pass
            elif condition == "extension_is":
                if filename.lower().endswith(str(value).lower()):
                    return dest
                    
        return None
