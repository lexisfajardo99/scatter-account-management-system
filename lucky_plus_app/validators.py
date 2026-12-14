"""
Checks everything the user types.
Every message is written in short, simple words: what is wrong + what to do.
"""
import math
import re

from config import Config
from exceptions import AccountError


class InputValidator:
    _EMAIL = re.compile(
        r"[A-Za-z0-9]+([._+-][A-Za-z0-9]+)*@[A-Za-z0-9]+(-[A-Za-z0-9]+)*(\.[A-Za-z0-9]+(-[A-Za-z0-9]+)*)*\.[A-Za-z]{2,}")

    # ---- account fields --------------------------------------------------
    @staticmethod
    def username(value):
        value = value.strip()
        if not value:
            raise AccountError("Please type your username.")
        if not re.fullmatch(r"[A-Za-z0-9_]+", value):
            raise AccountError(
                "Your username has a space or a symbol.\n"
                "Please use only English letters, numbers, and the underscore ( _ ).")
        if len(value) < Config.USERNAME_MIN:
            raise AccountError(
                f"Your username is too short.\n"
                f"Please use at least {Config.USERNAME_MIN} letters or numbers.")
        if len(value) > Config.USERNAME_MAX:
            raise AccountError(
                f"Your username is too long.\n"
                f"Please use {Config.USERNAME_MAX} letters or numbers at most.")
        if not value[0].isalpha():
            raise AccountError(
                "Your username must start with a letter.\nExample: juan_2026")
        if value.lower() in Config.RESERVED_USERNAMES:
            raise AccountError(
                "This username cannot be used.\nPlease choose a different username.")
        return value

    @classmethod
    def email(cls, value):
        value = value.strip().lower()
        if not value:
            raise AccountError("Please type your email.")
        if len(value) > Config.EMAIL_MAX:
            raise AccountError(
                f"Your email is too long.\nPlease use {Config.EMAIL_MAX} letters or less.")
        if not value.isascii() or ".." in value or not cls._EMAIL.fullmatch(value):
            raise AccountError(
                "That email is not correct.\nUse only letters, numbers, and . _ + - before the @.\nExample: name@gmail.com")
        return value

    @staticmethod
    def password(value, username=None):
        if not value:
            raise AccountError("Please type your password.")
        if len(value) < Config.PASSWORD_MIN:
            raise AccountError(
                f"Your password is too short.\n"
                f"Please use at least {Config.PASSWORD_MIN} letters or numbers.")
        if len(value) > Config.PASSWORD_MAX:
            raise AccountError(
                f"Your password is too long.\n"
                f"Please use {Config.PASSWORD_MAX} letters or numbers at most.")
        if re.search(r"\s", value):
            raise AccountError("Your password has a space.\nPlease remove the space.")
        if not (re.search(r"[a-z]", value) and re.search(r"[A-Z]", value)
                and re.search(r"\d", value)):
            raise AccountError(
                "Your password is too weak.\n"
                "Please use a small letter, a BIG letter, and a number. Example: Lucky2026")
        if username and username.strip().lower() in value.lower():
            raise AccountError(
                "Your password has your username in it.\nPlease choose a different password.")
        if value.lower() in Config.COMMON_PASSWORDS:
            raise AccountError(
                "This password is too easy to guess.\nPlease choose a different password.")

    @staticmethod
    def passwords_match(password, confirm):
        if password != confirm:
            raise AccountError(
                "The two passwords are not the same.\n"
                "Please type the same password in both boxes.")

    # ---- money -----------------------------------------------------------
    @staticmethod
    def amount(value, minimum=0.01):
        text = str(value).replace(",", "").strip()
        if not text:
            raise AccountError("Please type an amount first.")
        try:
            if not re.fullmatch(r"\d*\.?\d*", text, re.ASCII):   # no letters like 1e5
                raise ValueError
            number = round(float(text), 2)
        except ValueError:
            number = float("nan")
        if not math.isfinite(number):
            raise AccountError(
                "The amount is not correct.\nPlease use numbers only. Example: 100")
        if number <= 0:
            raise AccountError("The amount must be more than 0.")
        if number > Config.MAX_AMOUNT:
            raise AccountError(
                "The amount is too big.\n"
                f"The most you can type is {Config.CURRENCY}{Config.MAX_AMOUNT:,.2f}.")
        if number < minimum:
            raise AccountError(
                f"The smallest amount is {Config.CURRENCY}{minimum:,.0f}.\n"
                "Please type a bigger amount.")
        return number

    @staticmethod
    def whole_number(value, minimum=0):
        text = str(value).replace(",", "").strip()
        if not text:
            raise AccountError("Please type a number first.")
        if not re.fullmatch(r"\d+", text, re.ASCII):
            raise AccountError("Please type a whole number.\nNumbers only. Example: 10")
        number = int(text)
        if number < minimum:
            raise AccountError(f"The smallest number allowed is {minimum}.")
        return number

    # ---- wallet payout details (checked, never saved) ----------------------
    @staticmethod
    def mobile_number(value):
        if not re.fullmatch(r"09\d{9}", value.replace(" ", ""), re.ASCII):
            raise AccountError(
                "Please type an 11-digit mobile number that starts with 09.\n"
                "Example: 09171234567")

    @staticmethod
    def account_number(value):
        if not re.fullmatch(r"\d{8,16}", value.strip(), re.ASCII):
            raise AccountError(
                "The account number must have 8 to 16 digits.\nNumbers only, no spaces.")

    @staticmethod
    def account_name(value):
        if not value.strip():
            raise AccountError("Please type the account name.")

    @staticmethod
    def payment_method(value):
        if value not in Config.PAYMENT_METHODS:
            raise AccountError("Please choose GCash, PayMaya, or a bank.")
        return value

    @classmethod
    def payment_account(cls, method, value):
        """Checks the account used for the payment. Returns a HIDDEN copy for the receipt.
        Example: 09171234567 -> 0917***4567   |   1234567890 -> ******7890"""
        cls.payment_method(method)
        value = value.replace(" ", "").strip()
        if method in Config.MOBILE_METHODS:
            cls.mobile_number(value)
            return value[:4] + "***" + value[-4:]
        cls.account_number(value)
        return "*" * (len(value) - 4) + value[-4:]
