import tkinter as tk
from ui.theme import COLORS, SPACING
import ui.components as components


class DashboardGUI:
    def __init__(self, root):
        self.root = root
        self.main_frame = None

        self.build_screen()

    # function that builds the dashboard layout
    def build_screen(self):
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.create_navbar()

    # function that creates the top navigation bar
    def create_navbar(self):
        navbar = tk.Frame(self.main_frame, bg=COLORS["bg_secondary"], pady=12)
        navbar.pack(fill=tk.X)

        left_side = tk.Frame(navbar, bg=COLORS["bg_secondary"])
        left_side.pack(side=tk.LEFT)

        user_label = components.create_label(
            left_side,
            "Signed in as: user@example.com",
            font_key="body",
            fg_key="text_primary",
            bg_key="bg_secondary"
        )
        user_label.pack(side=tk.LEFT)

        history_button = components.create_button(
            left_side,  
            "History",
            width=12,
            bg_key="button_primary"
        )
        history_button.pack(side=tk.LEFT, padx=(20, 0))

        logout_button = components.create_button(
            navbar,
            "Logout",
            width=12,
            bg_key="button_red"
        )
        logout_button.pack(side=tk.RIGHT)