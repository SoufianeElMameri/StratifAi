import tkinter as tk
from ui.theme import COLORS, SPACING
import ui.components as components
import ui.auth_components as auth_components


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
            fg_key="error"
        )
        self.message_label.pack(anchor="w", pady=(0, SPACING["sm"]))

        submit_text = "Sign Up" if self.auth_mode == "signup" else "Log In"
        submit_button = components.create_button(
            self.main_frame,
            submit_text,
            command=self.on_submit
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