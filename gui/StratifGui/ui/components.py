import tkinter as tk
from ui.theme import COLORS, FONTS


# function that creates a reusable label
def create_label(master, text, font_key="body", fg_key="text_primary", bg_key="bg_secondary"):
    label = tk.Label(
        master,
        text=text,
        font=FONTS[font_key],
        fg=COLORS[fg_key],
        bg=COLORS[bg_key]
    )
    return label


# function that creates a reusable entry
def create_entry(master, width=30, show=None):
    entry = tk.Entry(
        master,
        width=width,
        show=show,
        bg=COLORS["bg_secondary"],
        fg=COLORS["text_primary"],
        insertbackground=COLORS["text_primary"],
        relief="solid",
        borderwidth=1
    )
    return entry


# function that creates a reusable main button
def create_button(master, text, width=None, command=None, bg_key="button_gold", fg_key="bg_primary"):
    button = tk.Button(
        master,
        text=text,
        command=command,
        width=width,
        font=FONTS["button"],
        bg=COLORS[bg_key],
        fg=COLORS[fg_key],
        activebackground=COLORS[bg_key],
        activeforeground=COLORS[fg_key],
        relief="groove",
        borderwidth=1,
        pady=5,
        cursor="hand2",
        highlightthickness=0
    )
    return button


# function that creates a reusable clickable text button
def create_text_link(master, text, command=None):
    link = tk.Label(
        master,
        text=text,
        font=FONTS["small"],
        fg=COLORS["link"],
        bg=COLORS["bg_primary"],
        cursor="hand2"
    )
    if command:
        link.bind("<Button-1>", lambda event: command())
    return link