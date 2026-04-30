# ui/gui.py

import tkinter as tk
from ui.theme import WINDOW_TITLE, WINDOW_AUTH_SIZE, WINDOW_RESIZABLE_X, WINDOW_RESIZABLE_Y,WINDOW_DASHBOARD_SIZE, COLORS
from ui.auth_gui import AuthGUI
from ui.dashboard_gui import DashboardGUI
from ui.history_gui import HistoryGUI
from services.session_handler import clear_session, load_session
from services.user_config import set_user, clear_user

class StratifAIGUI:

    def __init__(self, root):
        self.root = root
        self.current_screen = None
        self.current_user = None
        self.id_token = None
        self.refresh_token = None

        self.setup_window()
        saved_session = load_session()

        if saved_session:
            self.current_user = saved_session
            self.refresh_token = saved_session.get("refreshToken")
            self.show_dashboard_screen()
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
        self.auth_screen = AuthGUI(self.root, self.show_dashboard_screen)

    def show_dashboard_screen(self, user_data=None):
        if user_data:
            set_user(user_data)

        self.clear_screen()
        self.current_screen = "dashboard"
        self.root.geometry(WINDOW_DASHBOARD_SIZE)
        if user_data:
            self.current_user = user_data
            self.id_token = user_data.get("idToken")
            self.refresh_token = user_data.get("refreshToken")

        self.dashboard_screen = DashboardGUI(self.root, self.show_history_screen, self.logout_action)
    
    def show_history_screen(self):
        self.clear_screen()
        self.current_screen = "history"
        self.root.geometry(WINDOW_DASHBOARD_SIZE)
        self.history_screen = HistoryGUI(self.root, self.show_dashboard_screen, self.logout_action)

    # logout current user
    def logout_action(self):
        self.current_user = None
        self.id_token = None
        self.refresh_token = None
        clear_user()
        clear_session()
        self.show_auth_screen()
        