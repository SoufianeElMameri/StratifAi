import tkinter as tk
from ui.theme import COLORS, BUCKETS
import ui.components as components

# function that creares one trade row widget
def create_trade_row(master, date, ticker, entry_price, position_size, bucket_type):
    
    bucket = BUCKETS.get(bucket_type, BUCKETS["bronze"])
    bg_color = COLORS["bg_secondary"]  # use the same grey for all rows

    row_frame = tk.Frame(
        master,
        bg=bg_color,
        height=46
    )
    row_frame.pack(fill=tk.X, pady=(0, 8))
    row_frame.pack_propagate(False)

    row_frame.is_saved = False
    row_frame.trade_data = {
        "date": date,
        "ticker": ticker,
        "entry_price": entry_price,
        "cash_per_trade": position_size,
        "bucket": bucket_type
    }

    # bucket color band
    band = tk.Frame(row_frame, bg=bucket["color"], width=6)
    band.pack(side=tk.LEFT, fill=tk.Y)

    content_frame = tk.Frame(row_frame, bg=bg_color)
    content_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)

    # small bucket badge
    badge_label = tk.Label(
        content_frame,
        text=bucket["label"],
        bg=bucket["color"],
        fg=COLORS["bg_primary"],
        font=("Arial", 8, "bold"),
        width=7
    )
    badge_label.grid(row=0, column=0, padx=(0, 45), sticky="w")

    date_label = components.create_label(
        content_frame,
        str(date),
        font_key="small",
        bg_key="bg_primary"
    )
    date_label.config(width=18, anchor="w", bg=bg_color)
    date_label.grid(row=0, column=1, padx=(20, 12), sticky="w")

    ticker_label = components.create_label(
        content_frame,
        str(ticker),
        font_key="small",
        bg_key="bg_primary"
    )
    ticker_label.config(width=10, anchor="w", bg=bg_color)
    ticker_label.grid(row=0, column=2, padx=(18, 12), sticky="w")

    entry_price_label = components.create_label(
        content_frame,
        str(entry_price),
        font_key="small",
        bg_key="bg_primary"
    )
    entry_price_label.config(width=14, anchor="w", bg=bg_color)
    entry_price_label.grid(row=0, column=3, padx=(17, 12), sticky="w")

    position_size_label = components.create_label(
        content_frame,
        str(position_size),
        font_key="small",
        bg_key="bg_primary"
    )
    position_size_label.config(width=14, anchor="w", bg=bg_color)
    position_size_label.grid(row=0, column=4, sticky="w")

    is_saved = False

    # toggle save button
    def toggle_save():
        nonlocal is_saved
        is_saved = not is_saved
        row_frame.is_saved = is_saved

        if is_saved:
            save_button.config(bg=COLORS["success"], activebackground=COLORS["success"])
        else:
            save_button.config(bg=COLORS["stone"], activebackground=COLORS["stone"])

    save_button = components.create_button(
        row_frame,
        "Save",
        width=10,
        bg_key="stone",
        command=toggle_save
    )
    save_button.pack(side=tk.RIGHT, padx=10)

    return row_frame