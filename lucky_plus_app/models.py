"""Plain data objects that travel between the database and the screens."""
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: int
    username: str
    email: str
    balance: float
    created_at: str


@dataclass(frozen=True)
class Transaction:
    created_at: str
    type: str
    amount: float
    balance_after: float
    id: int = 0
    reference: str = ""      # receipt number, example: LP-20261214-000007
    method: str = ""         # GCash / PayMaya / GoTyme Bank (top up and withdraw only)
    account_ref: str = ""    # hidden account used, example: 0917***4567


class TransactionType:
    TOP_UP = "TOP-UP"
    WITHDRAW = "WITHDRAW"
    BET = "BET"
    WIN = "WIN"
    REWARD = "REWARD"
