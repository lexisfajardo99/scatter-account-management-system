"""Bet history page: every game round (Read)."""
import tkinter as tk
from tkinter import ttk

from config import Theme
from ui.page import Page
from ui.widgets import TopBar


class BetHistoryPage(Page):
    def build(self):
        TopBar(self, "Bet history", lambda: self.app.show("menu")).pack(
            fill="x", padx=16, pady=(10, 10))
        columns = (("time", "Time", 130), ("game", "Game", 100),
                   ("bet", "Bet", 70), ("net", "Win/Loss", 80))
        self.tree = ttk.Treeview(self, columns=[c[0] for c in columns], show="headings",
                                 height=16, style="Lucky.Treeview")
        for key, text, width in columns:
            self.tree.heading(key, text=text)
            self.tree.column(key, width=width, anchor="w")
        self.tree.pack(fill="x", padx=16)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show_details())
        self.details = tk.Label(self, text="", bg=Theme.BG, fg=Theme.MUTED,
                                font=(Theme.EMOJI, 11), wraplength=360)
        self.details.pack(pady=10)

    def on_show(self, **options):
        # ---- Read (bet history) -> AccountRepository.get_bets()
        rows = self.app.accounts.get_bets(self.app.user.id)
        self.tree.delete(*self.tree.get_children())
        self._details = {}
        for r in rows:
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["created_at"], r["game"], f"{r['bet']:,.2f}",
                f"{r['payout'] - r['bet']:+,.2f}"))
            pick = f"Your pick: {r['pick']}   |   " if r["pick"] else ""
            self._details[str(r["id"])] = f"{pick}Result: {r['result']}"
        self.details.config(
            text="Choose a bet to see the result." if rows else "No bets yet.")

    def show_details(self):
        chosen = self.tree.selection()
        if chosen:
            self.details.config(text=self._details[chosen[0]])
