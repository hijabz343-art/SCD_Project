import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from gui.app import SmartSortApp

if __name__ == "__main__":
    app = SmartSortApp()
    app.mainloop()
