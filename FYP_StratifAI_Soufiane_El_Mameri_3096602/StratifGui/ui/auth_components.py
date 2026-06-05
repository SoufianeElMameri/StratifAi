import tkinter as tk
from ui.theme import COLORS, FONTS, SPACING
import ui.components as components


# function that creates the auth title
def create_auth_title(master):
    title_label = components.create_label(
        master,
        "StratifAI",
        font_key="title",
        bg_key="bg_primary"
    )
    title_label.pack(anchor="w", pady=(0, SPACING["lg"]))
    return title_label


# function that creates an auth field with label and the entry
def create_auth_field(master, label_text, show=None):
    field_frame = tk.Frame(master, bg=COLORS["bg_primary"])
    field_frame.pack(fill="x", pady=(0, SPACING["sm"]))

    field_label = components.create_label(
        field_frame,
        label_text,
        font_key="body",
        fg_key="text_primary",
        bg_key="bg_primary"
    )
    field_label.pack(anchor="w", pady=(0, 5))

    field_entry = components.create_entry(
        field_frame,
        width=34,
        show=show
    )
    field_entry.pack(fill="x", ipady=6)

    return field_entry

# function that gives the user the option to sign up or login based on the current mode
def create_auth_switch(master, auth_mode, command):
    switch_frame = tk.Frame(master, bg=COLORS["bg_primary"])
    switch_frame.pack(pady=(5, 0))
    # if the current mode is login show sign up message
    if auth_mode == "login":
        normal_text = components.create_label(
            switch_frame,
            "Don't have an account? ",
            font_key="small",
            fg_key="text_secondary"
        )
        normal_text.pack(side="left")

        link_text = components.create_text_link(
            switch_frame,
            "Sign up",
            command=command
        )
        link_text.pack(side="left")
    # else if the current mode is signup show the log in message
    else:
        normal_text = components.create_label(
            switch_frame,
            "Have an account? ",
            font_key="small",
            fg_key="text_secondary"
        )
        normal_text.pack(side="left")

        link_text = components.create_text_link(
            switch_frame,
            "Log in",
            command=command
        )
        link_text.pack(side="left")

    return switch_frame