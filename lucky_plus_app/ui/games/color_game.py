"""Game 1: Color Game (3 dice, pick a color)."""
import random
import tkinter as tk

from config import Theme
from ui.games.base import GamePage
from ui.widgets import FlatButton, round_rect

COLORS = {"Yellow": "#f1c40f", "White": "#ecf0f1", "Pink": "#ff6fae",
          "Blue": "#3498db", "Red": "#e74c3c", "Green": "#2ecc71"}


class ColorGame(GamePage):
    title = "Color Game"
    emoji = "🎲"

    def build_play(self):
        self.pick = None
        self.dice = tk.Canvas(self.play, width=380, height=110, bg=Theme.BG,
                              highlightthickness=0)
        self.dice.pack()
        self.die_shapes, self.die_text = [], []
        for i in range(3):
            x = 20 + i * 125
            self.die_shapes.append(round_rect(self.dice, x, 10, x + 100, 100, 22,
                                              fill="#3d5a66", outline=Theme.WHITE, width=3))
            self.die_text.append(self.dice.create_text(x + 50, 55, text="?", fill=Theme.WHITE,
                                                       font=(Theme.BOLD, 32)))

        tk.Label(self.play, text="Pick a color 👇  (each match pays your bet)", bg=Theme.BG,
                 fg=Theme.WHITE, font=(Theme.ARIAL, 11)).pack(pady=(14, 6))

        grid = tk.Frame(self.play, bg=Theme.BG)
        grid.pack()
        self.tiles = {}
        for i, (name, color) in enumerate(COLORS.items()):
            wrap = tk.Frame(grid, bg=Theme.BG, padx=3, pady=3)
            wrap.grid(row=i // 3, column=i % 3, padx=2, pady=2)
            tile = tk.Label(wrap, text=name, bg=color, fg=Theme.DARK_TEXT, width=9, height=3,
                            font=(Theme.ARIAL, 11, "bold"), cursor="hand2")
            tile.pack()
            tile.bind("<Button-1>", lambda e, n=name: self.choose(n))
            self.tiles[name] = wrap

        FlatButton(self.play, "🎲  ROLL", self.roll, Theme.RED, size=16, pady=4).pack(
            pady=16, ipadx=40)

    def choose(self, name):
        if self.busy:
            return
        self.pick = name
        for tile_name, wrap in self.tiles.items():
            wrap.config(bg=Theme.WHITE if tile_name == name else Theme.BG)

    def roll(self):
        if self.pick is None:
            self.say("Pick a color first! 👆", "#ffcc80")
            return
        if not self.start_round():
            return
        self.frame_no = 0
        self.final = [random.choice(list(COLORS)) for _ in range(3)]
        matches = self.final.count(self.pick)
        self.pay(self.round_bet * (matches + 1) if matches else 0,
                 ", ".join(self.final), self.pick)
        self.animate()

    def animate(self):
        self.frame_no += 1
        for i in range(3):
            stop = 10 + i * 5
            name = random.choice(list(COLORS)) if self.frame_no < stop else self.final[i]
            self.dice.itemconfig(self.die_shapes[i], fill=COLORS[name])
            self.dice.itemconfig(self.die_text[i], text="?" if self.frame_no < stop else "")
        if self.frame_no < 20:
            self.after(70, self.animate)
        else:
            self.finish()

    def finish(self):
        bet = self.round_bet
        matches = self.final.count(self.pick)
        self.end_round(
            f"🎉 {matches} match{'es' if matches > 1 else ''}! You won {bet * matches} credits!",
            f"💔 No match. You lost {bet} credits.")
