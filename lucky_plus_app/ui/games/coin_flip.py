"""Game 3: Coin Flip (heads or tails)."""
import math
import random
import tkinter as tk

from config import Theme
from ui.games.base import GamePage
from ui.widgets import FlatButton


class CoinFlip(GamePage):
    title = "Coin Flip"
    emoji = "🪙"

    def build_play(self):
        self.pick = None
        self.coin = tk.Canvas(self.play, width=200, height=200, bg=Theme.BG,
                              highlightthickness=0)
        self.coin.pack(pady=(6, 0))
        self.draw_coin(1, "HEADS")

        tk.Label(self.play, text="Call it! Correct = double your bet", bg=Theme.BG,
                 fg=Theme.WHITE, font=(Theme.ARIAL, 11)).pack(pady=8)

        row = tk.Frame(self.play, bg=Theme.BG)
        row.pack()
        self.side_buttons = {}
        for side in ("HEADS", "TAILS"):
            button = tk.Button(row, text=side, width=8, relief="flat", cursor="hand2",
                               font=(Theme.ARIAL, 13, "bold"), bg=Theme.PANEL, fg=Theme.WHITE,
                               command=lambda s=side: self.choose(s))
            button.pack(side="left", padx=8)
            self.side_buttons[side] = button

        FlatButton(self.play, "🪙  FLIP", self.flip, "#e67e22", size=16, pady=4).pack(
            pady=16, ipadx=45)

    def draw_coin(self, scale, face):
        c = self.coin
        c.delete("all")
        rx = max(4, int(85 * abs(scale)))
        c.create_oval(100 - rx, 15, 100 + rx, 185, fill="#f4c20d", outline="#b8860b", width=5)
        if rx > 30:
            c.create_oval(100 - rx * 0.8, 30, 100 + rx * 0.8, 170, outline="#b8860b", width=2)
            c.create_text(100, 100, text=face, fill="#7a5a00",
                          font=(Theme.BOLD, max(8, int(22 * abs(scale)))))

    def choose(self, side):
        if self.busy:
            return
        self.pick = side
        for name, button in self.side_buttons.items():
            button.config(bg=Theme.GOLD if name == side else Theme.PANEL,
                          fg=Theme.DARK_TEXT if name == side else Theme.WHITE)

    def flip(self):
        if self.pick is None:
            self.say("Choose HEADS or TAILS first! 👆", "#ffcc80")
            return
        if not self.start_round():
            return
        self.final = random.choice(["HEADS", "TAILS"])
        self.pay(self.round_bet * 2 if self.final == self.pick else 0, self.final, self.pick)
        self.frame_no = 0
        self.animate()

    def animate(self):
        self.frame_no += 1
        if self.frame_no < 26:
            angle = self.frame_no * 0.55
            face = "HEADS" if math.cos(angle) >= 0 else "TAILS"
            self.draw_coin(math.cos(angle), face)
            self.after(50, self.animate)
        else:
            self.finish()

    def finish(self):
        self.draw_coin(1, self.final)
        bet = self.round_bet
        won = self.final == self.pick
        self.end_round(f"🎉 It's {self.final}! You won {bet} credits!",
                       f"💔 It's {self.final}. You lost {bet} credits.")
