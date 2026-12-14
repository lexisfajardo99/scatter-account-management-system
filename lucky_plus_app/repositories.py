"""
AccountRepository - ALL database work (CRUD) lives in this one class.

    C  Create  -> sign_up
    R  Read    -> login, get_user, get_balance, get_transactions, get_receipt,
                  reward_available
    U  Update  -> top_up, withdraw, place_bet, pay_winnings, claim_reward,
                  change_password, change_email
    D  Delete  -> delete_account
"""
import hashlib
import hmac
import os
import sqlite3
import time
from datetime import datetime

from config import Config
from exceptions import AccountError
from models import Transaction, TransactionType, User
from validators import InputValidator


class AccountRepository:
    def __init__(self, database):
        self._conn = database.connection

    # ---- helpers ---------------------------------------------------------
    @staticmethod
    def _hash(password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt), Config.PASSWORD_ITERATIONS
        ).hex()

    @staticmethod
    def _now():
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def _to_user(row):
        return User(row["id"], row["username"], row["email"],
                    row["balance"], row["created_at"])

    def _check_password(self, row, password):
        return hmac.compare_digest(self._hash(password, row["salt"]), row["password_hash"])

    # ---- lockout ---------------------------------------------------------
    def _clear_attempts(self, username):
        with self._conn:
            self._conn.execute("DELETE FROM login_attempts WHERE username = ?", (username,))

    def lock_seconds(self, username):
        """Seconds left before this name can try again (0 = not locked)."""
        row = self._conn.execute(
            "SELECT locked_until FROM login_attempts WHERE username = ?",
            (username.strip(),)).fetchone()
        return max(0, int(row["locked_until"] - time.time() + 0.999)) if row else 0

    def _verify_password(self, username, row, password, wrong):
        """EVERY password check goes through here, so they all share the 5-try limit.
        row = None means the username does not exist (it is counted the same way)."""
        attempt = self._conn.execute(
            "SELECT * FROM login_attempts WHERE username = ?", (username,)).fetchone()
        seconds = attempt["locked_until"] - time.time() if attempt else 0
        if seconds > 0:
            raise AccountError(
                f"This account is locked.\nTry again in {int(seconds // 60) + 1} minute(s), "
                "or use \"Forgot password?\" on the login page.")
        if row is None:
            self._hash(password, "00" * 16)  # same wait time
        elif self._check_password(row, password):
            self._clear_attempts(username)
            return
        failed = (attempt["failed"] if attempt else 0) + 1
        locked_until = 0
        if failed >= Config.MAX_LOGIN_ATTEMPTS:
            failed, locked_until = 0, time.time() + Config.LOCKOUT_MINUTES * 60
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO login_attempts VALUES (?,?,?)",
                (username, failed, locked_until))
        if locked_until:
            raise AccountError(
                "Too many wrong tries.\n"
                f"The account is locked for {Config.LOCKOUT_MINUTES} minutes.")
        raise AccountError(f"{wrong}\nTries left: {Config.MAX_LOGIN_ATTEMPTS - failed}")

    # ---- recovery code ---------------------------------------------------
    def new_recovery_code(self, username):
        """Makes a new recovery code (the old one stops working). Only its hash is saved."""
        code = os.urandom(6).hex().upper()
        salt = os.urandom(16).hex()
        with self._conn:
            self._conn.execute(
                "UPDATE users SET recovery_hash = ? WHERE username = ?",
                (f"{salt}${self._hash(code, salt)}", username.strip()))
        return "-".join(code[i:i + 4] for i in range(0, 12, 4))

    def has_recovery_code(self, user_id):
        row = self._conn.execute(
            "SELECT recovery_hash FROM users WHERE id = ?", (user_id,)).fetchone()
        return bool(row and row["recovery_hash"])

    def recover_password(self, username, code, new, confirm):
        """Sets a new password using the recovery code, and removes any lock.
        Returns a NEW recovery code."""
        row = self._conn.execute(
            "SELECT * FROM users WHERE username = ?", (username.strip(),)).fetchone()
        code = code.replace("-", "").replace(" ", "").upper()
        salt, saved = "00" * 16, ""
        if row is not None and row["recovery_hash"]:
            salt, saved = row["recovery_hash"].split("$")
        if not hmac.compare_digest(self._hash(code, salt), saved):
            raise AccountError("Wrong username or recovery code.\nPlease check and try again.")
        InputValidator.password(new, row["username"])
        InputValidator.passwords_match(new, confirm)
        password_salt = os.urandom(16).hex()
        with self._conn:
            self._conn.execute(
                "UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
                (self._hash(new, password_salt), password_salt, row["id"]))
        self._clear_attempts(row["username"])
        return self.new_recovery_code(row["username"])

    # ======================================================================
    # ---- Create (sign-up) ------------------------------------------------
    # ======================================================================
    def sign_up(self, username, password, confirm, email):
        username = InputValidator.username(username)
        email = InputValidator.email(email)
        InputValidator.password(password, username)
        InputValidator.passwords_match(password, confirm)
        if self._conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            raise AccountError(
                "This email is already used.\n"
                "Please use a different email, or go back and log in.")
        salt = os.urandom(16).hex()
        try:
            with self._conn:
                self._conn.execute(
                    "INSERT INTO users (username, email, password_hash, salt, created_at) "
                    "VALUES (?,?,?,?,?)",
                    (username, email, self._hash(password, salt), salt, self._now()),
                )
        except sqlite3.IntegrityError:
            raise AccountError(
                "This username is already taken.\nPlease choose a different username.")
        self._clear_attempts(username)
        return self.new_recovery_code(username)

    # ======================================================================
    # ---- Read (login / check balance / history) ---------------------------
    # ======================================================================
    def login(self, username, password):
        """Returns the User if the login is correct. Raises AccountError if not."""
        if not username.strip():
            raise AccountError("Please type your username.")
        if not password:
            raise AccountError("Please type your password.")
        username = username.strip()
        row = self._conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        self._verify_password(username, row, password, "Wrong username or password.")
        return self._to_user(row)

    def get_user(self, user_id):
        row = self._conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise AccountError("This account was not found.")
        return self._to_user(row)

    def get_balance(self, user_id):
        return self.get_user(user_id).balance

    @staticmethod
    def _make_reference(created_at, transaction_id):
        return f"LP-{created_at[:10].replace('-', '')}-{transaction_id:06d}"

    @classmethod
    def _to_transaction(cls, r):
        reference = r["reference"] or cls._make_reference(r["created_at"], r["id"])
        return Transaction(r["created_at"], r["type"], r["amount"], r["balance_after"],
                           r["id"], reference, r["method"] or "", r["account_ref"] or "")

    def get_receipt(self, user_id, transaction_id):
        """The receipt of one top up / withdraw. Only the owner of the account can read it."""
        row = self._conn.execute(
            "SELECT * FROM transactions WHERE id = ? AND user_id = ? AND type IN (?,?)",
            (transaction_id, user_id, TransactionType.TOP_UP, TransactionType.WITHDRAW),
        ).fetchone()
        if row is None:
            raise AccountError("This receipt was not found.")
        return self._to_transaction(row)

    def get_transactions(self, user_id, kinds=None, limit=50):
        """Newest first. kinds = tuple of TransactionType values, or None for all."""
        sql = ("SELECT * FROM transactions WHERE user_id = ?")
        params = [user_id]
        if kinds:
            sql += " AND type IN (%s)" % ",".join("?" * len(kinds))
            params += list(kinds)
        sql += " ORDER BY id DESC LIMIT ?"
        params.append(limit)
        return [self._to_transaction(r) for r in self._conn.execute(sql, params)]

    def reward_available(self, user_id):
        """True if the user has not claimed the free daily credits today."""
        today = datetime.now().strftime("%Y-%m-%d")
        row = self._conn.execute(
            "SELECT 1 FROM transactions WHERE user_id = ? AND type = ? "
            "AND substr(created_at, 1, 10) >= ?",
            (user_id, TransactionType.REWARD, today)).fetchone()
        return row is None

    # ======================================================================
    # ---- Update (top up / withdraw / game / reward / password / email) ----
    # ======================================================================
    def _change_balance(self, user_id, delta, kind, method=None, account_ref=None,
                        clamp=False):
        """Changes the balance and saves one history row (with its receipt number).
        Returns the saved Transaction. clamp=True keeps the balance at the maximum
        instead of giving an error (used for game winnings)."""
        new_balance = round(self.get_balance(user_id) + delta, 2)
        if new_balance < 0:
            raise AccountError("You do not have enough money in your balance.")
        if new_balance > Config.MAX_AMOUNT:
            if not clamp:
                raise AccountError(
                    "Your balance cannot be more than "
                    f"{Config.CURRENCY}{Config.MAX_AMOUNT:,.2f}.\n"
                    "Please type a smaller amount.")
            new_balance = Config.MAX_AMOUNT
            delta = round(new_balance - self.get_balance(user_id), 2)
        now = self._now()
        with self._conn:  # balance and history are saved together
            self._conn.execute(
                "UPDATE users SET balance = ? WHERE id = ?", (new_balance, user_id))
            # the history row is only ever added, never edited, so its number is made first
            new_id = self._conn.execute(
                "SELECT MAX(COALESCE((SELECT MAX(id) FROM transactions), 0), "
                "COALESCE((SELECT seq FROM sqlite_sequence WHERE name = 'transactions'), 0)) + 1"
            ).fetchone()[0]
            reference = self._make_reference(now, new_id)
            self._conn.execute(
                "INSERT INTO transactions (id, user_id, type, amount, balance_after, "
                "created_at, reference, method, account_ref) VALUES (?,?,?,?,?,?,?,?,?)",
                (new_id, user_id, kind, delta, new_balance, now, reference, method,
                 account_ref),
            )
        return Transaction(now, kind, delta, new_balance, new_id,
                           reference, method or "", account_ref or "")

    def _confirm_payment(self, user_id, password):
        """Confirmation of payment: the account owner must type the password again."""
        row = self._conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None or not password:
            raise AccountError("Wrong password.\nThe payment was NOT made.")
        self._verify_password(row["username"], row, password,
                              "Wrong password.\nThe payment was NOT made.")

    def top_up(self, user_id, amount, method, account, password):
        """Add money. Needs the payment method, the account used, and the password
        (confirmation). Returns the Transaction, which is the receipt."""
        InputValidator.payment_method(method)
        amount = InputValidator.amount(amount, Config.MIN_WALLET_AMOUNT)
        account_ref = InputValidator.payment_account(method, account)
        self._confirm_payment(user_id, password)
        return self._change_balance(user_id, amount, TransactionType.TOP_UP,
                                    method, account_ref)

    def withdraw(self, user_id, amount, method, account, password):
        """Cash out. Same checks as top_up, and the amount cannot be more than the balance."""
        InputValidator.payment_method(method)
        amount = InputValidator.amount(amount, Config.MIN_WALLET_AMOUNT)
        account_ref = InputValidator.payment_account(method, account)
        if amount > self.get_balance(user_id):
            raise AccountError(
                "The amount is higher than your balance.\nPlease type a smaller amount.")
        self._confirm_payment(user_id, password)
        return self._change_balance(user_id, -amount, TransactionType.WITHDRAW,
                                    method, account_ref)

    def place_bet(self, user_id, bet):
        """Game: take the bet from the balance (-money)."""
        bet = InputValidator.amount(bet, 1)
        if bet > self.get_balance(user_id):
            raise AccountError(
                "You do not have enough money in your balance.\n"
                "Please top up in the Wallet.")
        return self._change_balance(user_id, -bet, TransactionType.BET)

    def pay_winnings(self, user_id, amount):
        """Game: add the winnings to the balance (+money)."""
        return self._change_balance(user_id, round(amount, 2), TransactionType.WIN,
                                    clamp=True)

    def save_bet(self, user_id, game, pick, result, bet, payout):
        """One row of the bet history."""
        with self._conn:
            self._conn.execute(
                "INSERT INTO bets (user_id, game, pick, result, bet, payout, created_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (user_id, game, pick, result, bet, round(payout, 2), self._now()))

    def get_bets(self, user_id, limit=50):
        """Newest first."""
        return self._conn.execute(
            "SELECT * FROM bets WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit)).fetchall()

    def claim_reward(self, user_id):
        """Free daily credits. Only one claim per day."""
        if not self.reward_available(user_id):
            raise AccountError(
                "You already claimed your free credits today.\nPlease come back tomorrow.")
        return self._change_balance(user_id, Config.REWARD_AMOUNT, TransactionType.REWARD)

    def change_password(self, user_id, current, new, confirm):
        row = self._conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise AccountError("This account was not found.")
        self._verify_password(row["username"], row, current,
                              "Your current password is not correct.")
        InputValidator.password(new, row["username"])
        InputValidator.passwords_match(new, confirm)
        if self._check_password(row, new):
            raise AccountError(
                "Your new password is the same as your old one.\nPlease choose a new one.")
        salt = os.urandom(16).hex()
        with self._conn:
            self._conn.execute(
                "UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
                (self._hash(new, salt), salt, user_id))
        return self.new_recovery_code(row["username"])   # the old code stops working

    def change_email(self, user_id, password, new_email):
        row = self._conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise AccountError("This account was not found.")
        self._verify_password(row["username"], row, password, "Wrong password.")
        new_email = InputValidator.email(new_email)
        try:
            with self._conn:
                self._conn.execute(
                    "UPDATE users SET email = ? WHERE id = ?", (new_email, user_id))
        except sqlite3.IntegrityError:
            raise AccountError(
                "This email is already used.\nPlease use a different email.")

    # ======================================================================
    # ---- Delete (account deletion) ---------------------------------------
    # ======================================================================
    def delete_account(self, user_id, password):
        row = self._conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise AccountError("This account was not found.")
        self._verify_password(row["username"], row, password,
                              "Wrong password.\nYour account was NOT deleted.")
        with self._conn:
            self._conn.execute("DELETE FROM users WHERE id = ?", (user_id,))  # history goes too