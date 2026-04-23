# ui/gui.py

import tkinter as tk
from ui.theme import WINDOW_TITLE, WINDOW_AUTH_SIZE, WINDOW_RESIZABLE_X, WINDOW_RESIZABLE_Y, COLORS
from ui.auth_gui import AuthGUI


class StratifAIGUI:

    def __init__(self, root):
        self.root = root
        self.current_screen = None

        self.setup_window()
        self.show_auth_screen()

    # apply the main window settings
    def setup_window(self):
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_AUTH_SIZE)
        self.root.resizable(WINDOW_RESIZABLE_X, WINDOW_RESIZABLE_Y)
        self.root.configure(bg=COLORS["bg_primary"])

    # function used to remove all widgets from the current window
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # loads the auth screen
    def show_auth_screen(self):
        self.clear_screen()
        self.current_screen = "auth"
        self.auth_screen = AuthGUI(self.root)