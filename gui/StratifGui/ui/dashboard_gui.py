import tkinter as tk
from tkinter import ttk

from ui.theme import COLORS, SPACING
import ui.components as components
from utils.file_handler import select_file


class DashboardGUI:
    def __init__(self, root, trade_history_navigation = NotImplemented, logout_action = None):
        self.root = root
        self.main_frame = None
        self.trade_history_navigation = trade_history_navigation
        self.logout_action = logout_action

        self.selected_file_path = None
        self.selected_file_label = None
        self.file_message_label = None

        self.build_screen()

    # function that builds the dashboard layout
    def build_screen(self):
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        # create the nav bar
        self.create_navbar()
        # create the main dashboard body
        self.create_body()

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
        # button to navigate to the trade history 
        history_button = components.create_button(
            left_side,  
            "History",
            width=12,
            bg_key="button_primary",
            command=self.trade_history_navigation
        )
        history_button.pack(side=tk.LEFT, padx=(20, 0))
        # button to logout the user
        logout_button = components.create_button(
            navbar,
            "Logout",
            width=12,
            bg_key="button_red",
            command=self.logout_action
        )
        logout_button.pack(side=tk.RIGHT)

    # function that creates the dashboard body area
    def create_body(self):
        body_frame = tk.Frame(self.main_frame, bg=COLORS["bg_primary"])
        body_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(10, 20))
        # create the left side panel which contains file and model selection 
        self.create_left_panel(body_frame)
        # create the prediction area which will display the prediction 
        self.create_prediction_area(body_frame)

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
        # create the file selection 
        self.create_file_selection_section(left_panel)
        # create the model selection
        self.create_model_selection_section(left_panel)
        # prediction button that will start the prediction proccess
        predict_button = components.create_button(
            left_panel,
            "Predict",
            width=18,
            bg_key="button_primary"
        )
        predict_button.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=15)

    
    # function that creates the file selection 
    def create_file_selection_section(self, master):
        section_frame = tk.Frame(master)
        section_frame.pack(fill=tk.X, padx=15, pady=15)
        # section label
        section_title = components.create_label(
            section_frame,
            "File Selection",
            font_key="heading"
        )
        section_title.pack(anchor="w", pady=(0, 10))
        # label to hold the selected file name
        self.selected_file_label = components.create_label(
            section_frame,
            "Select a file",
            font_key="small",
            fg_key="text_secondary"
        )
        self.selected_file_label.pack(anchor="w", pady=(0, 10))
        # button to start the file selection
        browse_button = components.create_button(
            section_frame,
            "Browse Files",
            width=18,
            command=self.handle_file_selection,
            bg_key="button_secondary"
        )
        browse_button.pack(fill=tk.X)

        self.file_message_label = components.create_label(
            section_frame,
            "",
            font_key="small",
            fg_key="error"
        )
        self.file_message_label.pack(anchor="w", pady=(0, 10))
    
     # handle file selection from handler
    def handle_file_selection(self):
        file_path, file_name, message = select_file()

        # if selection failed show message
        if not file_path:
            self.file_message_label.config(text=message)
            return

        self.selected_file_path = file_path
        self.selected_file_label.config(text=file_name)
        self.file_message_label.config(text="")

    # function that creates the model selection section
    def create_model_selection_section(self, master):
        section_frame = tk.Frame(master, bg=COLORS["bg_secondary"])
        section_frame.pack(fill=tk.X, padx=15, pady=(10, 15))
        # section label
        section_title = components.create_label(
            section_frame,
            "Model Selection",
            font_key="heading",
            bg_key="bg_secondary"
        )
        section_title.pack(anchor="w", pady=(0, 10))
        # drop down label
        model_label = components.create_label(
            section_frame,
            "Select model",
            font_key="small",
            fg_key="text_secondary",
            bg_key="bg_secondary"
        )
        model_label.pack(anchor="w", pady=(0, 5))
        # drop down
        selected_model = tk.StringVar()

        model_dropdown = ttk.Combobox(
            section_frame,
            textvariable=selected_model,
            values=["XGBoost", "LightGBM"],
            state="readonly"
        )
        model_dropdown.pack(fill=tk.X)


    # function that creates the area where predictions are displayed and handled
    def create_prediction_area(self, master):
        dashboard_frame = tk.Frame(
            master,
            bg=COLORS["bg_secondary"],
            relief="groove",
            borderwidth=1
        )
        dashboard_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(20, 0))
        # the area label
        title_label = components.create_label(
            dashboard_frame,
            "Prediction Output",
            font_key="heading",
            bg_key="bg_secondary"
        )
        title_label.pack(anchor="w", padx=20, pady=(15, 10))
        # display area
        prediction_area = tk.Frame(
            dashboard_frame,
            bg=COLORS["bg_primary"],
            relief="solid",
            borderwidth=1
        )
        prediction_area.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))

        prediction_text = components.create_label(
            prediction_area,
            "Select a signal file and a model to make predictions...",
            font_key="body",
            fg_key="text_secondary",
            bg_key="bg_primary"
        )
        prediction_text.place(relx=0.5, rely=0.5, anchor="center")
        # button to save the selected trades
        save_button = components.create_button(
            dashboard_frame,
            "Save",
            width=12,
            bg_key="success"
        )
        save_button.pack(anchor="e", padx=20, pady=(0, 15))