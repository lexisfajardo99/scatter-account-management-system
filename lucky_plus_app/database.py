"""The one SQLite database for the whole project: file "Scatter Account.db"."""
import sqlite3

from config import Config


class Database:
    def __init__(self, path=Config.DB_FILE):
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._create_tables()

    @property
    def connection(self):
        return self._conn

    def _create_tables(self):
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                username      TEXT NOT NULL UNIQUE COLLATE NOCASE
                              CHECK (length(username) BETWEEN 4 AND 20),
                email         TEXT NOT NULL UNIQUE COLLATE NOCASE
                              CHECK (length(email) <= 100),
                password_hash TEXT NOT NULL,
                salt          TEXT NOT NULL,
                balance       DECIMAL(12,2) NOT NULL DEFAULT 0
                              CHECK (balance >= 0 AND balance <= 9999999999.99),
                created_at    TEXT NOT NULL,
                recovery_hash TEXT           -- "salt$hash" of the recovery code
            );
            -- wrong password tries, kept for ANY typed name so nothing is revealed
            CREATE TABLE IF NOT EXISTS login_attempts (
                username     TEXT PRIMARY KEY COLLATE NOCASE,
                failed       INTEGER NOT NULL,
                locked_until REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS bets (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                game       TEXT NOT NULL,
                pick       TEXT NOT NULL,
                result     TEXT NOT NULL,
                bet        DECIMAL(12,2) NOT NULL,
                payout     DECIMAL(12,2) NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS transactions (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id       INTEGER NOT NULL
                              REFERENCES users(id) ON DELETE CASCADE,
                type          TEXT NOT NULL,
                amount        DECIMAL(12,2) NOT NULL,
                balance_after DECIMAL(12,2) NOT NULL,
                created_at    TEXT NOT NULL,
                reference     VARCHAR(20),   -- receipt number
                method        VARCHAR(15),   -- GCash / PayMaya / GoTyme Bank
                account_ref   VARCHAR(20)    -- hidden account used, example 0917***4567
            );
            CREATE TABLE IF NOT EXISTS settings (
                user_id INTEGER NOT NULL
                        REFERENCES users(id) ON DELETE CASCADE,
                key     TEXT NOT NULL,
                value   TEXT NOT NULL,
                PRIMARY KEY (user_id, key)
            );
            """
        )
        self._upgrade_old_database()
        self._conn.commit()

    def _upgrade_old_database(self):
        """A database made by an older version gets the new columns.
        Nothing is deleted or changed. (Old transactions have no saved receipt number;
        the program works one out for them when a receipt is opened.)"""
        user_columns = {row["name"] for row in
                        self._conn.execute("PRAGMA table_info(users)")}
        if "recovery_hash" not in user_columns:
            self._conn.execute("ALTER TABLE users ADD COLUMN recovery_hash TEXT")
        columns = {row["name"] for row in
                   self._conn.execute("PRAGMA table_info(transactions)")}
        for name, kind in (("reference", "VARCHAR(20)"), ("method", "VARCHAR(15)"),
                           ("account_ref", "VARCHAR(20)")):
            if name not in columns:
                self._conn.execute(f"ALTER TABLE transactions ADD COLUMN {name} {kind}")
        self._conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS ux_transactions_reference "
            "ON transactions(reference)")

    def close(self):
        self._conn.close()
