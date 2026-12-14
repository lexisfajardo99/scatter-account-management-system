"""Builds the words of a receipt (used by the Receipt screen and by "Save receipt")."""
from config import Config
from models import TransactionType


class ReceiptFormatter:
    @staticmethod
    def kind_name(transaction):
        if transaction.type == TransactionType.TOP_UP:
            return "Top up"
        return "Withdraw (cash out)"

    @staticmethod
    def rows(username, t):
        """List of (caption, text) lines, in the order they are shown."""
        sign = "" if t.type == TransactionType.TOP_UP else "-"
        return [
            ("Receipt no.", t.reference or "-"),
            ("Date and time", t.created_at),
            ("Account", username),
            ("Transaction", ReceiptFormatter.kind_name(t)),
            ("Payment method", t.method or "Not recorded"),
            ("Account used", t.account_ref or "Not recorded"),
            ("Amount", f"{sign}{Config.CURRENCY}{abs(t.amount):,.2f}"),
            ("Balance after", f"{Config.CURRENCY}{t.balance_after:,.2f}"),
            ("Status", "COMPLETED"),
        ]

    @classmethod
    def as_text(cls, username, t):
        width = 44
        lines = ["=" * width, "LUCKY PLUS".center(width), "OFFICIAL RECEIPT".center(width),
                 "=" * width]
        for caption, text in cls.rows(username, t):
            lines.append(f"{caption:<16}{text}")
        lines += ["-" * width, "Thank you!".center(width), "=" * width]
        return "\n".join(lines) + "\n"
