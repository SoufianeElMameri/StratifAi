import tkinter as tk
from ui.theme import COLORS
import ui.components as components


# function that creates one trade row widget
def create_trade_row(master, date, ticker, entry_price, position_size):
    row_frame = tk.Frame(master, bg=COLORS["bg_secondary"], pady=8)
    row_frame.pack(fill=tk.X, padx=10, pady=5)

    left_side = tk.Frame(row_frame, bg=COLORS["bg_secondary"])
    left_side.pack(side=tk.LEFT, fill=tk.X, expand=True)
    # trade date
    date_label = components.create_label(
        left_side,
        f"Date: {date}",
        font_key="small",
        bg_key="bg_secondary"
    )
    date_label.pack(side=tk.LEFT, padx=(0, 20))
    # ticker label
    ticker_label = components.create_label(
        left_side,
        f"Ticker: {ticker}",
        font_key="small",
        bg_key="bg_secondary"
    )
    ticker_label.pack(side=tk.LEFT, padx=(0, 20))
    # entry price
    entry_label = components.create_label(
        left_side,
        f"Entry: {entry_price}",
        font_key="small",
        bg_key="bg_secondary"
    )
    entry_label.pack(side=tk.LEFT, padx=(0, 20))
    # position size in cash
    position_label = components.create_label(
        left_side,
        f"Position Size: {position_size}",
        font_key="small",
        bg_key="bg_secondary"
    )
    position_label.pack(side=tk.LEFT)

    save_state = {"saved": False}

    # toggle save button color
    def toggle_save():
        save_state["saved"] = not save_state["saved"]

        if save_state["saved"]:
            save_button.config(bg=COLORS["success"], activebackground=COLORS["success"])
        else:
            save_button.config(bg=COLORS["button_secondary"], activebackground=COLORS["button_secondary"])

    save_button = components.create_button(
        row_frame,
        "Save",
        width=10,
        bg_key="button_secondary",
        command=toggle_save
    )
    save_button.pack(side=tk.RIGHT)

    return row_frame