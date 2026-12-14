"""Receipt page: the proof of one top up or withdraw (Read)."""
import tkinter as tk
from tkinter import filedialog, messagebox

from config import Theme
from exceptions import AccountError
from receipts import ReceiptFormatter
from ui.page import Page
from ui.widgets import FlatButton, LuckyLogo, TopBar


class ReceiptPage(Page):
    scrollable = True

    def build(self):
        self.transaction = None
        self.back_page = "wallet"
        self.back_options = {}

        self.topbar = TopBar(self.body, "Receipt", self._go_back)
        self.topbar.pack(fill="x", padx=16, pady=(10, 10))

        # the "paper" of the receipt
        paper = tk.Frame(self.body, bg=Theme.INPUT, padx=18, pady=16)
        paper.pack(fill="x", padx=16)
        LuckyLogo(paper, tile_size=12, text_size=14, bg=Theme.INPUT).pack()
        tk.Label(paper, text="OFFICIAL RECEIPT", bg=Theme.INPUT, fg=Theme.DARK_TEXT,
                 font=(Theme.FONT, 11, "bold")).pack(pady=(6, 0))
        self.status = tk.Label(paper, text="✔ Payment completed", bg=Theme.INPUT,
                               fg="#1b7f3b", font=(Theme.FONT, 11, "bold"))
        self.status.pack(pady=(4, 10))
        tk.Frame(paper, bg=Theme.DARK_TEXT, height=1).pack(fill="x")

        self.rows = tk.Frame(paper, bg=Theme.INPUT)
        self.rows.pack(fill="x", pady=8)
        self.value_labels = []
        for _ in range(9):
            row = tk.Frame(self.rows, bg=Theme.INPUT)
            row.pack(fill="x", pady=2)
            caption = tk.Label(row, text="", bg=Theme.INPUT, fg="#5a6b73",
                               font=(Theme.FONT, 10), anchor="w")
            caption.pack(side="left")
            value = tk.Label(row, text="", bg=Theme.INPUT, fg=Theme.DARK_TEXT,
                             font=(Theme.FONT, 10, "bold"), anchor="e", justify="right")
            value.pack(side="right")
            self.value_labels.append((caption, value))
        tk.Frame(paper, bg=Theme.DARK_TEXT, height=1).pack(fill="x")
        tk.Label(paper, text="Keep this receipt as your proof.", bg=Theme.INPUT,
                 fg="#5a6b73", font=(Theme.FONT, 9)).pack(pady=(8, 0))

        FlatButton(self.body, "Save receipt (.txt)", self.save, Theme.TEAL,
                   size=11).pack(fill="x", padx=16, pady=(14, 6))
        FlatButton(self.body, "Done", self._go_back, Theme.NAV,
                   size=11).pack(fill="x", padx=16, pady=(0, 16))

    def on_show(self, transaction_id=None, back="wallet", back_options=None, **options):
        self.back_page = back
        self.back_options = back_options or {}
        try:
            # ---- Read (receipt) -> AccountRepository.get_receipt()
            self.transaction = self.app.accounts.get_receipt(self.app.user.id, transaction_id)
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            self.app.show(back, **self.back_options)
            return
        rows = ReceiptFormatter.rows(self.app.user.username, self.transaction)
        for (caption, value), (caption_label, value_label) in zip(rows, self.value_labels):
            caption_label.config(text=caption)
            value_label.config(text=value)

    def save(self):
        if self.transaction is None:
            return
        name = f"Receipt {self.transaction.reference}.txt"
        path = filedialog.asksaveasfilename(
            title="Save receipt", initialfile=name, defaultextension=".txt",
            filetypes=[("Text file", "*.txt")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(ReceiptFormatter.as_text(self.app.user.username, self.transaction))
        except OSError:
            messagebox.showerror("Please check",
                                 "The receipt could not be saved.\nPlease choose another folder.")
            return
        messagebox.showinfo("Saved", "Your receipt was saved.")

    def _go_back(self):
        self.app.show(self.back_page, **self.back_options)
