"""
LuckyPlusApp - the main window.
Owns the database, the logged-in user, the top bar, the bottom menu, and the page switching.
"""
import tkinter as tk
from tkinter import ttk

from config import Config, Theme
from database import Database
from repositories import AccountRepository
from settings_repository import SettingsRepository
from ui.bet_history_page import BetHistoryPage
from ui.games.coin_flip import CoinFlip
from ui.games.color_game import ColorGame
from ui.games.slots_game import SlotsGame
from ui.history_page import HistoryPage
from ui.home_page import HomePage
from ui.info_page import InfoPage
from ui.login_page import LoginPage, RecoveryPage, SignUpPage
from ui.menu_page import MenuPage
from ui.profile_page import ProfilePage
from ui.receipt_page import ReceiptPage
from ui.rewards_page import RewardsPage
from ui.settings_page import SettingsPage
from ui.wallet_page import WalletPage
from ui.widgets import FlatButton, LuckyLogo, money


class LuckyPlusApp(tk.Tk):
    NAV_ITEMS = [("🏠\nHome", "home"), ("🎁\nRewards", "rewards"),
                 ("💳\nWallet", "wallet"), ("☰\nMenu", "menu")]
    # which bottom button stays highlighted for each page
    NAV_FOR = {"home": "home", "color": "home", "slots": "home", "coin": "home",
               "rewards": "rewards", "wallet": "wallet",
               "menu": "menu", "profile": "menu", "history": "menu", "bets": "menu",
               "settings": "menu", "info": "menu", "receipt": "wallet"}

    def __init__(self):
        super().__init__()
        self.title(Config.APP_TITLE)
        self.geometry(Config.WINDOW_SIZE)
        self.minsize(*Config.MIN_WINDOW)   # the window can be resized, down to this size
        self.configure(bg=Theme.BG)
        self._setup_styles()

        self.database = Database()
        self.accounts = AccountRepository(self.database)
        self.settings = SettingsRepository(self.database)
        self.user = None                 # the logged-in User (None = logged out)
        self.bet = Config.DEFAULT_BET    # bet shared by all games

        self._build_header()
        self._build_nav()
        self.container = tk.Frame(self, bg=Theme.BG)
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pages = {
            "login": LoginPage(self), "signup": SignUpPage(self),
            "recovery": RecoveryPage(self),
            "home": HomePage(self), "color": ColorGame(self),
            "slots": SlotsGame(self), "coin": CoinFlip(self),
            "rewards": RewardsPage(self), "menu": MenuPage(self),
            "wallet": WalletPage(self), "profile": ProfilePage(self),
            "history": HistoryPage(self), "bets": BetHistoryPage(self),
            "settings": SettingsPage(self),
            "info": InfoPage(self), "receipt": ReceiptPage(self),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.show("login")

    # ---- look ------------------------------------------------------------
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Lucky.Treeview", background=Theme.PANEL, fieldbackground=Theme.PANEL,
                        foreground=Theme.WHITE, rowheight=26, borderwidth=0)
        style.configure("Lucky.Treeview.Heading", background=Theme.HEADER,
                        foreground=Theme.GOLD, borderwidth=0)
        style.map("Lucky.Treeview", background=[("selected", Theme.NAV)])
        style.configure("Lucky.Vertical.TScrollbar", background=Theme.NAV,
                        troughcolor=Theme.BG, bordercolor=Theme.BG,
                        arrowcolor=Theme.WHITE, relief="flat", width=10)

    def _build_header(self):
        self.header = tk.Frame(self, bg=Theme.HEADER)
        LuckyLogo(self.header).pack(side="left", padx=10, pady=10)
        self.balance_label = tk.Label(self.header, bg=Theme.PANEL, fg=Theme.GOLD, padx=12,
                                      pady=4, font=(Theme.EMOJI, 12, "bold"))
        self.balance_label.pack(side="right", padx=10)

    def _build_nav(self):
        self.nav = tk.Frame(self, bg=Theme.NAV)
        self.nav_buttons = {}
        for text, page in self.NAV_ITEMS:
            button = FlatButton(self.nav, text, lambda p=page: self.show(p),
                                Theme.NAV, fg=Theme.WHITE, size=9, pady=6)
            button.pack(side="left", expand=True, fill="x")
            self.nav_buttons[page] = button

    # ---- navigation ------------------------------------------------------
    def show(self, name, **options):
        page = self.pages[name]
        page.tkraise()
        page.scroll_to_top()
        page.on_show(**options)
        active = self.NAV_FOR.get(name)
        for key, button in self.nav_buttons.items():
            button.set_style(Theme.NAV, Theme.GOLD if key == active else Theme.WHITE)

    def log_in(self, user):
        self.user = user
        self.bet = max(1, self.settings.get_int(user.id, "default_bet"))
        self.header.pack(side="top", fill="x", before=self.container)
        self.nav.pack(side="bottom", fill="x", before=self.container)
        self.refresh_balance()
        self.show("home")

    def log_out(self):
        self.user = None
        self.header.pack_forget()
        self.nav.pack_forget()
        self.show("login")

    # ---- balance (read from the database) ----------------------------------
    @property
    def balance(self):
        return self.accounts.get_balance(self.user.id)

    def refresh_balance(self):
        """Call after anything that changes the balance."""
        if self.user is None:
            return
        balance = self.balance
        hidden = self.settings.get_bool(self.user.id, "hide_balance")
        self.balance_label.config(
            text=f"{Config.CURRENCY} ••••••" if hidden else money(balance))
        for page in self.pages.values():
            page.update_balance(balance)

    def _on_close(self):
        self.database.close()
        self.destroy()
