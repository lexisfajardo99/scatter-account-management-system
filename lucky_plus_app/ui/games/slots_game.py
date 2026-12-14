"""Game 2: Lucky Slots (3 reels)."""
import random
import tkinter as tk

from config import Theme
from ui.games.base import GamePage
from ui.widgets import FlatButton

SYMBOLS = ["🍒", "🍋", "🔔", "⭐", "🍀", "💎"]


class SlotsGame(GamePage):
    title = "Lucky Slots"
    emoji = "🎰"

    def build_play(self):
        tk.Label(self.play, text="💎 JACKPOT 💎", bg=Theme.BG, fg=Theme.GOLD,
                 font=(Theme.EMOJI, 18, "bold")).pack(pady=(10, 6))

        machine = tk.Frame(self.play, bg=Theme.PURPLE, padx=10, pady=10)
        machine.pack()
        inner = tk.Frame(machine, bg=Theme.GOLD, padx=4, pady=4)
        inner.pack()
        self.reels = []
        for _ in range(3):
            reel = tk.Label(inner, text="❓", bg=Theme.WHITE, width=2, padx=8, pady=6,
                            font=(Theme.EMOJI, 50))
            reel.pack(side="left", padx=3)
            self.reels.append(reel)

        tk.Label(self.play, text="3 same = x10   •   💎💎💎 = x25   •   2 same = x1.5",
                 bg=Theme.BG, fg=Theme.WHITE, font=(Theme.ARIAL, 10)).pack(pady=14)

        FlatButton(self.play, "🎰  SPIN", self.spin, Theme.GREEN, size=18, pady=6).pack(
            pady=10, ipadx=50)

    def spin(self):
        if not self.start_round():
            return
        self.frame_no = 0
        self.final = [random.choice(SYMBOLS) for _ in range(3)]
        self.pay(self.payout()[0], " ".join(self.final))
        self.animate()

    def animate(self):
        self.frame_no += 1
        for i in range(3):
            stop = 12 + i * 8
            if self.frame_no < stop:
                self.reels[i].config(text=random.choice(SYMBOLS))
            elif self.frame_no == stop:
                self.reels[i].config(text=self.final[i])
        if self.frame_no < 12 + 2 * 8:
            self.after(60, self.animate)
        else:
            self.finish()

    def payout(self):
        """(winnings, message for this spin)"""
        bet = self.round_bet
        best = max(self.final.count(s) for s in set(self.final))
        if best == 3:
            multiplier = 25 if self.final[0] == "💎" else 10
            return bet * multiplier, f"🎊 JACKPOT x{multiplier}! You won {bet * multiplier} credits!"
        if best == 2:
            win = round(bet * 1.5, 2)
            return win, f"✨ Two of a kind! You won {win:g} credits!"
        return 0, ""

    def finish(self):
        self.end_round(self.payout()[1], f"💔 No luck. You lost {self.round_bet} credits.")
