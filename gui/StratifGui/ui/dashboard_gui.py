import tkinter as tk
from tkinter import ttk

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
        self.create_body()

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

    # function that creates the dashboard body area
    def create_body(self):
        body_frame = tk.Frame(self.main_frame, bg=COLORS["bg_primary"])
        body_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(10, 20))

        self.create_left_panel(body_frame)

    # function that creates the left side panel
    def create_left_panel(self, master):
        left_panel = tk.Frame(
            master,
            bg=COLORS["bg_secondary"],
            width=260,
            relief="groove",
            borderwidth=1
        )
        left_panel.pack(side=tk.LEFT, fill=tk.Y)
        left_panel.pack_propagate(False)

        self.create_file_selection_section(left_panel)
        self.create_model_selection_section(left_panel)

    
    # function that creates the file selection 
    def create_file_selection_section(self, master):
        section_frame = tk.Frame(master)
        section_frame.pack(fill=tk.X, padx=15, pady=15)

        section_title = components.create_label(
            section_frame,
            "File Selection",
            font_key="heading"
        )
        section_title.pack(anchor="w", pady=(0, 10))

        selected_file_label = components.create_label(
            section_frame,
            "No file selected",
            font_key="small",
            fg_key="text_secondary"
        )
        selected_file_label.pack(anchor="w", pady=(0, 10))

        browse_button = components.create_button(
            section_frame,
            "Browse Files",
            width=18,
            bg_key="button_secondary"
        )
        browse_button.pack(fill=tk.X)
    
    # function that creates the model selection section
    def create_model_selection_section(self, master):
        section_frame = tk.Frame(master, bg=COLORS["bg_secondary"])
        section_frame.pack(fill=tk.X, padx=15, pady=(10, 15))

        section_title = components.create_label(
            section_frame,
            "Model Selection",
            font_key="heading",
            bg_key="bg_secondary"
        )
        section_title.pack(anchor="w", pady=(0, 10))

        model_label = components.create_label(
            section_frame,
            "Select model",
            font_key="small",
            fg_key="text_secondary",
            bg_key="bg_secondary"
        )
        model_label.pack(anchor="w", pady=(0, 5))

        selected_model = tk.StringVar()

        model_dropdown = ttk.Combobox(
            section_frame,
            textvariable=selected_model,
            values=["XGBoost", "LightGBM"],
            state="readonly"
        )
        model_dropdown.pack(fill=tk.X)