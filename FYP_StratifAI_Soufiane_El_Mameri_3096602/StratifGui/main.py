import tkinter as tk
import os
import sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ui.gui import StratifAIGUI

def main():
    # application starting point
    root = tk.Tk()
    app = StratifAIGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()