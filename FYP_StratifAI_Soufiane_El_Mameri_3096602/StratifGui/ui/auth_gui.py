import tkinter as tk
from ui.theme import COLORS, SPACING
import ui.components as components
import ui.auth_components as auth_components

from services.firebase_auth import signup_user, login_user
from services.session_handler import save_session

class AuthGUI:

    def __init__(self, root, on_submit):
        self.root = root
        self.auth_mode = "login"

        self.main_frame = None
        self.email_entry = None
        self.password_entry = None
        self.confirm_password_entry = None
        self.message_label = None

        self.on_submit = on_submit

        self.build_screen()

    # function to build the auth layout and fields
    def build_screen(self):
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)

        auth_components.create_auth_title(self.main_frame)
        # email field
        self.email_entry = auth_components.create_auth_field(
            self.main_frame,
            "Email"
        )
         # password field
        self.password_entry = auth_components.create_auth_field(
            self.main_frame,
            "Password",
            show="*"
        )
        
        if self.auth_mode == "signup":
            self.confirm_password_entry = auth_components.create_auth_field(
                self.main_frame,
                "Confirm Password",
                show="*"
            )
        else:
            self.confirm_password_entry = None

        self.message_label = components.create_label(
            self.main_frame,
            "",
            font_key="small",
            fg_key="error",
            bg_key="bg_primary"
        )
        self.message_label.pack(anchor="w", pady=(0, SPACING["sm"]))

        submit_text = "Sign Up" if self.auth_mode == "signup" else "Log In"
        submit_button = components.create_button(
            self.main_frame,
            submit_text,
            command=self.handle_submit
        )
        submit_button.pack(fill="x", pady=(0, SPACING["md"]))

        auth_components.create_auth_switch(
            self.main_frame,
            self.auth_mode,
            self.toggle_mode
        )

    # function to switches between login and sign up mode
    def toggle_mode(self):
        if self.auth_mode == "login":
            self.auth_mode = "signup"
        else:
            self.auth_mode = "login"

        for widget in self.root.winfo_children():
            widget.destroy()

        self.build_screen()

    # handles login and sign up button click
    def handle_submit(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        # check if main fields are empty
        if not email or not password:
            self.message_label.config(text="Please fill in all fields")
            return

        # if signup check confirm password too
        if self.auth_mode == "signup":
            confirm_password = self.confirm_password_entry.get().strip()

            if not confirm_password:
                self.message_label.config(text="Please confirm your password")
                return

            if password != confirm_password:
                self.message_label.config(text="Passwords do not match")
                return

            success, message, user_data = signup_user(email, password)

        else:
            success, message, user_data = login_user(email, password)

        # if auth worked go next screen
        if success:
            self.message_label.config(text="")
            save_session(user_data)
            self.on_submit(user_data)
        else:
            self.message_label.config(text=message)