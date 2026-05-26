import os

project_dir = r"c:\Users\Owner\Desktop\Antigravity\Project\SmartSort"
os.makedirs(project_dir, exist_ok=True)

files = {
    "utils/__init__.py": "",
    "core/__init__.py": "",
    "gui/__init__.py": "",
    "tests/__init__.py": "",
    "requirements.txt": "customtkinter\npytest\npyinstaller\n",
    "README.md": """# SmartSort File Organizer

SmartSort is a desktop application developed using Python and advanced Tkinter (`customtkinter`) that automatically scans, categorizes, and organizes files within a user-selected folder. 

## Features
- **Automatic Sorting**: By extension, creation/modification date, or size.
- **Custom Rules Engine**: Define specific matching conditions (name contains, older than, etc.).
- **Dry-Run Preview**: Safely preview changes before any files are moved.
- **Undo System**: One-click undo to reverse the last operation.
- **Duplicate Detector**: Finds duplicate files based on name and size.
- **Logging & Export**: Complete activity log that can be exported.
- **Robust Exception Handling**: Gracefully handles permissions, disk space, and missing files.

## Project Architecture
- `core/`: Core business logic (scanner, organizer, file operations, rules, duplicates).
- `gui/`: Graphical user interface using `customtkinter`.
- `utils/`: Configuration and logging utilities.
- `tests/`: Automated test suite using `pytest`.
""",
    "utils/logger.py": """import logging
import os
from datetime import datetime

LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

log_filename = datetime.now().strftime("%Y-%m-%d") + "_smartsort.log"
log_filepath = os.path.join(LOG_DIR, log_filename)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filepath),
        logging.StreamHandler()
    ]
)

def get_logger(name):
    return logging.getLogger(name)
""",
    "utils/config.py": """import json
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
""",
    "core/file_op.py": """import os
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
""",
    "core/scanner.py": """import os
from utils.logger import get_logger

logger = get_logger(__name__)

def scan_directory(directory, exclusions=None):
    if exclusions is None:
        exclusions = {"folders": [], "extensions": []}
        
    files_found = []
    
    try:
        for root, dirs, files in os.walk(directory):
            dirs[:] = [d for d in dirs if d not in exclusions.get("folders", [])]
            
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in exclusions.get("extensions", []):
                    continue
                files_found.append(os.path.join(root, file))
    except Exception as e:
        logger.error(f"Error scanning directory {directory}: {e}")
        
    return files_found
""",
    "core/rules.py": """import os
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
""",
    "core/organizer.py": """import os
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
""",
    "core/duplicate.py": """import os
from utils.logger import get_logger

logger = get_logger(__name__)

def find_duplicates(files):
    size_dict = {}
    for f in files:
        try:
            size = os.path.getsize(f)
            if size in size_dict:
                size_dict[size].append(f)
            else:
                size_dict[size] = [f]
        except Exception as e:
            logger.error(f"Error getting size of {f}: {e}")

    duplicates = []
    for size, paths in size_dict.items():
        if len(paths) > 1:
            name_dict = {}
            for p in paths:
                name = os.path.basename(p)
                if name in name_dict:
                    name_dict[name].append(p)
                else:
                    name_dict[name] = [p]
            
            for name, same_name_paths in name_dict.items():
                if len(same_name_paths) > 1:
                    duplicates.append(same_name_paths)
                    
    return duplicates
""",
    "gui/app.py": """import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import os
import json
import sys

# Ensure the parent directory (project root) is in the system path so absolute imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.config import ConfigManager
from core.scanner import scan_directory
from core.organizer import Organizer
from core.file_op import FileOperation
from core.duplicate import find_duplicates
from utils.logger import get_logger

logger = get_logger(__name__)

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class SmartSortApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("SmartSort File Organizer")
        self.geometry("900x650")
        
        self.config_mgr = ConfigManager()
        self.file_op = FileOperation()
        self.current_plan = []
        self.selected_folder = ""
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.setup_sidebar()
        self.setup_main_area()
        
    def setup_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="SmartSort", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 20))
        
        self.btn_browse = ctk.CTkButton(self.sidebar_frame, text="Select Folder", command=self.browse_folder)
        self.btn_browse.grid(row=1, column=0, padx=20, pady=10)
        
        self.sort_method_var = ctk.StringVar(value="extension")
        
        self.lbl_sort = ctk.CTkLabel(self.sidebar_frame, text="Sort By:", font=ctk.CTkFont(weight="bold"))
        self.lbl_sort.grid(row=2, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.radio_ext = ctk.CTkRadioButton(self.sidebar_frame, text="Extension", variable=self.sort_method_var, value="extension")
        self.radio_ext.grid(row=3, column=0, padx=20, pady=5, sticky="w")
        
        self.radio_date = ctk.CTkRadioButton(self.sidebar_frame, text="Date", variable=self.sort_method_var, value="date")
        self.radio_date.grid(row=4, column=0, padx=20, pady=5, sticky="w")
        
        self.radio_size = ctk.CTkRadioButton(self.sidebar_frame, text="Size", variable=self.sort_method_var, value="size")
        self.radio_size.grid(row=5, column=0, padx=20, pady=5, sticky="w")
        
        self.btn_undo = ctk.CTkButton(self.sidebar_frame, text="Undo Last", command=self.undo_last, fg_color="#A83232", hover_color="#8B0000")
        self.btn_undo.grid(row=6, column=0, padx=20, pady=20)
        
        self.btn_rules = ctk.CTkButton(self.sidebar_frame, text="Manage Rules", command=self.open_rules_window, fg_color="#3B82F6", hover_color="#2563EB")
        self.btn_rules.grid(row=7, column=0, padx=20, pady=10)
        
        self.btn_export = ctk.CTkButton(self.sidebar_frame, text="Export Log", command=self.export_log, fg_color="#4B5563", hover_color="#374151")
        self.btn_export.grid(row=9, column=0, padx=20, pady=20)

    def setup_main_area(self):
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(2, weight=1)
        
        self.lbl_status = ctk.CTkLabel(self.main_frame, text="No folder selected.", font=ctk.CTkFont(size=16))
        self.lbl_status.grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        self.top_action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.top_action_frame.grid(row=1, column=0, padx=20, pady=0, sticky="ew")
        
        self.btn_scan = ctk.CTkButton(self.top_action_frame, text="Scan & Preview", command=self.scan_and_preview, state="disabled")
        self.btn_scan.pack(side="left", padx=(0, 10))
        
        self.btn_dupes = ctk.CTkButton(self.top_action_frame, text="Find Duplicates", command=self.find_dupes, state="disabled", fg_color="#8B5CF6", hover_color="#7C3AED")
        self.btn_dupes.pack(side="left")
        
        self.textbox_preview = ctk.CTkTextbox(self.main_frame, font=ctk.CTkFont(family="Consolas", size=12))
        self.textbox_preview.grid(row=2, column=0, padx=20, pady=15, sticky="nsew")
        
        self.bottom_action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.bottom_action_frame.grid(row=3, column=0, padx=20, pady=10, sticky="e")
        
        self.btn_apply = ctk.CTkButton(self.bottom_action_frame, text="Apply Changes", command=self.apply_changes, state="disabled", fg_color="#10B981", hover_color="#059669")
        self.btn_apply.pack(side="right")

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.selected_folder = folder
            self.lbl_status.configure(text=f"Selected: {folder}")
            self.btn_scan.configure(state="normal")
            self.btn_dupes.configure(state="normal")
            self.textbox_preview.delete("1.0", "end")
            self.current_plan = []
            self.btn_apply.configure(state="disabled")

    def scan_and_preview(self):
        if not self.selected_folder:
            return
            
        self.textbox_preview.delete("1.0", "end")
        self.textbox_preview.insert("end", "Scanning...\n")
        self.update()
        
        def run_scan():
            exclusions = self.config_mgr.get("exclusions", {})
            files = scan_directory(self.selected_folder, exclusions)
            organizer = Organizer(self.config_mgr.config)
            
            method = self.sort_method_var.get()
            self.current_plan = organizer.plan_organization(files, self.selected_folder, method)
            
            self.after(0, self.show_preview)
            
        threading.Thread(target=run_scan).start()
        
    def show_preview(self):
        self.textbox_preview.delete("1.0", "end")
        if not self.current_plan:
            self.textbox_preview.insert("end", "No files to move or all files are already organized.\n")
            self.btn_apply.configure(state="disabled")
            return
            
        preview_text = f"Found {len(self.current_plan)} files to move.\n\n"
        for op in self.current_plan:
            src_name = os.path.basename(op['src'])
            dest_folder = os.path.basename(os.path.dirname(op['dest']))
            preview_text += f"[{dest_folder}] <- {src_name}\n"
            
        self.textbox_preview.insert("end", preview_text)
        self.btn_apply.configure(state="normal")

    def apply_changes(self):
        if not self.current_plan:
            return
            
        if not messagebox.askyesno("Confirm", f"Are you sure you want to move {len(self.current_plan)} files?"):
            return
            
        self.btn_apply.configure(state="disabled")
        self.btn_scan.configure(state="disabled")
        
        def run_moves():
            success_count = 0
            error_count = 0
            
            for op in self.current_plan:
                try:
                    res = self.file_op.move_file(op['src'], op['dest'])
                    if res:
                        success_count += 1
                    else:
                        error_count += 1
                except Exception as e:
                    if isinstance(e, OSError) and e.errno == 28: # Disk full
                        messagebox.showerror("Error", "Disk full! Halting operations.")
                        break
                    error_count += 1
                    
            summary = f"Operation complete.\nMoved: {success_count}\nErrors: {error_count}"
            self.after(0, lambda: messagebox.showinfo("Summary", summary))
            self.after(0, self.scan_and_preview)
            self.after(0, lambda: self.btn_scan.configure(state="normal"))
            
        threading.Thread(target=run_moves).start()

    def undo_last(self):
        if not self.file_op.history:
            messagebox.showinfo("Undo", "No operations to undo.")
            return
            
        if messagebox.askyesno("Undo", "Reverse the last operations?"):
            count = self.file_op.undo_last_operation(batch_size=len(self.current_plan) if self.current_plan else 100)
            messagebox.showinfo("Undo", f"Reversed {count} file movements.")
            self.scan_and_preview()

    def find_dupes(self):
        if not self.selected_folder:
            return
            
        files = scan_directory(self.selected_folder)
        dupes = find_duplicates(files)
        
        self.textbox_preview.delete("1.0", "end")
        if not dupes:
            self.textbox_preview.insert("end", "No duplicates found.\n")
            return
            
        text = f"Found {len(dupes)} duplicate sets:\\n\\n"
        for i, group in enumerate(dupes):
            text += f"Set {i+1}:\\n"
            for f in group:
                text += f" - {f}\\n"
            text += "\\n"
        self.textbox_preview.insert("end", text)

    def open_rules_window(self):
        RulesWindow(self, self.config_mgr)
        
    def export_log(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if file_path:
            self.file_op.export_log("csv", file_path)
            messagebox.showinfo("Export", f"Log exported to {file_path}")

class RulesWindow(ctk.CTkToplevel):
    def __init__(self, parent, config_mgr):
        super().__init__(parent)
        self.title("Manage Rules")
        self.geometry("600x450")
        self.config_mgr = config_mgr
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        lbl_info = ctk.CTkLabel(self, text="Edit rules in JSON format. Rules take priority over standard sorting.\\nFormat: [{\"condition\": \"name_contains\", \"value\": \"report\", \"destination\": \"Reports\"}]")
        lbl_info.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        self.textbox = ctk.CTkTextbox(self, font=ctk.CTkFont(family="Consolas", size=13))
        self.textbox.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        rules = self.config_mgr.get("rules", [])
        self.textbox.insert("1.0", json.dumps(rules, indent=4))
        
        self.btn_save = ctk.CTkButton(self, text="Save Rules", command=self.save_rules, fg_color="#10B981", hover_color="#059669")
        self.btn_save.grid(row=2, column=0, padx=20, pady=20)
        
    def save_rules(self):
        content = self.textbox.get("1.0", "end").strip()
        try:
            rules = json.loads(content)
            if not isinstance(rules, list):
                raise ValueError("Rules must be a JSON list.")
            self.config_mgr.config["rules"] = rules
            self.config_mgr.save_config()
            messagebox.showinfo("Success", "Rules saved successfully.")
            self.destroy()
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Invalid JSON format.")
            self.textbox.configure(border_color="red")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            self.textbox.configure(border_color="red")

if __name__ == "__main__":
    app = SmartSortApp()
    app.mainloop()
""",
    "main.py": """import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from gui.app import SmartSortApp

if __name__ == "__main__":
    app = SmartSortApp()
    app.mainloop()
""",
    "tests/test_core.py": """import os
import pytest
from core.organizer import Organizer
from core.rules import RuleEngine
from core.duplicate import find_duplicates

@pytest.fixture
def default_config():
    return {
        "rules": [
            {"name": "TestRule", "condition": "name_contains", "value": "invoice", "destination": "Finance"}
        ],
        "categories": {
            "Images": [".jpg", ".png"],
            "Documents": [".pdf", ".txt"]
        },
        "size_thresholds": {
            "small_mb": 5,
            "medium_mb": 50
        }
    }

def test_categorize_by_extension(default_config):
    organizer = Organizer(default_config)
    assert organizer.categorize_by_extension("test.jpg") == "Images"
    assert organizer.categorize_by_extension("doc.pdf") == "Documents"
    assert organizer.categorize_by_extension("unknown.xyz") == "Others"

def test_rules_engine(default_config):
    rules = default_config["rules"]
    engine = RuleEngine(rules)
    
    assert engine.apply_rules("my_invoice_2023.pdf") == "Finance"
    assert engine.apply_rules("regular_file.txt") is None

def test_find_duplicates(tmp_path):
    file1 = tmp_path / "file1.txt"
    dir1 = tmp_path / "dir1"
    dir1.mkdir()
    file2 = dir1 / "file1.txt"
    
    file1.write_text("duplicate content")
    file2.write_text("duplicate content")
    
    file3 = tmp_path / "file3.txt"
    file3.write_text("unique content")
    
    files = [str(file1), str(file2), str(file3)]
    
    dupes = find_duplicates(files)
    assert len(dupes) == 1
    assert len(dupes[0]) == 2
""",
    "tests/test_file_op.py": """import os
import pytest
from core.file_op import FileOperation

def test_move_and_undo(tmp_path):
    src_dir = tmp_path / "src"
    dest_dir = tmp_path / "dest"
    src_dir.mkdir()
    
    test_file = src_dir / "test.txt"
    test_file.write_text("hello world")
    
    dest_file = dest_dir / "test.txt"
    
    file_op = FileOperation()
    file_op.log_file = str(tmp_path / "test_log.json")
    
    assert file_op.move_file(str(test_file), str(dest_file)) == True
    assert not test_file.exists()
    assert dest_file.exists()
    
    count = file_op.undo_last_operation(batch_size=1)
    assert count == 1
    assert test_file.exists()
    assert not dest_file.exists()
"""
}

for path, content in files.items():
    full_path = os.path.join(project_dir, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)

print(f"Successfully generated project in {project_dir}")
