import tkinter as tk
from ui.theme import COLORS

from ui.theme import COLORS, SPACING
import ui.components as components

class HistoryGUI:
    def __init__(self, root, dashboard_navigation=None, logout_action = None):
        self.root = root
        self.main_frame = None
        self.dashboard_navigation = dashboard_navigation
        self.logout_action = logout_action

        self.build_screen()

    def build_screen(self):
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        # create the nav bar
        self.create_navbar()

    # function that creates the top navigation bar
    def create_navbar(self):
        navbar = tk.Frame(self.main_frame, bg=COLORS["bg_secondary"], pady=12)
        navbar.pack(fill=tk.X)

        left_side = tk.Frame(navbar, bg=COLORS["bg_secondary"])
        left_side.pack(side=tk.LEFT)
        # label to show which user is currently logged in
        user_label = components.create_label(
            left_side,
            "Signed in as: user@example.com",
            font_key="body",
            fg_key="text_primary",
            bg_key="bg_secondary"
        )
        user_label.pack(side=tk.LEFT)
        # button to navigate back to the dashboard
        dashboard_button = components.create_button(
            left_side,  
            "Dashboard",
            width=12,
            bg_key="button_primary",
            command=self.dashboard_navigation
        )
        dashboard_button.pack(side=tk.LEFT, padx=(20, 0))
        # button to logout the user
        logout_button = components.create_button(
            navbar,
            "Logout",
            width=12,
            bg_key="button_red",
            command=self.logout_action
        )
        logout_button.pack(side=tk.RIGHT)