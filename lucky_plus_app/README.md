# Lucky Plus

Login, wallet, settings and games in one Tkinter app.

Run: `python main.py` (nothing to install). The database file `Scatter Account.db` is created in this folder on first run.

## Files

| File | Class | Job |
|---|---|---|
| `main.py` | - | Starts the app |
| `config.py` | `Config`, `Theme` | Settings, database name, colors and fonts for every screen |
| `exceptions.py` | `AccountError` | Errors that are safe to show the user |
| `models.py` | `User`, `Transaction`, `TransactionType` | Data objects |
| `receipts.py` | `ReceiptFormatter` | Words of a receipt (screen and saved .txt file) |
| `validators.py` | `InputValidator` | Checks what the user types, with simple messages |
| `database.py` | `Database` | Opens the one SQLite file and creates the tables |
| `repositories.py` | `AccountRepository` | **CRUD code for accounts and money** |
| `settings_repository.py` | `SettingsRepository` | **CRUD code for saved settings** |
| `ui/app.py` | `LuckyPlusApp` | Main window, top bar, bottom menu, page switching |
| `ui/page.py` | `Page` | Base class of every screen |
| `ui/widgets.py` | `LuckyLogo`, `FlatButton`, `LabeledEntry`, `TopBar` | Shared pieces |
| `ui/login_page.py` | `LoginPage`, `SignUpPage` | Login and sign-up |
| `ui/home_page.py` | `HomePage` | Jackpot and game cards |
| `ui/menu_page.py` | `MenuPage` | Account menu |
| `ui/wallet_page.py` | `WalletPage` | Top up and withdraw (GCash, PayMaya, GoTyme Bank) with password confirmation |
| `ui/receipt_page.py` | `ReceiptPage` | Receipt of a top up or withdraw, can be saved as .txt |
| `ui/history_page.py` | `HistoryPage` | Transaction list |
| `ui/profile_page.py` | `ProfilePage` | Profile, log out, delete account |
| `ui/rewards_page.py` | `RewardsPage` | Free daily credits |
| `ui/settings_page.py` | `SettingsPage` | Settings (scrollable) |
| `ui/info_page.py` | `InfoPage` | Responsible play and Help & FAQ text |
| `ui/games/` | `GamePage`, `ColorGame`, `SlotsGame`, `CoinFlip` | The games |

## Where the CRUD code is

Search for these comments:

- `Create (sign-up)` - `AccountRepository.sign_up`
- `Read (login)` - `login`, `get_user`, `get_balance`, `get_transactions`, `get_receipt`
- `Update (top up / withdraw / game / reward / password / email)` - `top_up`, `withdraw`, `place_bet`, `pay_winnings`, `claim_reward`, `change_password`, `change_email`
- `Delete (account deletion)` - `delete_account`
- In `settings_repository.py`: `Read`, `Update (save a setting)`, `Delete (back to the normal settings)`

The screens call these methods and have a matching comment at each call.

## Security notes

- 5 wrong passwords (login, payment, email or password change, delete account) lock the account for 5 minutes.
- A recovery code resets a forgotten password. It is replaced after each password change or recovery.
- Known limits of an offline demo: the database file is not encrypted, and the lockout and daily reward trust the computer's clock.

## Adding a new setting

1. Add the key and its default value to `SettingsRepository.DEFAULTS`.
2. Add a widget inside a card in `ui/settings_page.py` (or make a new card with `_section`).
3. Load it in `on_show()` and save it with `self.app.settings.set(...)`.

No database change is needed, because settings are stored as key/value rows.

## Making a page scrollable

Set `scrollable = True` on the page class and put the widgets inside `self.body` instead of `self`. The page then scrolls with the mouse wheel or touchpad.
To also show a scroll bar on that page, set `show_scrollbar = True` (the bar hides itself when it is not needed). Only the Settings page has one.

## Payments, receipts and limits

- Payment methods: the **E-wallet** tab has GCash and PayMaya (mobile number 09XXXXXXXXX). The **Bank account** tab has BDO, BPI, Metrobank, UnionBank, Landbank and GoTyme Bank (account number, 8 to 16 digits, and account name).
- Confirmation of payment: after the details are checked, a summary is shown and the user must type the account password again. A wrong password means no payment and no history row.
- Every top up and withdraw (cash out) gets a receipt number such as `LP-20261214-000007`, saved with the payment method and a hidden copy of the account used (example `0917***4567`). Open it from the History page (choose a row, then **View receipt**), or it opens right after the payment.
- The program only records the chosen method. It does not connect to GCash, PayMaya or GoTyme.
- `balance`, `amount` and `balance_after` are `decimal(12,2)`: the biggest value is 9,999,999,999.99 (`Config.MAX_AMOUNT`). A bigger amount, or a top up that would push the balance past it, shows an error.
- Login and sign-up have a **Show password** box.
- An older `Scatter Account.db` is upgraded automatically (three new columns on `transactions`); nothing is deleted.
