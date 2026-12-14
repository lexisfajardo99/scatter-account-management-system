"""
Settings page (scrollable).

To add a NEW setting:
  1. add its key + default in SettingsRepository.DEFAULTS
  2. add a widget in build() inside one of the cards (or make a new card with _section)
  3. load it in on_show() and save it with self.app.settings.set(...)
"""
import tkinter as tk
from tkinter import messagebox

from config import Config, Theme
from exceptions import AccountError
from ui.login_page import show_recovery_code
from ui.page import Page
from ui.widgets import FlatButton, LabeledEntry, TopBar
from validators import InputValidator


class SettingsPage(Page):
    scrollable = True
    show_scrollbar = True      # the only page that shows a bar; the others scroll with the wheel

    def build(self):
        TopBar(self.body, "Settings", lambda: self.app.show("menu")).pack(
            fill="x", padx=16, pady=(10, 10))

        # ---- Display -------------------------------------------------------
        card = self._section("Display")
        self.hide_balance = tk.BooleanVar(value=False)
        tk.Checkbutton(card, text="Hide my balance in the top bar", variable=self.hide_balance,
                       command=self._save_hide_balance, bg=Theme.PANEL, fg=Theme.WHITE,
                       selectcolor=Theme.BG, activebackground=Theme.PANEL,
                       activeforeground=Theme.GOLD, font=(Theme.FONT, 11),
                       anchor="w").pack(fill="x", pady=(6, 0))

        # ---- Games ---------------------------------------------------------
        card = self._section("Games")
        self.default_bet = LabeledEntry(card, f"Starting bet ({Config.CURRENCY})")
        self.default_bet.pack(fill="x")
        self._save_button(card, "Save starting bet", self._save_default_bet)
        self.max_bet = LabeledEntry(
            card, f"Highest bet allowed ({Config.CURRENCY})  -  type 0 for no limit")
        self.max_bet.pack(fill="x", pady=(10, 0))
        self._save_button(card, "Save bet limit", self._save_max_bet)
        tk.Label(card, text="Tip: a bet limit helps you stay in control.", bg=Theme.PANEL,
                 fg=Theme.MUTED, font=(Theme.FONT, 9)).pack(anchor="w", pady=(8, 0))

        # ---- Account: email ------------------------------------------------
        card = self._section("Change email")
        self.new_email = LabeledEntry(card, "New email")
        self.new_email.pack(fill="x")
        self.email_password = LabeledEntry(card, "Your password", show="*")
        self.email_password.pack(fill="x")
        self._save_button(card, "Save email", self._save_email)

        # ---- Account: password ---------------------------------------------
        card = self._section("Change password")
        self.current_password = LabeledEntry(card, "Current password", show="*")
        self.current_password.pack(fill="x")
        self.new_password = LabeledEntry(card, "New password", show="*")
        self.new_password.pack(fill="x")
        self.confirm_password = LabeledEntry(card, "Confirm new password", show="*")
        self.confirm_password.pack(fill="x")
        self._save_button(card, "Save password", self._save_password)

        # ---- Other ---------------------------------------------------------
        card = self._section("Other")
        FlatButton(card, "Reset settings to normal", self._reset, Theme.NAV, size=10,
                   pady=8).pack(fill="x", pady=(6, 8))
        FlatButton(card, "Log out", self.app.log_out, Theme.RED, size=10,
                   pady=8).pack(fill="x")
        tk.Frame(self.body, bg=Theme.BG, height=16).pack()  # space at the bottom

    # ---- layout helpers --------------------------------------------------
    def _section(self, title):
        card = tk.Frame(self.body, bg=Theme.PANEL, padx=14, pady=12,
                        highlightbackground=Theme.LINE, highlightthickness=1)
        card.pack(fill="x", padx=16, pady=(0, 12))
        tk.Label(card, text=title, bg=Theme.PANEL, fg=Theme.GOLD,
                 font=(Theme.FONT, 12, "bold")).pack(anchor="w")
        return card

    @staticmethod
    def _save_button(card, text, command):
        FlatButton(card, text, command, Theme.GREEN, size=10, pady=7).pack(
            fill="x", pady=(10, 0))

    @property
    def _uid(self):
        return self.app.user.id

    # ---- load ------------------------------------------------------------
    def on_show(self, **options):
        # ---- Read (saved settings) -> SettingsRepository.get_bool() / get_int()
        settings = self.app.settings
        self.hide_balance.set(settings.get_bool(self._uid, "hide_balance"))
        self.default_bet.set(str(settings.get_int(self._uid, "default_bet")))
        self.max_bet.set(str(settings.get_int(self._uid, "max_bet")))
        for field in (self.new_email, self.email_password, self.current_password,
                      self.new_password, self.confirm_password):
            field.clear()

    # ---- save ------------------------------------------------------------
    def _save_hide_balance(self):
        # ---- Update (setting) -> SettingsRepository.set()
        self.app.settings.set(self._uid, "hide_balance", "1" if self.hide_balance.get() else "0")
        self.app.refresh_balance()

    def _save_default_bet(self):
        try:
            value = InputValidator.whole_number(self.default_bet.get(), 1)
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            return
        # ---- Update (setting) -> SettingsRepository.set()
        self.app.settings.set(self._uid, "default_bet", value)
        self.app.bet = value
        messagebox.showinfo("Saved", "Your starting bet was saved.")

    def _save_max_bet(self):
        try:
            value = InputValidator.whole_number(self.max_bet.get(), 0)
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            return
        # ---- Update (setting) -> SettingsRepository.set()
        self.app.settings.set(self._uid, "max_bet", value)
        if value and self.app.bet > value:
            self.app.bet = value
        messagebox.showinfo("Saved", "Your bet limit was saved.")

    def _save_email(self):
        try:
            # ---- Update (email) -> AccountRepository.change_email()
            self.app.accounts.change_email(self._uid, self.email_password.get(),
                                           self.new_email.get())
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            return
        self.app.user = self.app.accounts.get_user(self._uid)
        self.new_email.clear()
        self.email_password.clear()
        messagebox.showinfo("Saved", "Your email was changed.")

    def _save_password(self):
        try:
            # ---- Update (password) -> AccountRepository.change_password()
            code = self.app.accounts.change_password(self._uid, self.current_password.get(),
                                              self.new_password.get(),
                                              self.confirm_password.get())
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            return
        for field in (self.current_password, self.new_password, self.confirm_password):
            field.clear()
        messagebox.showinfo("Saved", "Your password was changed.")
        show_recovery_code(code, self.app.user.username)

    def _reset(self):
        if not messagebox.askyesno("Reset settings",
                                   "Put all your settings back to normal?"):
            return
        # ---- Delete (saved settings) -> SettingsRepository.reset()
        self.app.settings.reset(self._uid)
        self.app.bet = self.app.settings.get_int(self._uid, "default_bet")
        self.on_show()
        self.app.refresh_balance()
        messagebox.showinfo("Done", "Your settings are back to normal.")
