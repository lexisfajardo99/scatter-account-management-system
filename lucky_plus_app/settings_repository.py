"""
SettingsRepository - the user's saved settings.

Settings are stored as key/value rows, so adding a NEW setting never needs a database change:
  1. add the key and its default value to DEFAULTS below
  2. read it with get() / get_bool() / get_int()
  3. save it with set()
"""
from config import Config


class SettingsRepository:
    DEFAULTS = {
        "hide_balance": "0",                     # 1 = hide balance in the top bar
        "default_bet": str(Config.DEFAULT_BET),  # bet used when you log in
        "max_bet": "0",                          # highest bet allowed (0 = no limit)
    }

    def __init__(self, database):
        self._conn = database.connection

    # ---- Read ------------------------------------------------------------
    def get(self, user_id, key):
        row = self._conn.execute(
            "SELECT value FROM settings WHERE user_id = ? AND key = ?", (user_id, key)
        ).fetchone()
        return row["value"] if row else self.DEFAULTS[key]

    def get_bool(self, user_id, key):
        return self.get(user_id, key) == "1"

    def get_int(self, user_id, key):
        try:
            return int(self.get(user_id, key))
        except ValueError:
            return int(self.DEFAULTS[key])

    # ---- Update (save a setting) -------------------------------------------
    def set(self, user_id, key, value):
        if key not in self.DEFAULTS:
            raise KeyError(f"Unknown setting: {key}")
        with self._conn:
            self._conn.execute(
                "INSERT INTO settings (user_id, key, value) VALUES (?,?,?) "
                "ON CONFLICT(user_id, key) DO UPDATE SET value = excluded.value",
                (user_id, key, str(value)))

    # ---- Delete (back to the normal settings) -------------------------------
    def reset(self, user_id):
        with self._conn:
            self._conn.execute("DELETE FROM settings WHERE user_id = ?", (user_id,))
