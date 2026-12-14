"""GamePage - shared layout and betting logic for every game."""
import tkinter as tk

from config import Config, Theme
from exceptions import AccountError
from ui.page import Page
from ui.widgets import FlatButton, TopBar


class GamePage(Page):
    title = ""
    emoji = ""

    def build(self):
        self.busy = False

        TopBar(self, f"{self.emoji} {self.title}", lambda: self.app.show("home"),
               title_color=Theme.GOLD).pack(fill="x", padx=12, pady=(10, 0))

        self.play = tk.Frame(self, bg=Theme.BG)
        self.play.pack(fill="both", expand=True, pady=10)

        self.result = tk.Label(self, text="", bg=Theme.BG, fg=Theme.WHITE, height=2,
                               font=(Theme.EMOJI, 13, "bold"), wraplength=380)
        self.result.pack()

        self._build_bet_row()
        self._build_chips()
        self.build_play()

    def build_play(self):
        """Each game draws its own play area here."""
        raise NotImplementedError

    def _build_bet_row(self):
        """[-] [ type your bet ] [+]"""
        row = tk.Frame(self, bg=Theme.BG)
        row.pack(pady=(2, 4))
        tk.Label(row, text="BET", bg=Theme.BG, fg=Theme.GOLD,
                 font=(Theme.ARIAL, 12, "bold")).pack(side="left", padx=6)
        style = dict(bg=Theme.PANEL, fg=Theme.WHITE, activebackground=Theme.NAV,
                     activeforeground=Theme.GOLD, relief="flat", cursor="hand2",
                     font=(Theme.ARIAL, 14, "bold"), width=3)
        tk.Button(row, text="−", command=lambda: self.change_bet(-10), **style).pack(side="left")
        self.bet_var = tk.StringVar(value=str(self.app.bet))
        self.bet_entry = tk.Entry(row, textvariable=self.bet_var, width=9, justify="center",
                                  font=(Theme.ARIAL, 14, "bold"), bg=Theme.INPUT,
                                  fg=Theme.DARK_TEXT, relief="flat")
        self.bet_entry.pack(side="left", padx=6, ipady=4)
        self.bet_entry.bind("<Return>", lambda e: self.read_bet())
        self.bet_entry.bind("<FocusOut>", lambda e: self.read_bet())
        tk.Button(row, text="+", command=lambda: self.change_bet(10), **style).pack(side="left")

    def _build_chips(self):
        chips = tk.Frame(self, bg=Theme.BG)
        chips.pack(pady=(0, 12))
        for amount in (10, 50, 100, 500):
            tk.Button(chips, text=str(amount), width=5, relief="flat", cursor="hand2",
                      bg=Theme.NAV, fg=Theme.WHITE, activebackground=Theme.GOLD,
                      font=(Theme.ARIAL, 10, "bold"),
                      command=lambda a=amount: self.set_bet(a)).pack(side="left", padx=3)
        tk.Button(chips, text="MAX", width=5, relief="flat", cursor="hand2", bg=Theme.RED,
                  fg=Theme.WHITE, activebackground="#c0392b",
                  font=(Theme.ARIAL, 10, "bold"), command=self.bet_max).pack(side="left", padx=3)

    def on_show(self, **options):
        self.say("Pick your bet and play! 🍀")
        self.refresh_bets()

    # ----- betting helpers -----
    def set_bet(self, amount):
        if self.busy:
            return
        self.app.bet = max(1, int(amount))
        self.refresh_bets()

    def change_bet(self, delta):
        self.read_bet()
        self.set_bet(self.app.bet + delta)

    def bet_limit(self):
        """The highest bet the user allowed in Settings (0 = no limit)."""
        return self.app.settings.get_int(self.app.user.id, "max_bet")

    def bet_max(self):
        highest = int(self.app.balance)
        limit = self.bet_limit()
        self.set_bet(min(highest, limit) if limit else highest)

    def read_bet(self):
        """Read whatever the player typed in the bet box."""
        if not self.busy:
            try:
                self.app.bet = max(1, int(self.bet_var.get().replace(",", "").strip()))
            except ValueError:
                pass  # not a number -> keep the old bet
        self.refresh_bets()

    def refresh_bets(self):
        self.bet_var.set(str(self.app.bet))

    def say(self, text, color=Theme.WHITE):
        self.result.config(text=text, fg=color)

    # ----- one round: bet, play, pay -----
    def start_round(self):
        if self.busy:
            return False
        self.read_bet()
        limit = self.bet_limit()
        if limit and self.app.bet > limit:
            self.say(f"Your bet is higher than your limit of {Config.CURRENCY}{limit:,}.\n"
                     "You can change it in Settings.", Theme.WARN)
            return False
        try:
            # ---- Update (game -money) -> AccountRepository.place_bet()
            self.app.accounts.place_bet(self.app.user.id, self.app.bet)
            self.round_bet = self.app.bet    # changing the bet later cannot change this round
        except AccountError as error:
            self.say(str(error), Theme.WARN)
            return False
        self.app.refresh_balance()
        self.busy = True
        self.say("Good luck... 🤞")
        return True

    def pay(self, winnings, result, pick=""):
        """Saves the result BEFORE the animation, so leaving mid-round loses nothing."""
        self.winnings = winnings
        if winnings > 0:
            # ---- Update (game +money) -> AccountRepository.pay_winnings()
            self.app.accounts.pay_winnings(self.app.user.id, winnings)
        self.app.accounts.save_bet(self.app.user.id, self.title, pick, result,
                                   self.round_bet, winnings)

    def end_round(self, win_msg, lose_msg):
        self.busy = False
        self.app.refresh_balance()      # does nothing if logged out
        if self.winnings > 0:
            self.say(win_msg, Theme.GOLD)
            self.flash(10)
        else:
            self.say(lose_msg, Theme.WARN)

    def flash(self, times):
        if times <= 0:
            self.result.config(fg=Theme.GOLD)
            return
        self.result.config(fg=Theme.WHITE if times % 2 else Theme.GOLD)
        self.after(120, lambda: self.flash(times - 1))
