"""Login, Sign-up and Password recovery pages (same layout, different fields)."""
import tkinter as tk
from tkinter import filedialog, messagebox

from config import Theme
from exceptions import AccountError
from ui.page import Page
from ui.widgets import FlatButton, LabeledEntry, LuckyLogo


def show_recovery_code(code, username):
    """Shows the code once and offers to save it as a .txt file."""
    while messagebox.askyesno(
            "Save your recovery code",
            f"Your recovery code is:\n\n{code}\n\n"
            "You need it if you forget your password. It is shown only once.\n\n"
            "Save it as a text file?\n(Choose No only if you already wrote it down.)"):
        path = filedialog.asksaveasfilename(
            title="Save recovery code", initialfile=f"Recovery code {username}.txt",
            defaultextension=".txt", filetypes=[("Text file", "*.txt")])
        if not path:
            continue          # cancelled: show the code again
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(f"Lucky Plus\nUsername: {username}\nRecovery code: {code}\n")
        except OSError:
            messagebox.showerror("Please check",
                                 "The file could not be saved.\nPlease choose another folder.")
            continue
        messagebox.showinfo("Saved", "Your recovery code was saved.\nKeep the file private.")
        return


class AuthPage(Page):
    """Shared layout: big logo + a card. Subclasses add the fields and the submit action."""
    title = ""
    button_text = ""
    switch_text = ""
    switch_target = ""

    def build(self):
        LuckyLogo(self, tile_size=22, text_size=26, bg=Theme.BG).pack(pady=(70, 30))
        card = tk.Frame(self, bg=Theme.PANEL)
        card.pack(fill="x", padx=24)
        inner = tk.Frame(card, bg=Theme.PANEL)
        inner.pack(fill="x", padx=18, pady=18)

        tk.Label(inner, text=self.title, bg=Theme.PANEL, fg=Theme.WHITE,
                 font=(Theme.FONT, 16, "bold")).pack(anchor="w")
        self.fields = []
        self.secret_fields = []      # the password boxes (hidden with * until "Show password")
        self.build_fields(inner)
        self._add_show_password(inner)

        FlatButton(inner, self.button_text, self.submit, Theme.RED).pack(fill="x", pady=(18, 8))
        switch = tk.Label(inner, text=self.switch_text, bg=Theme.PANEL, fg=Theme.MUTED,
                          font=(Theme.FONT, 10), cursor="hand2")
        switch.pack()
        switch.bind("<Button-1>", lambda e: self.app.show(self.switch_target))

    def add_field(self, parent, caption, show=None):
        field = LabeledEntry(parent, caption, show=show, on_enter=self.submit)
        field.pack(fill="x")
        self.fields.append(field)
        if show:
            self.secret_fields.append(field)
        return field

    def _add_show_password(self, parent):
        self.show_password = tk.BooleanVar(value=False)
        tk.Checkbutton(parent, text="Show password", variable=self.show_password,
                       command=self._toggle_password, bg=Theme.PANEL, fg=Theme.WHITE,
                       selectcolor=Theme.BG, activebackground=Theme.PANEL,
                       activeforeground=Theme.GOLD, cursor="hand2",
                       font=(Theme.FONT, 10)).pack(anchor="w", pady=(8, 0))

    def _toggle_password(self):
        shown = self.show_password.get()
        for field in self.secret_fields:
            field.entry.config(show="" if shown else "*")

    def on_show(self, **options):
        for field in self.fields:
            field.clear()
        self.show_password.set(False)      # always hidden again when the page opens
        self._toggle_password()
        self.fields[0].focus()

    def build_fields(self, parent):
        raise NotImplementedError

    def submit(self):
        raise NotImplementedError


class LoginPage(AuthPage):
    title = "Log in"
    button_text = "Login"
    switch_text = "No account? Sign up"
    switch_target = "signup"

    def build_fields(self, parent):
        self.username = self.add_field(parent, "Username")
        self.password = self.add_field(parent, "Password", show="*")
        forgot = tk.Label(parent, text="Forgot password?", bg=Theme.PANEL, fg=Theme.GOLD,
                          font=(Theme.FONT, 10), cursor="hand2")
        forgot.pack(anchor="e", pady=(8, 0))
        forgot.bind("<Button-1>", lambda e: self.app.show("recovery"))
        self.countdown = tk.Label(parent, text="", bg=Theme.PANEL, fg=Theme.WARN,
                                  font=(Theme.FONT, 10, "bold"))
        self.countdown.pack()
        self._timer = None

    def on_show(self, **options):
        super().on_show(**options)
        self._stop_countdown()
        self.countdown.config(text="")

    def _stop_countdown(self):
        if self._timer:
            self.after_cancel(self._timer)
            self._timer = None

    def _count_down(self, username):
        """Updates the "try again in" clock every second."""
        seconds = self.app.accounts.lock_seconds(username)
        if not seconds:
            self._timer = None
            self.countdown.config(text="You can try again now.")
            return
        self.countdown.config(text=f"Locked. Try again in {seconds // 60}:{seconds % 60:02d}")
        self._timer = self.after(1000, lambda: self._count_down(username))

    def submit(self):
        try:
            # ---- Read (login) -> AccountRepository.login()
            user = self.app.accounts.login(self.username.get(), self.password.get())
        except AccountError as error:
            self._stop_countdown()
            self.countdown.config(text="")
            name = self.username.get()
            if self.app.accounts.lock_seconds(name):
                self._count_down(name)
            messagebox.showerror("Please check", str(error))
            return
        if not self.app.accounts.has_recovery_code(user.id):   # accounts made before
            show_recovery_code(self.app.accounts.new_recovery_code(user.username),
                               user.username)
        self.app.log_in(user)


class SignUpPage(AuthPage):
    title = "Sign up"
    button_text = "Create account"
    switch_text = "Back to login"
    switch_target = "login"

    def build_fields(self, parent):
        self.username = self.add_field(parent, "Username")
        self.email = self.add_field(parent, "Email")
        self.password = self.add_field(parent, "Password", show="*")
        self.confirm = self.add_field(parent, "Confirm password", show="*")

    def submit(self):
        try:
            # ---- Create (sign-up) -> AccountRepository.sign_up()
            code = self.app.accounts.sign_up(self.username.get(), self.password.get(),
                                             self.confirm.get(), self.email.get())
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            return
        messagebox.showinfo("Success", "Your account is ready.\nYou can log in now.")
        show_recovery_code(code, self.username.get().strip())
        self.app.show("login")


class RecoveryPage(AuthPage):
    title = "Recover password"
    button_text = "Reset password"
    switch_text = "Back to login"
    switch_target = "login"

    def build_fields(self, parent):
        self.username = self.add_field(parent, "Username")
        self.code = self.add_field(parent, "Recovery code")
        self.password = self.add_field(parent, "New password", show="*")
        self.confirm = self.add_field(parent, "Confirm new password", show="*")

    def submit(self):
        try:
            # ---- Update (password) -> AccountRepository.recover_password()
            code = self.app.accounts.recover_password(
                self.username.get(), self.code.get(),
                self.password.get(), self.confirm.get())
        except AccountError as error:
            messagebox.showerror("Please check", str(error))
            return
        messagebox.showinfo("Success", "Your password was changed.\nYou can log in now.")
        show_recovery_code(code, self.username.get().strip())
        self.app.show("login")
