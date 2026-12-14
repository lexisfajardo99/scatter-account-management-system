"""Profile page: account details (Read), log out, and Delete account."""
import tkinter as tk
from tkinter import messagebox, simpledialog

from config import Theme
from exceptions import AccountError
from ui.page import Page
from ui.widgets import FlatButton, TopBar, money


class ProfilePage(Page):
    scrollable = True

    def build(self):
        TopBar(self.body, "My profile", lambda: self.app.show("menu")).pack(
            fill="x", padx=16, pady=(10, 10))

        card = tk.Frame(self.body, bg=Theme.PANEL, padx=16, pady=10,
                        highlightbackground=Theme.LINE, highlightthickness=1)
        card.pack(fill="x", padx=16)
        self.values = {}
        for key in ("Username", "Email", "Member since", "Balance"):
            row = tk.Frame(card, bg=Theme.PANEL)
            row.pack(fill="x", pady=8)
            tk.Label(row, text=key, bg=Theme.PANEL, fg=Theme.MUTED,
                     font=(Theme.FONT, 10, "bold")).pack(side="left")
            value = tk.Label(row, text="", bg=Theme.PANEL, fg=Theme.WHITE,
                             font=(Theme.FONT, 11))
            value.pack(side="right")
            self.values[key] = value

        FlatButton(self.body, "Log out", self.app.log_out, Theme.NAV).pack(
            fill="x", padx=16, pady=(20, 8))
        FlatButton(self.body, "Delete my account", self.delete_account, Theme.RED).pack(
            fill="x", padx=16)

    def on_show(self, **options):
        user = self.app.accounts.get_user(self.app.user.id)  # Read
        self.values["Username"].config(text=user.username)
        self.values["Email"].config(text=user.email)
        self.values["Member since"].config(text=user.created_at[:10])
        self.values["Balance"].config(text=money(user.balance))

    def update_balance(self, balance):
        self.values["Balance"].config(text=money(balance))

    def delete_account(self):
        if not messagebox.askyesno(
                "Delete account",
                "Your account and all your records will be deleted for good.\n"
                "Do you want to continue?"):
            return
        password = simpledialog.askstring("Confirm", "Type your password to confirm:", show="*")
        if password is None:
            return
        try:
            # ---- Delete (account deletion) -> AccountRepository.delete_account()
            self.app.accounts.delete_account(self.app.user.id, password)
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            return
        messagebox.showinfo("Deleted", "Your account was deleted.")
        self.app.log_out()
