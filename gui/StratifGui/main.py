# main.py

import tkinter as tk
from ui.gui import StratifAIGUI

def main():
    # application starting point
    root = tk.Tk()
    app = StratifAIGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
