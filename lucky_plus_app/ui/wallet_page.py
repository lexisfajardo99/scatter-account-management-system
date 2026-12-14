"""Wallet page: Top up and Withdraw (Update the balance)."""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from config import Config, Theme
from exceptions import AccountError
from ui.page import Page
from ui.widgets import FlatButton, LabeledEntry, TopBar, money
from validators import InputValidator


class WalletPage(Page):
    scrollable = True
    QUICK_AMOUNTS = (100, 500, 1000, 5000)

    def build(self):
        self.mode = "topup"
        self.method = tk.StringVar(value=Config.MOBILE_METHODS[0])
        self.group = "ewallet"      # which tab is open: "ewallet" or "bank"

        TopBar(self.body, "My wallet", lambda: self.app.show("menu")).pack(
            fill="x", padx=16, pady=(10, 10))

        balance_card = self._card()
        tk.Label(balance_card, text="Available balance", bg=Theme.PANEL, fg=Theme.MUTED,
                 font=(Theme.FONT, 10, "bold")).pack(side="left")
        self.balance_label = tk.Label(balance_card, text="", bg=Theme.PANEL, fg=Theme.GOLD,
                                      font=(Theme.FONT, 15, "bold"))
        self.balance_label.pack(side="right")

        # Top up / Withdraw switch
        switch = tk.Frame(self.body, bg=Theme.BG)
        switch.pack(fill="x", padx=16, pady=12)
        self.seg_top = FlatButton(switch, "Top up", lambda: self.set_mode("topup"), Theme.GREEN)
        self.seg_wd = FlatButton(switch, "Withdraw", lambda: self.set_mode("withdraw"),
                                 Theme.PANEL, fg=Theme.MUTED)
        self.seg_top.pack(side="left", expand=True, fill="x", padx=(0, 3))
        self.seg_wd.pack(side="left", expand=True, fill="x", padx=(3, 0))

        # payment method
        method_card = self._card(gap_below=12)
        self.method_title = tk.Label(method_card, text="Pay with", bg=Theme.PANEL,
                                     fg=Theme.WHITE, font=(Theme.FONT, 11, "bold"))
        self.method_title.pack(anchor="w")

        # two separate tabs, so e-wallets and banks are never mixed
        tabs = tk.Frame(method_card, bg=Theme.PANEL)
        tabs.pack(fill="x", pady=(8, 4))
        self.group_tabs = {}
        for group, text in (("ewallet", "📱 E-wallet"), ("bank", "🏦 Bank account")):
            tab = FlatButton(tabs, text, lambda g=group: self.set_group(g), Theme.NAV,
                             size=10, pady=7)
            tab.pack(side="left", expand=True, fill="x", padx=2)
            self.group_tabs[group] = tab

        self.fields = tk.Frame(method_card, bg=Theme.PANEL)
        self.fields.pack(fill="x")

        # ---- E-wallet tab: GCash or PayMaya + mobile number
        self.mobile_frame = tk.Frame(self.fields, bg=Theme.PANEL)
        radios = tk.Frame(self.mobile_frame, bg=Theme.PANEL)
        radios.pack(fill="x", pady=(6, 0))
        for method in Config.MOBILE_METHODS:
            tk.Radiobutton(radios, text=method, value=method, variable=self.method,
                           command=lambda: self.error.config(text=""), bg=Theme.PANEL,
                           fg=Theme.WHITE, selectcolor=Theme.BG,
                           activebackground=Theme.PANEL, activeforeground=Theme.GOLD,
                           font=(Theme.FONT, 10, "bold")).pack(side="left", expand=True)
        self.mobile = LabeledEntry(self.mobile_frame, "Mobile number (09XX XXX XXXX)")
        self.mobile.pack(fill="x")

        # ---- Bank account tab: bank list, account number and name
        self.bank_frame = tk.Frame(self.fields, bg=Theme.PANEL)
        tk.Label(self.bank_frame, text="Choose your bank", bg=Theme.PANEL, fg=Theme.MUTED,
                 font=(Theme.FONT, 9, "bold")).pack(anchor="w", pady=(8, 2))
        self.bank = ttk.Combobox(self.bank_frame, state="readonly", font=(Theme.FONT, 11),
                                 values=Config.BANKS)
        self.bank.pack(fill="x")
        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bank.bind(event, self._scroll_from_bank)
        self.account_number = LabeledEntry(self.bank_frame, "Account number")
        self.account_number.pack(fill="x")
        self.account_name = LabeledEntry(self.bank_frame, "Account name")
        self.account_name.pack(fill="x")

        # amount
        amount_card = self._card(gap_below=12)
        self.amount = LabeledEntry(amount_card, f"Amount ({Config.CURRENCY})")
        self.amount.pack(fill="x")
        chips = tk.Frame(amount_card, bg=Theme.PANEL)
        chips.pack(fill="x", pady=(8, 0))
        for value in self.QUICK_AMOUNTS:
            FlatButton(chips, f"{Config.CURRENCY}{value:,}", lambda v=value: self.amount.set(str(v)),
                       Theme.NAV, size=9, pady=5).pack(side="left", padx=(0, 6), ipadx=6)
        self.error = tk.Label(amount_card, text="", bg=Theme.PANEL, fg=Theme.WARN,
                              font=(Theme.FONT, 9), wraplength=320, justify="left")
        self.error.pack(anchor="w", pady=(6, 0))

        self.submit_button = FlatButton(self.body, "Top up now", self.submit, Theme.GREEN,
                                        size=13, pady=12)
        self.submit_button.pack(fill="x", padx=16)
        tk.Frame(self.body, bg=Theme.BG, height=16).pack()  # space at the bottom

        self.set_group("ewallet")
        self.set_mode("topup")

    def _card(self, gap_below=0):
        """A panel with a border. gap_below = empty space under it."""
        card = tk.Frame(self.body, bg=Theme.PANEL, padx=14, pady=12,
                        highlightbackground=Theme.LINE, highlightthickness=1)
        card.pack(fill="x", padx=16, pady=(0, gap_below))
        return card

    def _scroll_from_bank(self, event):
        """Wheel over the bank box scrolls the page (it must not change the chosen bank)."""
        self._scroll.on_wheel(event)
        return "break"

    # ---- page events -----------------------------------------------------
    def on_show(self, mode=None, **options):
        if mode:
            self.set_mode(mode)
        self.update_balance(self.app.balance)
        self.error.config(text="")

    def update_balance(self, balance):
        self.balance_label.config(text=money(balance))

    # ---- screen state ----------------------------------------------------
    def set_group(self, group):
        """Opens the E-wallet tab or the Bank account tab."""
        self.group = group
        for name, tab in self.group_tabs.items():
            chosen = name == group
            tab.set_style(Theme.GOLD if chosen else Theme.NAV,
                          Theme.DARK_TEXT if chosen else Theme.WHITE)
        self.mobile_frame.pack_forget()
        self.bank_frame.pack_forget()
        (self.bank_frame if group == "bank" else self.mobile_frame).pack(fill="x")
        if hasattr(self, "error"):      # not made yet while the page is built
            self.error.config(text="")

    def set_mode(self, mode):
        self.mode = mode
        top_up = mode == "topup"
        self.seg_top.set_style(Theme.GREEN if top_up else Theme.PANEL,
                               Theme.WHITE if top_up else Theme.MUTED)
        self.seg_wd.set_style(Theme.TEAL if not top_up else Theme.PANEL,
                              Theme.WHITE if not top_up else Theme.MUTED)
        self.method_title.config(text="Pay with" if top_up else "Send money to")
        self.submit_button.config(text="Top up now" if top_up else "Withdraw now",
                                  bg=Theme.GREEN if top_up else Theme.TEAL)
        self.error.config(text="")

    # ---- submit ----------------------------------------------------------
    def _method(self):
        """GCash / PayMaya from the E-wallet tab, or the chosen bank."""
        if self.group == "ewallet":
            return self.method.get()
        if not self.bank.get():
            raise AccountError("Please choose a bank.")
        return self.bank.get()

    def _destination(self):
        """The account number typed for the chosen method (after it is checked)."""
        method = self._method()
        if method in Config.MOBILE_METHODS:
            value = self.mobile.get()
        else:
            value = self.account_number.get()
            InputValidator.account_number(value)
            InputValidator.account_name(self.account_name.get())
        InputValidator.payment_account(method, value)
        return value

    def submit(self):
        top_up = self.mode == "topup"
        try:
            method = self._method()
            account = self._destination()
            amount = InputValidator.amount(self.amount.get(), Config.MIN_WALLET_AMOUNT)
            if not top_up and amount > self.app.balance:
                raise AccountError(
                    "The amount is higher than your balance.\nPlease type a smaller amount.")
            hidden = InputValidator.payment_account(method, account)
            # ---- Confirmation of payment: show the summary, ask for the password again
            password = simpledialog.askstring(
                "Confirm payment",
                f"{'Top up' if top_up else 'Withdraw (cash out)'}: {money(amount)}\n"
                f"Payment method: {method}\n"
                f"Account: {hidden}\n\n"
                "Type your password to confirm the payment:",
                show="*", parent=self.app)
            if password is None:
                self.error.config(text="Payment cancelled.\nNothing was changed.")
                return
            # ---- Update (top up / withdraw) -> AccountRepository.top_up() / withdraw()
            pay = self.app.accounts.top_up if top_up else self.app.accounts.withdraw
            receipt = pay(self.app.user.id, amount, method, account, password)
        except AccountError as error:
            self.error.config(text=str(error))
            return
        self.error.config(text="")
        self.amount.clear()
        self.mobile.clear()
        self.account_number.clear()
        self.account_name.clear()
        self.app.refresh_balance()
        messagebox.showinfo(
            "Payment confirmed",
            f"Your {'top up' if top_up else 'withdraw'} of {money(amount)} "
            f"was completed.\nReceipt no.: {receipt.reference}")
        self.app.show("receipt", transaction_id=receipt.id, back="wallet",
                      back_options={"mode": self.mode})
