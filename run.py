import os
import sys

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

from src.main_app import AutoMergerProApp

if __name__ == '__main__':
    app = AutoMergerProApp()
    app.mainloop()