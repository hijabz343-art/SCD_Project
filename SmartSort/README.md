# SmartSort File Organizer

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
