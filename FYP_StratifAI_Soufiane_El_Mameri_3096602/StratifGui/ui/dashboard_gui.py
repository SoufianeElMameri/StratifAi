import tkinter as tk
from tkinter import ttk

from ui.theme import COLORS, SPACING
import ui.components as components
from utils.file_handler import select_file
from utils.ml_prediction import run_prediction
from ui.trade_components import create_trade_row
from utils.firestore_handler import save_trades_to_history
from services.user_config import get_user_id, get_id_token
import threading

MODEL_STATS = {
    "XGBoost": {
        "Signal Quality": 5,
        "Trade Coverage": 3
    },
    "LightGBM": {
        "Signal Quality": 4,
        "Trade Coverage": 5
    }
}

class DashboardGUI:
    def __init__(self, root, trade_history_navigation = NotImplemented, logout_action = None):
        self.root = root
        self.main_frame = None
        self.trade_history_navigation = trade_history_navigation
        self.logout_action = logout_action

        self.selected_file_path = None
        self.selected_file_label = None
        self.file_message_label = None

        self.selected_model = tk.StringVar()
        self.model_dropdown = None

        self.prediction_results = None
        self.prediction_canvas = None
        self.prediction_scrollbar = None
        self.prediction_content = None
        self.prediction_window = None

        self.trade_count_label = None
        self.dashboard_message_label = None
        self.model_stats_frame = None
        self.loading_frame = None
        self.loading_bar = None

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
        navbar.pack(fill=tk.X, padx=20)
        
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
            command=self.handle_prediction,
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
        self.model_dropdown = ttk.Combobox(
            section_frame,
            textvariable=self.selected_model,
            values=["XGBoost", "LightGBM"],
            state="readonly"
        )
        self.model_dropdown.pack(fill=tk.X)
        self.model_stats_frame = tk.Frame(section_frame, bg=COLORS["bg_secondary"])
        self.model_stats_frame.pack(fill=tk.X, pady=(10, 0))

        self.model_dropdown.bind("<<ComboboxSelected>>", self.update_model_stats)
       

    def create_rating_icons(self, master, rating):
        icons_frame = tk.Frame(master, bg=COLORS["bg_secondary"])
        icons_frame.pack(anchor="w", pady=(0, 4))

        for i in range(5):
            color = COLORS["button_gold"] if i < rating else COLORS["stone"]

            icon = tk.Label(
                icons_frame,
                bg=color,
                width=2,
                height=1
            )
            icon.pack(side=tk.LEFT, padx=(0, 3))

        return icons_frame

    def update_model_stats(self, event=None):
        for widget in self.model_stats_frame.winfo_children():
            widget.destroy()

        model_name = self.selected_model.get()
        stats = MODEL_STATS.get(model_name)

        if not stats:
            return

        for label, rating in stats.items():
            stat_label = components.create_label(
                self.model_stats_frame,
                label,
                font_key="small",
                fg_key="text_secondary",
                bg_key="bg_secondary"
            )
            stat_label.pack(anchor="w")

            self.create_rating_icons(self.model_stats_frame, rating)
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
        )
        prediction_area.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
        # header row above the scrollable rows
        header_frame = tk.Frame(
            prediction_area,
            bg=COLORS["bg_primary"],
            height=46
        )
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tier_rank_label = components.create_label(
            header_frame,
            "Tier Rank",
            font_key="small",
            bg_key="bg_primary"
        )
        tier_rank_label.config(width=15, anchor="w")
        tier_rank_label.pack(side=tk.LEFT, padx=(16, 10))

        entry_date_label = components.create_label(
            header_frame,
            "Entry Date",
            font_key="small",
            bg_key="bg_primary"
        )
        entry_date_label.config(width=18, anchor="w")
        entry_date_label.pack(side=tk.LEFT, padx=(0, 10))

        ticker_label = components.create_label(
            header_frame,
            "Ticker",
            font_key="small",
            bg_key="bg_primary"
        )
        ticker_label.config(width=10, anchor="w")
        ticker_label.pack(side=tk.LEFT, padx=(0, 10))

        entry_price_label = components.create_label(
            header_frame,
            "Entry Price",
            font_key="small",
            bg_key="bg_primary"
        )
        entry_price_label.config(width=14, anchor="w")
        entry_price_label.pack(side=tk.LEFT, padx=(0, 10))

        position_size_label = components.create_label(
            header_frame,
            "Position Size",
            font_key="small",
            bg_key="bg_primary"
        )
        position_size_label.config(width=14, anchor="w")
        position_size_label.pack(side=tk.LEFT, padx=(0, 10))

        save_trade_label = components.create_label(
            header_frame,
            "Save Trade",
            font_key="small",
            bg_key="bg_primary"
        )
        save_trade_label.pack(side=tk.RIGHT, padx=(10, 38))
        self.prediction_canvas = tk.Canvas(
            prediction_area,
            bg=COLORS["bg_primary"],
            highlightthickness=0,
            borderwidth=0
        )
        self.prediction_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.prediction_scrollbar = tk.Scrollbar(
            prediction_area,
            orient="vertical",
            command=self.prediction_canvas.yview
        )
        self.prediction_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.prediction_canvas.configure(yscrollcommand=self.prediction_scrollbar.set)

        self.prediction_content = tk.Frame(
            self.prediction_canvas,
            bg=COLORS["bg_primary"]
        )

        self.prediction_window = self.prediction_canvas.create_window(
            (0, 0),
            window=self.prediction_content,
            anchor="nw"
        )

        self.prediction_content.bind(
            "<Configure>",
            lambda event: self.prediction_canvas.configure(
                scrollregion=self.prediction_canvas.bbox("all")
            )
        )

        self.prediction_canvas.bind("<Configure>", self.update_prediction_content_width)

        prediction_text = components.create_label(
            self.prediction_content,
            "Select a signal file and a model to make predictions...",
            font_key="body",
            fg_key="text_secondary",
            bg_key="bg_primary"
        )
        prediction_text.pack(pady=20)
        self.loading_frame = tk.Frame(
            self.prediction_content,
            bg=COLORS["bg_primary"]
        )

        loading_label = components.create_label(
            self.loading_frame,
            "Running prediction...",
            font_key="body",
            fg_key="text_secondary",
            bg_key="bg_primary"
        )
        loading_label.pack(pady=(20, 8))

        self.loading_bar = ttk.Progressbar(
            self.loading_frame,
            mode="indeterminate",
            length=180
        )
        self.loading_bar.pack()

        self.loading_frame.place(relx=0.5, rely=0.5, anchor="center")
        self.loading_frame.place_forget()

        bottom_frame = tk.Frame(dashboard_frame, bg=COLORS["bg_secondary"])
        bottom_frame.pack(fill=tk.X, padx=20, pady=(0, 15))

        self.trade_count_label = components.create_label(
            bottom_frame,
            "Trades Count: 0",
            font_key="small",
            bg_key="bg_secondary"
        )
        self.trade_count_label.pack(side=tk.LEFT)

        self.dashboard_message_label = components.create_label(
            bottom_frame,
            "",
            font_key="small",
            bg_key="bg_secondary"
        )
        self.dashboard_message_label.pack(side=tk.LEFT, expand=True)
        # button to save the selected trades
        save_button = components.create_button(
            bottom_frame,
            "Save",
            width=12,
            bg_key="success",
            command=self.handle_save_trades
        )
        save_button.pack(side=tk.RIGHT)

    # run prediction using selected file and selected model
    def handle_prediction(self):
        model_name = self.selected_model.get()

        # stop if file was not selected
        if not self.selected_file_path:
            self.show_dashboard_message("No file selected", "error")
            return

        # stop if model was not selected
        if not model_name:
            self.show_dashboard_message("No model selected", "error")
            return

        self.show_dashboard_message("", "success")
        self.show_loading()

        prediction_thread = threading.Thread(
            target=self.run_prediction_thread,
            args=(self.selected_file_path, model_name),
            daemon=True
        )
        prediction_thread.start()

    # show loading while prediction is running
    def show_loading(self):
        self.clear_prediction_display()
        self.loading_frame.place(relx=0.5, rely=0.5, anchor="center")
        self.loading_bar.start(10)

    # hide loading after prediction is done
    def hide_loading(self):
        self.loading_bar.stop()
        self.loading_frame.place_forget()
        
    # run prediction outside the gui thread
    def run_prediction_thread(self, file_path, model_name):
        results, message, error_flag = run_prediction(file_path, model_name)

        self.root.after(
            0,
            lambda: self.finish_prediction(results, message, error_flag)
        )

    # update gui when prediction is finished
    def finish_prediction(self, results, message, error_flag):
        self.hide_loading()

        if error_flag:
            self.show_dashboard_message(message, "error")
        else:
            self.show_dashboard_message(message, "success")

        if results is None:
            return

        self.prediction_results = results
        self.render_prediction_results()

    def update_prediction_content_width(self, event):
        self.prediction_canvas.itemconfig(self.prediction_window, width=event.width)

    # function that removes old rows before showing new prediction
    def clear_prediction_display(self):
        for widget in self.prediction_content.winfo_children():
            if widget != self.loading_frame:
                widget.destroy()

    # function to print one bucket rows into the display area
    def render_bucket_rows(self, bucket_df, bucket_tier):
        sorted_bucket = bucket_df.sort_values(by="reg_pred_target", ascending=False)

        for i, row in sorted_bucket.iterrows():
            create_trade_row(
                self.prediction_content,
                row["date"],
                row["ticker"],
                row["entry_price"],
                row["cash_per_trade"],
                bucket_tier
            )

    # print all the prediction buckets
    def render_prediction_results(self):
        self.clear_prediction_display()

        self.render_bucket_rows(self.prediction_results["gold"], "gold")
        self.render_bucket_rows(self.prediction_results["silver"], "silver")
        self.render_bucket_rows(self.prediction_results["bronze"], "bronze")

        trade_count = (
            len(self.prediction_results["gold"]) +
            len(self.prediction_results["silver"]) +
            len(self.prediction_results["bronze"])
        )

        self.trade_count_label.config(text=f"Trades Count: {trade_count}")

    # show dashboard messages
    def show_dashboard_message(self, message, message_type="error"):
        if message_type == "success":
            self.dashboard_message_label.config(
                text=message,
                fg=COLORS["success"]
            )
        else:
            self.dashboard_message_label.config(
                text=message,
                fg=COLORS["error"]
            )

    # function to collect rows that user marked as saved
    def handle_save_trades(self):
        saved_trades = []

        for widget in self.prediction_content.winfo_children():
            if hasattr(widget, "is_saved") and widget.is_saved:
                saved_trades.append(widget.trade_data)

        success, message = save_trades_to_history(saved_trades)

        if success:
            self.show_dashboard_message(message, "success")
        else:
            self.show_dashboard_message(message, "error")