import customtkinter as ctk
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
        self.textbox_preview.insert("end", "Scanning...
")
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
            self.textbox_preview.insert("end", "No files to move or all files are already organized.
")
            self.btn_apply.configure(state="disabled")
            return
            
        preview_text = f"Found {len(self.current_plan)} files to move.

"
        for op in self.current_plan:
            src_name = os.path.basename(op['src'])
            dest_folder = os.path.basename(os.path.dirname(op['dest']))
            preview_text += f"[{dest_folder}] <- {src_name}
"
            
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
                    
            summary = f"Operation complete.
Moved: {success_count}
Errors: {error_count}"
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
            self.textbox_preview.insert("end", "No duplicates found.
")
            return
            
        text = f"Found {len(dupes)} duplicate sets:\n\n"
        for i, group in enumerate(dupes):
            text += f"Set {i+1}:\n"
            for f in group:
                text += f" - {f}\n"
            text += "\n"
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
        
        lbl_info = ctk.CTkLabel(self, text="Edit rules in JSON format. Rules take priority over standard sorting.\nFormat: [{"condition": "name_contains", "value": "report", "destination": "Reports"}]")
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
