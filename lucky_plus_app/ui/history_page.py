"""History page: the user's transactions (Read)."""
import tkinter as tk
from tkinter import messagebox, ttk

from config import Theme
from models import TransactionType
from ui.page import Page
from ui.widgets import FlatButton, TopBar


class HistoryPage(Page):
    KINDS = {
        "topup": ("Top up history", (TransactionType.TOP_UP,)),
        "withdraw": ("Withdraw history", (TransactionType.WITHDRAW,)),
        "all": ("All history", None),
    }

    def build(self):
        self.topbar = TopBar(self, "History", lambda: self.app.show("menu"))
        self.topbar.pack(fill="x", padx=16, pady=(10, 10))

        columns = (("time", "Time", 130), ("type", "Type", 75),
                   ("amount", "Amount", 80), ("balance", "Balance", 85))
        self.tree = ttk.Treeview(self, columns=[c[0] for c in columns], show="headings",
                                 height=16, style="Lucky.Treeview")
        for key, text, width in columns:
            self.tree.heading(key, text=text)
            self.tree.column(key, width=width, anchor="w")
        self.tree.pack(fill="x", padx=16)
        self.tree.bind("<Double-1>", lambda e: self.open_receipt())

        self.receipt_button = FlatButton(self, "View receipt", self.open_receipt, Theme.TEAL,
                                         size=11, pady=8)
        self.receipt_button.pack(fill="x", padx=16, pady=(10, 0))
        self.hint = tk.Label(self, text="Choose a top up or withdraw, then press View receipt.",
                             bg=Theme.BG, fg=Theme.MUTED, font=(Theme.FONT, 9))
        self.hint.pack(pady=(4, 0))

        self._types = {}
        self.empty = tk.Label(self, text="", bg=Theme.BG, fg=Theme.MUTED,
                              font=(Theme.FONT, 11))
        self.empty.pack(pady=10)

    def on_show(self, kind="all", **options):
        self.kind = kind
        title, kinds = self.KINDS[kind]
        self.topbar.set_title(title)
        # ---- Read (history) -> AccountRepository.get_transactions()
        rows = self.app.accounts.get_transactions(self.app.user.id, kinds)
        self.tree.delete(*self.tree.get_children())
        for t in rows:
            self.tree.insert("", "end", iid=str(t.id), values=(
                t.created_at, t.type, f"{t.amount:+,.2f}", f"{t.balance_after:,.2f}"))
        self._types = {str(t.id): t.type for t in rows}
        self.empty.config(text="" if rows else "Nothing here yet.")

    def open_receipt(self):
        """Receipts exist for top up and withdraw (cash out)."""
        chosen = self.tree.selection()
        if not chosen:
            messagebox.showinfo("Receipt", "Please choose a top up or withdraw first.")
            return
        if self._types.get(chosen[0]) not in (TransactionType.TOP_UP, TransactionType.WITHDRAW):
            messagebox.showinfo("Receipt", "Receipts are only for top up and withdraw.")
            return
        self.app.show("receipt", transaction_id=int(chosen[0]), back="history",
                      back_options={"kind": self.kind})
