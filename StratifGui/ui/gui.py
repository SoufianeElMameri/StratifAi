# ui/gui.py

import tkinter as tk
from ui.theme import WINDOW_TITLE, WINDOW_AUTH_SIZE, WINDOW_RESIZABLE_X, WINDOW_RESIZABLE_Y, WINDOW_DASHBOARD_SIZE, COLORS
from ui.auth_gui import AuthGUI
from ui.dashboard_gui import DashboardGUI
from ui.history_gui import HistoryGUI
from services.session_handler import clear_session, load_session
from services.user_config import set_user, clear_user
from services.firebase_auth import refresh_id_token


class StratifAIGUI:

    def __init__(self, root):
        self.root = root
        self.current_screen = None

        self.auth_screen = None
        self.app_container = None
        self.dashboard_screen = None
        self.history_screen = None

        self.setup_window()

        saved_session = load_session()

        if saved_session:
            refreshed_user = refresh_id_token(saved_session.get("refreshToken"))
            set_user(refreshed_user)
            self.build_main_app()
        else:
            self.show_auth_screen()

    # apply the main window settings
    def setup_window(self):
        self.root.title(WINDOW_TITLE)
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
        self.root.geometry(WINDOW_AUTH_SIZE)
        self.auth_screen = AuthGUI(self.root, self.handle_auth_success)

    # runs after login/signup works
    def handle_auth_success(self, user_data):
        set_user(user_data)
        self.build_main_app()

    # build the main app screens after auth
    def build_main_app(self):
        self.clear_screen()
        self.current_screen = "dashboard"
        self.root.geometry(WINDOW_DASHBOARD_SIZE)

        self.app_container = tk.Frame(self.root, bg=COLORS["bg_primary"])
        self.app_container.pack(fill=tk.BOTH, expand=True)
        # build the dashboard
        self.dashboard_screen = DashboardGUI(
            self.app_container,
            self.show_history_screen,
            self.logout_action
        )
        # build the trade history scren
        self.history_screen = HistoryGUI(
            self.app_container,
            self.show_dashboard_screen,
            self.logout_action
        )

        self.dashboard_screen.main_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.history_screen.main_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show_dashboard_screen()

    # show dashboard screen
    def show_dashboard_screen(self):
        self.current_screen = "dashboard"
        self.dashboard_screen.main_frame.tkraise()

    # show history screen
    def show_history_screen(self):
        self.current_screen = "history"
        # only load the saved trades once 
        if not self.history_screen.all_trades:
            self.history_screen.load_saved_trades()

        self.history_screen.main_frame.tkraise()

    # logout current user
    def logout_action(self):
        clear_user()
        clear_session()

        self.auth_screen = None
        self.app_container = None
        self.dashboard_screen = None
        self.history_screen = None

        self.show_auth_screen()