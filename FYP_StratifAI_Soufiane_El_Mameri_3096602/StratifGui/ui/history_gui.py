import tkinter as tk
from ui.theme import COLORS
import ui.components as components

from utils.firestore_handler import get_saved_trades


class HistoryGUI:
    def __init__(self, root, dashboard_navigation=None, logout_action = None):
        self.root = root
        self.main_frame = None
        self.dashboard_navigation = dashboard_navigation
        self.logout_action = logout_action

        self.all_trades = []
        self.filtered_trades = []
        self.current_page = 0
        self.rows_per_page = 8

        self.date_filter_entry = None
        self.ticker_filter_entry = None
        self.trades_frame = None
        self.page_label = None

        self.build_screen()

    def build_screen(self):
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # create the nav bar
        self.create_navbar()

        # create filters
        self.create_filters()

        # create trade history box
        self.create_history_box()

        # load saved trades from firebase
        self.load_saved_trades()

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

        # button to navigate back to the dashboard
        dashboard_button = components.create_button(
            left_side,  
            "Dashboard",
            width=12,
            bg_key="button_primary",
            command=self.dashboard_navigation
        )
        dashboard_button.pack(side=tk.LEFT, padx=(20, 0))

        # button to logout the user
        logout_button = components.create_button(
            navbar,
            "Logout",
            width=12,
            bg_key="button_red",
            command=self.logout_action
        )
        logout_button.pack(side=tk.RIGHT)

    # function to create the filter inputs
    def create_filters(self):
        filter_frame = tk.Frame(self.main_frame, bg=COLORS["bg_primary"], pady=15)
        filter_frame.pack(fill=tk.X, padx=30)

        date_label = components.create_label(
            filter_frame,
            "Filter by date:",
            font_key="body",
            fg_key="text_primary",
            bg_key="bg_primary"
        )
        date_label.pack(side=tk.LEFT)

        self.date_filter_entry = tk.Entry(filter_frame, width=18)
        self.date_filter_entry.pack(side=tk.LEFT, padx=(8, 20))

        ticker_label = components.create_label(
            filter_frame,
            "Filter by ticker:",
            font_key="body",
            fg_key="text_primary",
            bg_key="bg_primary"
        )
        ticker_label.pack(side=tk.LEFT)

        self.ticker_filter_entry = tk.Entry(filter_frame, width=18)
        self.ticker_filter_entry.pack(side=tk.LEFT, padx=(8, 20))
        # filter apply button
        filter_button = components.create_button(
            filter_frame,
            "Apply",
            width=10,
            bg_key="success",
            command=self.apply_filters
        )
        filter_button.pack(side=tk.LEFT)
        # filter clearing button
        clear_button = components.create_button(
            filter_frame,
            "Clear",
            width=10,
            bg_key="error",
            command=self.clear_filters
        )
        clear_button.pack(side=tk.LEFT, padx=(10, 0))

    # function to create the history box
    def create_history_box(self):
        history_container = tk.Frame(
            self.main_frame,
            bg=COLORS["bg_secondary"],
            padx=15,
            pady=15
        )
        history_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 30))
        # create the label for the screen
        title_label = components.create_label(
            history_container,
            "Saved Trade History",
            font_key="title",
            fg_key="text_primary",
            bg_key="bg_secondary"
        )
        title_label.pack(anchor="w", pady=(0, 10))

        self.trades_frame = tk.Frame(history_container, bg=COLORS["bg_secondary"])
        self.trades_frame.pack(fill=tk.BOTH, expand=True)

        pagination_frame = tk.Frame(history_container, bg=COLORS["bg_secondary"])
        pagination_frame.pack(fill=tk.X, pady=(15, 0))
        # trades pages and buttong to navigate between them
        previous_button = components.create_button(
            pagination_frame,
            "<",
            width=5,
            bg_key="button_primary",
            command=self.previous_page
        )
        previous_button.pack(side=tk.LEFT)

        self.page_label = components.create_label(
            pagination_frame,
            "Page 1",
            font_key="body",
            fg_key="text_primary",
            bg_key="bg_secondary"
        )
        self.page_label.pack(side=tk.LEFT, padx=15)

        next_button = components.create_button(
            pagination_frame,
            ">",
            width=5,
            bg_key="button_primary",
            command=self.next_page
        )
        next_button.pack(side=tk.LEFT)

    # function to load saved trades from firebase
    def load_saved_trades(self):
        try:
            self.all_trades, message = get_saved_trades()

            if self.all_trades is None:
                self.show_message(message)
                return

            # order recent to oldest
            self.all_trades = sorted(
                self.all_trades,
                key=lambda trade: trade.get("saved_date", trade.get("date", "")),
                reverse=True
            )

            self.filtered_trades = self.all_trades.copy()
            self.current_page = 0
            self.display_trades()

        except Exception as error:
            self.show_message(f"Failed to load trade history: {error}")

    # function to apply filters
    def apply_filters(self):
        date_filter = self.date_filter_entry.get().strip().lower()
        ticker_filter = self.ticker_filter_entry.get().strip().lower()

        self.filtered_trades = []

        for trade in self.all_trades:
            trade_date = str(trade.get("date", "")).lower()
            trade_ticker = str(trade.get("ticker", "")).lower()

            date_matches = date_filter == "" or date_filter in trade_date
            ticker_matches = ticker_filter == "" or ticker_filter in trade_ticker

            if date_matches and ticker_matches:
                self.filtered_trades.append(trade)

        self.current_page = 0
        self.display_trades()

    # function to clear filters
    def clear_filters(self):
        self.date_filter_entry.delete(0, tk.END)
        self.ticker_filter_entry.delete(0, tk.END)

        self.filtered_trades = self.all_trades.copy()
        self.current_page = 0
        self.display_trades()

        # function to display trades in rows
    def display_trades(self):
        for widget in self.trades_frame.winfo_children():
            widget.destroy()

        if not self.filtered_trades:
            self.show_message("No saved trades found")
            return

        # get the start and end row for this page
        start_index = self.current_page * self.rows_per_page
        end_index = start_index + self.rows_per_page
        page_trades = self.filtered_trades[start_index:end_index]

        # table columns with fixed widths
        columns = [
            ("Date", 22),
            ("Ticker", 14),
            ("Entry Price", 16),
            ("Cash", 16),
            ("Bucket", 14),
            ("Saved At", 22)
        ]

        # create the table header row
        header_frame = tk.Frame(self.trades_frame, bg="black", height=38)
        header_frame.pack(fill=tk.X, pady=(0, 5))
        header_frame.pack_propagate(False)

        # use the index to place each header in the correct columns
        for index, (header, width) in enumerate(columns):
            label = components.create_label(
                header_frame,
                header,
                font_key="body",
                fg_key="text_primary",
                bg_key="bg_primary"
            )
            label.config(width=width, anchor="w", fg="white", bg="black")
            label.grid(row=0, column=index, sticky="w", padx=(10, 0), pady=8)

        # create one row for each saved trade on this page
        for trade in page_trades:
            row_frame = tk.Frame(
                self.trades_frame,
                bg=COLORS["bg_primary"],
                height=42
            )
            row_frame.pack(fill=tk.X, pady=(0, 6))
            row_frame.pack_propagate(False)

            # values must follow the same order as columns
            values = [
                trade.get("date", ""),
                trade.get("ticker", ""),
                trade.get("entry_price", ""),
                trade.get("cash_per_trade", ""),
                trade.get("bucket", ""),
                trade.get("saved_at", "")
            ]

            # index keeps each value under the matching header
            for index, value in enumerate(values):
                label = components.create_label(
                    row_frame,
                    str(value),
                    font_key="body",
                    fg_key="text_primary",
                    bg_key="bg_primary"
                )
                label.config(width=columns[index][1], anchor="w")
                label.grid(row=0, column=index, sticky="w", padx=(10, 0), pady=8)

        # update page number after rows are printed
        total_pages = max(1, (len(self.filtered_trades) - 1) // self.rows_per_page + 1)
        self.page_label.config(text=f"Page {self.current_page + 1} of {total_pages}")
    # function to go to next page
    def next_page(self):
        total_pages = max(1, (len(self.filtered_trades) - 1) // self.rows_per_page + 1)

        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.display_trades()

    # function to go to previous page
    def previous_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.display_trades()

    # function to show message inside the trade box
    def show_message(self, message):
        for widget in self.trades_frame.winfo_children():
            widget.destroy()

        message_label = components.create_label(
            self.trades_frame,
            message,
            font_key="body",
            fg_key="text_primary",
            bg_key="bg_secondary"
        )
        message_label.pack(pady=30)