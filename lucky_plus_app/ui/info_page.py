"""Info pages: Responsible play and Help & FAQ (plain text, easy to edit below)."""
import tkinter as tk

from config import Config, Theme
from ui.page import Page
from ui.widgets import TopBar

C = Config.CURRENCY


class InfoPage(Page):
    scrollable = True

    # To add or change text, edit this list. Each item is (heading, text).
    TOPICS = {
        "responsible": ("Responsible play", [
            ("Play for fun",
             "Games should be fun. Only play with money you can afford to lose, "
             "and never use money meant for bills, food, or school."),
            ("Set a limit",
             "Open Settings and set a bet limit. The app will not let you bet more "
             "than your limit."),
            ("Take breaks",
             "Step away often. If you feel tired, upset, or rushed, stop playing."),
            ("Do not chase losses",
             "Losing a round does not make the next win more likely. Trying to win "
             "your money back usually leads to losing more."),
            ("Ask for help",
             "If playing stops being fun, or you cannot stop, talk to someone you "
             "trust. You can also delete your account any time from My profile."),
        ]),
        "help": ("Help & FAQ", [
            ("How do I add money?",
             f"Go to Menu, then Wallet, then Top up. The smallest amount is "
             f"{C}{Config.MIN_WALLET_AMOUNT}."),
            ("How do I take money out?",
             f"Go to Menu, then Wallet, then Withdraw. The smallest amount is "
             f"{C}{Config.MIN_WALLET_AMOUNT}, and you cannot withdraw more than your balance."),
            ("How do I get free credits?",
             f"Open the Rewards tab and press Claim. You get {C}{Config.REWARD_AMOUNT} "
             "once every day."),
            ("How do the games work?",
             "Pick a game on the Home page, choose your bet, and play. Your bet is "
             "taken first. If you win, the winnings are added to your balance."),
            ("Where can I see my records?",
             "Go to Menu, then the History tab. It shows your top ups, withdrawals, "
             "bets, wins, and rewards."),
            ("How do I change my password or email?",
             "Go to Menu, then Settings. The account sections are near the bottom."),
            ("How do I delete my account?",
             "Go to Menu, then My profile, then Delete my account. You must type your "
             "password. This cannot be undone."),
        ]),
    }

    def build(self):
        self.topbar = TopBar(self.body, "", lambda: self.app.show("menu"))
        self.topbar.pack(fill="x", padx=16, pady=(10, 10))
        self.content = tk.Frame(self.body, bg=Theme.BG)
        self.content.pack(fill="x", padx=16, pady=(0, 16))

    def on_show(self, topic="help", **options):
        title, sections = self.TOPICS[topic]
        self.topbar.set_title(title)
        for widget in self.content.winfo_children():
            widget.destroy()
        for heading, text in sections:
            card = tk.Frame(self.content, bg=Theme.PANEL, padx=14, pady=10,
                            highlightbackground=Theme.LINE, highlightthickness=1)
            card.pack(fill="x", pady=(0, 10))
            tk.Label(card, text=heading, bg=Theme.PANEL, fg=Theme.GOLD,
                     font=(Theme.FONT, 11, "bold")).pack(anchor="w")
            tk.Label(card, text=text, bg=Theme.PANEL, fg=Theme.WHITE, font=(Theme.FONT, 10),
                     wraplength=320, justify="left").pack(anchor="w", pady=(4, 0))
