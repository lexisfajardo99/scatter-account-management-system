"""Menu page: greeting, balance, Top up / Withdraw buttons, and the tab lists."""
import tkinter as tk

from config import Config, Theme
from ui.page import Page
from ui.widgets import FlatButton, bind_all_children, money


class MenuPage(Page):
    scrollable = True
    TABS = {
        "General": [("👤", "My profile"), ("👛", "My wallet"), ("⚙️", "Settings"),
                    ("🛡️", "Responsible play"), ("❓", "Help & FAQ"), ("🚪", "Log out")],
        "History": [("⬆️", "Top up history"), ("⬇️", "Withdraw history"),
                    ("🎲", "Bet history"),
                    ("📜", "All history")],
        "Rewards": [("🎁", "Daily bonus")],
    }

    def build(self):
        self.show_balance = False
        self._balance = 0.0

        # support shortcut
        head = tk.Frame(self.body, bg=Theme.BG)
        head.pack(fill="x", padx=16, pady=(10, 8))
        support = tk.Label(head, text="🎧", bg=Theme.PANEL, fg=Theme.WHITE,
                           font=(Theme.EMOJI, 13), width=3, cursor="hand2")
        support.pack(side="right")
        support.bind("<Button-1>", lambda e: self.app.show("info", topic="help"))

        # hero card
        hero = tk.Frame(self.body, bg=Theme.HERO, padx=18, pady=16)
        hero.pack(fill="x", padx=16)
        who = tk.Frame(hero, bg=Theme.HERO)
        who.pack(fill="x")
        tk.Label(who, text="👤", bg=Theme.NAV, fg=Theme.WHITE, font=(Theme.EMOJI, 20),
                 width=3).pack(side="left")
        info = tk.Frame(who, bg=Theme.HERO)
        info.pack(side="left", padx=12)
        self.greeting = tk.Label(info, text="", bg=Theme.HERO, fg=Theme.WHITE,
                                 font=(Theme.FONT, 15, "bold"))
        self.greeting.pack(anchor="w")
        self.member = tk.Label(info, text="", bg=Theme.HERO, fg=Theme.MUTED,
                               font=(Theme.FONT, 9))
        self.member.pack(anchor="w")

        row = tk.Frame(hero, bg=Theme.HERO)
        row.pack(fill="x", pady=(16, 0))
        tk.Label(row, text="Credit balance", bg=Theme.HERO, fg=Theme.MUTED,
                 font=(Theme.FONT, 10)).pack(side="left")
        self.eye = tk.Label(row, text="Show", bg=Theme.HERO, fg=Theme.WHITE,
                            font=(Theme.FONT, 10, "bold"), cursor="hand2")
        self.eye.pack(side="right")
        self.eye.bind("<Button-1>", lambda e: self._toggle_balance())
        self.balance_label = tk.Label(hero, text="", bg=Theme.HERO, fg=Theme.GOLD,
                                      font=(Theme.FONT, 24, "bold"))
        self.balance_label.pack(anchor="w")

        buttons = tk.Frame(hero, bg=Theme.HERO)
        buttons.pack(fill="x", pady=(12, 0))
        buttons.columnconfigure((0, 1), weight=1, uniform="b")
        FlatButton(buttons, "Top up", lambda: self.app.show("wallet", mode="topup"),
                   Theme.GREEN).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        FlatButton(buttons, "Withdraw", lambda: self.app.show("wallet", mode="withdraw"),
                   Theme.TEAL).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        # tabs
        self.tab_buttons = {}
        tabbar = tk.Frame(self.body, bg=Theme.BG)
        tabbar.pack(fill="x", padx=16, pady=(14, 8))
        for name in self.TABS:
            button = FlatButton(tabbar, name, lambda n=name: self._select_tab(n),
                                Theme.PANEL, fg=Theme.MUTED, size=10, pady=8)
            button.pack(side="left", expand=True, fill="x", padx=2)
            self.tab_buttons[name] = button

        self.list_frame = tk.Frame(self.body, bg=Theme.PANEL,
                                   highlightbackground=Theme.LINE, highlightthickness=1)
        self.list_frame.pack(fill="x", padx=16, pady=(0, 16))
        self._select_tab("General")

    def on_show(self, **options):
        self.greeting.config(text=f"Hi, {self.app.user.username}")
        self.member.config(text=f"Member since {self.app.user.created_at[:4]}")
        self.update_balance(self.app.balance)

    # ---- balance ---------------------------------------------------------
    def update_balance(self, balance):
        self._balance = balance
        self.balance_label.config(
            text=money(balance) if self.show_balance else f"{Config.CURRENCY} ••••••")
        self.eye.config(text="Hide" if self.show_balance else "Show")

    def _toggle_balance(self):
        self.show_balance = not self.show_balance
        self.update_balance(self._balance)

    # ---- tabs ------------------------------------------------------------
    def _action_for(self, text):
        return {
            "My profile": lambda: self.app.show("profile"),
            "My wallet": lambda: self.app.show("wallet", mode="topup"),
            "Settings": lambda: self.app.show("settings"),
            "Responsible play": lambda: self.app.show("info", topic="responsible"),
            "Help & FAQ": lambda: self.app.show("info", topic="help"),
            "Top up history": lambda: self.app.show("history", kind="topup"),
            "Withdraw history": lambda: self.app.show("history", kind="withdraw"),
            "All history": lambda: self.app.show("history", kind="all"),
            "Bet history": lambda: self.app.show("bets"),
            "Daily bonus": lambda: self.app.show("rewards"),
            "Log out": self.app.log_out,
        }[text]

    def _select_tab(self, name):
        for tab, button in self.tab_buttons.items():
            selected = tab == name
            button.set_style(Theme.GOLD if selected else Theme.PANEL,
                             Theme.DARK_TEXT if selected else Theme.MUTED)
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        for icon, text in self.TABS[name]:
            row = tk.Frame(self.list_frame, bg=Theme.PANEL, padx=14, pady=10, cursor="hand2")
            row.pack(fill="x")
            tk.Label(row, text=icon, bg=Theme.NAV, fg=Theme.WHITE, font=(Theme.EMOJI, 12),
                     width=3).pack(side="left")
            tk.Label(row, text=text, bg=Theme.PANEL, fg=Theme.WHITE,
                     font=(Theme.FONT, 12)).pack(side="left", padx=10)
            tk.Label(row, text="›", bg=Theme.PANEL, fg=Theme.MUTED,
                     font=(Theme.FONT, 14)).pack(side="right")
            tk.Frame(self.list_frame, bg=Theme.LINE, height=1).pack(fill="x")
            bind_all_children(row, self._action_for(text))
