"""Home page: jackpot banner, the three games, and the free daily credits promo."""
import random
import tkinter as tk

from config import Config, Theme
from ui.page import Page
from ui.widgets import round_rect


class HomePage(Page):
    scrollable = True
    GAMES = [("Color Game", "🎲", "#c0392b", "#f39c12", "color"),
             ("Lucky Slots", "🎰", "#8e44ad", "#e056fd", "slots"),
             ("Coin Flip", "🪙", "#16a085", "#f4d03f", "coin")]

    def build(self):
        self.jackpot = 305_607_894.16

        # Jackpot banner
        self.banner = tk.Canvas(self.body, width=400, height=120, bg=Theme.BG,
                                highlightthickness=0)
        self.banner.pack(pady=(12, 4))
        round_rect(self.banner, 4, 10, 396, 110, 26, fill="#2a0a3d",
                   outline=Theme.GOLD, width=3)
        for x, emoji in [(30, "🪙"), (370, "🪙"), (62, "🎲"), (338, "💰")]:
            self.banner.create_text(x, 60, text=emoji, font=(Theme.EMOJI, 22))
        self.banner.create_text(200, 38, text="COLOR GAME JACKPOT", fill=Theme.GOLD,
                                font=(Theme.BOLD, 12))
        self.amount = self.banner.create_text(200, 75, fill=Theme.WHITE,
                                              font=(Theme.BOLD, 20))

        tk.Label(self.body, text="Popular Games", bg=Theme.BG, fg=Theme.WHITE,
                 font=(Theme.ARIAL, 18, "bold italic")).pack(anchor="w", padx=14, pady=(10, 6))

        row = tk.Frame(self.body, bg=Theme.BG)
        row.pack()
        for name, emoji, color1, color2, target in self.GAMES:
            self._make_card(row, name, emoji, color1, color2, target)

        promo = tk.Canvas(self.body, width=400, height=70, bg=Theme.BG, highlightthickness=0,
                          cursor="hand2")
        promo.pack(pady=18)
        round_rect(promo, 4, 4, 396, 66, 22, fill=Theme.PURPLE, outline=Theme.GOLD, width=2)
        promo.create_text(200, 24, text=f"🎉 FREE {Config.CURRENCY}{Config.REWARD_AMOUNT} EVERY DAY 🎉",
                          fill=Theme.GOLD, font=(Theme.EMOJI, 12, "bold"))
        promo.create_text(200, 48, text="Visit the Rewards tab to claim yours",
                          fill=Theme.WHITE, font=(Theme.ARIAL, 10))
        promo.bind("<Button-1>", lambda e: self.app.show("rewards"))

        self._tick()

    def _make_card(self, parent, name, emoji, color1, color2, target):
        card = tk.Canvas(parent, width=122, height=170, bg=Theme.BG, highlightthickness=0,
                         cursor="hand2")
        card.pack(side="left", padx=4)
        shape = round_rect(card, 4, 4, 118, 130, 20, fill=color1, outline=Theme.GOLD, width=2)
        card.create_oval(24, 28, 98, 102, fill=color2, outline="")
        card.create_text(61, 65, text=emoji, font=(Theme.EMOJI, 34))
        round_rect(card, 72, 8, 114, 28, 8, fill=Theme.RED)
        card.create_text(93, 18, text="5%", fill=Theme.WHITE, font=(Theme.ARIAL, 9, "bold"))
        card.create_text(61, 115, text="▶ PLAY", fill=Theme.WHITE,
                         font=(Theme.ARIAL, 9, "bold"))
        card.create_text(61, 150, text=name, fill=Theme.WHITE, font=(Theme.ARIAL, 11, "bold"))
        card.bind("<Button-1>", lambda e: self.app.show(target))
        card.bind("<Enter>", lambda e: card.itemconfig(shape, outline=Theme.WHITE))
        card.bind("<Leave>", lambda e: card.itemconfig(shape, outline=Theme.GOLD))

    def _tick(self):
        """Makes the jackpot number grow (just for show)."""
        self.jackpot += random.uniform(0.5, 40)
        self.banner.itemconfig(self.amount, text=f"{Config.CURRENCY}{self.jackpot:,.2f}")
        self.after(120, self._tick)
