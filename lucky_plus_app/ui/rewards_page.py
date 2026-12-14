"""Rewards page: free credits, once every day."""
import tkinter as tk

from config import Config, Theme
from exceptions import AccountError
from ui.page import Page
from ui.widgets import FlatButton


class RewardsPage(Page):
    def build(self):
        tk.Label(self, text="🎁", bg=Theme.BG, font=(Theme.EMOJI, 70)).pack(pady=(50, 10))
        tk.Label(self, text="Daily Bonus", bg=Theme.BG, fg=Theme.GOLD,
                 font=(Theme.BOLD, 22)).pack()
        tk.Label(self, text=f"Claim {Config.CURRENCY}{Config.REWARD_AMOUNT} free credits\n"
                            "once every day.",
                 bg=Theme.BG, fg=Theme.WHITE, font=(Theme.ARIAL, 12)).pack(pady=12)
        self.claim_button = FlatButton(self, "", self.claim, Theme.GREEN, size=15, pady=8)
        self.claim_button.pack(pady=10, ipadx=30)
        self.message = tk.Label(self, text="", bg=Theme.BG, fg=Theme.GOLD,
                                font=(Theme.EMOJI, 12, "bold"), wraplength=360)
        self.message.pack(pady=10)

    def on_show(self, **options):
        self.message.config(text="")
        self._show_button()

    def _show_button(self):
        # ---- Read (is today's reward still available?) -> AccountRepository.reward_available()
        if self.app.accounts.reward_available(self.app.user.id):
            self.claim_button.config(text=f"CLAIM {Config.CURRENCY}{Config.REWARD_AMOUNT}")
            self.claim_button.set_style(Theme.GREEN, Theme.WHITE)
        else:
            self.claim_button.config(text="CLAIMED TODAY ✓")
            self.claim_button.set_style(Theme.PANEL, Theme.MUTED)

    def claim(self):
        try:
            # ---- Update (reward) -> AccountRepository.claim_reward()
            self.app.accounts.claim_reward(self.app.user.id)
        except AccountError as error:
            self.message.config(text=str(error), fg=Theme.WARN)
            self._show_button()
            return
        self.app.refresh_balance()
        self._show_button()
        self.message.config(
            text=f"🎉 {Config.CURRENCY}{Config.REWARD_AMOUNT} added!\nCome back tomorrow for more.",
            fg=Theme.GOLD)
