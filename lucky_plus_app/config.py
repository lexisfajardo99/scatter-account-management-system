"""
Shared settings and the shared design (theme) for every screen.
Change a color or the database name here and the whole app follows.
"""
import os


class Config:
    APP_TITLE = "Lucky Plus"
    WINDOW_SIZE = "420x780"
    MIN_WINDOW = (400, 700)      # smallest size the window can be dragged to

    # ONE SQLite database file for the whole project
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_FILE = os.path.join(BASE_DIR, "Scatter Account.db")

    CURRENCY = "₱"
    MIN_WALLET_AMOUNT = 100      # smallest top up / withdraw
    REWARD_AMOUNT = 50           # free daily reward (once per day)
    DEFAULT_BET = 10
    # Money columns are decimal(12,2): up to 10 digits before the point + 2 after.
    MAX_AMOUNT = 9_999_999_999.99
    # Payment methods for Top up and Withdraw (cash out), in two groups
    MOBILE_METHODS = ("GCash", "PayMaya")    # E-wallet tab: mobile number
    BANKS = ("BDO", "BPI", "Metrobank", "UnionBank", "Landbank", "GoTyme Bank")  # Bank tab
    PAYMENT_METHODS = MOBILE_METHODS + BANKS
    PASSWORD_ITERATIONS = 200_000

    # ---- login lockout ----
    MAX_LOGIN_ATTEMPTS = 5       # wrong passwords before the account is locked
    LOCKOUT_MINUTES = 5          # how long the lock lasts

    # ---- sign-up rules ----
    USERNAME_MIN = 4
    USERNAME_MAX = 20
    PASSWORD_MIN = 8
    PASSWORD_MAX = 64
    EMAIL_MAX = 100
    RESERVED_USERNAMES = ("admin", "administrator", "root", "system", "support",
                          "staff", "moderator", "luckyplus", "lucky_plus", "null")
    COMMON_PASSWORDS = ("password", "password1", "password123", "12345678",
                        "123456789", "qwerty123", "iloveyou", "admin123",
                        "letmein1", "welcome1", "abc12345", "11111111")


class Theme:
    # backgrounds
    BG = "#0b2b36"
    HEADER = "#08202a"
    PANEL = "#12404f"
    NAV = "#16505f"
    HERO = "#1a6b84"
    LINE = "#1f6178"
    PURPLE = "#7b1fa2"
    # text
    WHITE = "#ffffff"
    GOLD = "#ffd54a"
    MUTED = "#9fc3cf"
    DARK_TEXT = "#222222"
    # actions
    RED = "#e74c3c"
    GREEN = "#27ae60"
    TEAL = "#1f9ab5"
    WARN = "#ff8a80"
    INPUT = "#ffffff"

    LOGO_COLORS = ["#e74c3c", "#f39c12", "#2ecc71", "#3498db", "#9b59b6"]

    # fonts
    FONT = "Segoe UI"
    EMOJI = "Segoe UI Emoji"
    BOLD = "Arial Black"
    ARIAL = "Arial"