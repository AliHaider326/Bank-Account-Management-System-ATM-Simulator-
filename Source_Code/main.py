"""
=====================================================================
  BANK ACCOUNT MANAGEMENT SYSTEM (ATM SIMULATOR)
  Professional Practices In IT (PPIT) - Semester Project
=====================================================================

An EDUCATIONAL program that simulates basic ATM / banking operations.
It is NOT connected to any real bank and must never be used with real
customer information.

How to run (from inside the Source_Code folder):
    python main.py              -> opens the graphical (GUI) version
    python main.py --console    -> runs the original text (console) version

Both versions use the SAME bank rules (the "logic" functions in this
file) and the SAME data files, so they always behave the same way:
    accounts.json      -> all customer accounts (a dictionary)
    transactions.json  -> every transaction record (a list)

Only Python's built-in modules are used, so nothing needs installing
(the GUI uses tkinter, which comes with Python).

Professional-practice features (PPIT course topics):
    - PINs and the admin password are stored only as salted hashes
    - an audit log records administrator actions and security events
    - customers must accept the Terms & Privacy Notice to open an account
    - a suspicious-activity (fraud) report for the administrator
    - bank financial statements (balance sheet, income, cash flow)
    - customers can download all data held about them
    - an "About & Ethics" screen maps features to the ACM / IEEE / BCS codes
"""

import json        # reading and writing the JSON data files
import os          # building file paths and replacing files safely
import sys         # command-line options and checking for a real terminal
import math        # math.isfinite() rejects "nan" and "inf" as amounts
import getpass     # hides the PIN / password while it is typed
import hashlib     # salted hashing of PINs and the admin password
import hmac        # compare_digest(): compares hashes safely
import secrets     # random "salt" for each hash
import textwrap    # wraps long text on the console About screen
from datetime import datetime   # dates and times for transactions


# ---------------------------------------------------------------------
# CONSTANTS (important rules of the bank, kept in one place)
# Changing a value here changes the behaviour of the whole program,
# in both the console and the GUI version.
# ---------------------------------------------------------------------
BANK_NAME = "BANK ACCOUNT MANAGEMENT SYSTEM"
CURRENCY = "PKR"

MAX_PIN_ATTEMPTS = 3                 # wrong PINs allowed before locking
DAILY_WITHDRAWAL_LIMIT = 25000       # max PKR withdrawn per account per day
TRANSFER_FEE = 20                    # PKR charged for each successful transfer
MINIMUM_INITIAL_DEPOSIT = 500        # PKR needed to open an account
MAX_TRANSACTION_AMOUNT = 1000000     # sanity limit for one deposit/withdrawal/transfer
FIRST_ACCOUNT_NUMBER = 100001        # the very first account number given out
MINI_STATEMENT_SIZE = 5              # how many transactions the mini statement shows
PIN_LENGTH = 4
MAX_ADMIN_ATTEMPTS = 3

# First-run DEMO administrator. On the very first run these are saved into
# admin_config.json as a salted HASH (never as plain text) and from then on
# the program only uses that file. The password can be changed from the
# admin dashboard ("Change Admin Password").
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"
MIN_ADMIN_PASSWORD_LENGTH = 8

# Hashing settings (PBKDF2 with SHA-256, from Python's hashlib).
HASH_ALGORITHM = "pbkdf2_sha256"
HASH_ITERATIONS = 100000             # more rounds = slower to guess by brute force

# Suspicious-activity (fraud) report rules.
LARGE_TRANSACTION_ALERT = 50000      # a single transaction of this size or more
RAPID_TRANSFER_COUNT = 3             # this many transfers ...
RAPID_TRANSFER_MINUTES = 10          # ... within this many minutes
DRAIN_MINIMUM_AMOUNT = 10000         # a payment of at least this much that ...
DRAIN_PERCENT_LEFT = 10              # ... leaves less than 10% of the balance

TERMS_VERSION = "1.0"                # stored with each customer's consent

# The data files are stored in the same folder as main.py, so the
# program finds them no matter which folder it is started from.
PROGRAM_FOLDER = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(PROGRAM_FOLDER, "accounts.json")
TRANSACTIONS_FILE = os.path.join(PROGRAM_FOLDER, "transactions.json")
ADMIN_CONFIG_FILE = os.path.join(PROGRAM_FOLDER, "admin_config.json")
AUDIT_LOG_FILE = os.path.join(PROGRAM_FOLDER, "audit_log.json")
EXPORT_FOLDER = os.path.join(PROGRAM_FOLDER, "exports")

DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"
LINE = "=" * 50
THIN_LINE = "-" * 50

# Transaction types that bring money INTO an account ("+" on statements).
MONEY_IN_TYPES = ["ACCOUNT_CREATED", "DEPOSIT", "TRANSFER_RECEIVED"]

# Results of one PIN attempt (see try_customer_pin).
PIN_OK = "OK"
PIN_BAD_FORMAT = "BAD_FORMAT"
PIN_WRONG = "WRONG"
PIN_LOCKED = "LOCKED"

# The most recent file problem, so the GUI can show it in a message box.
last_file_error = ""


# =====================================================================
# SECTION 1: DISPLAY HELPERS (console)
# =====================================================================

def print_header(title):
    """Prints a title inside a border, e.g. for menus and receipts."""
    print()
    print(LINE)
    print(title.center(50))
    print(LINE)


def format_money(amount):
    """Turns 25500 into 'PKR 25,500.00' (comma separators, 2 decimals)."""
    return CURRENCY + " " + format(amount, ",.2f")


def print_error(message):
    print("  [ERROR] " + message)


def now_text():
    return datetime.now().strftime(DATE_FORMAT + " " + TIME_FORMAT)


# =====================================================================
# SECTION 1B: NOTICES SHOWN TO USERS (shared by the console and the GUI)
# =====================================================================

PRIVACY_NOTICE = [
    "What we collect: your full name, the PIN you choose, your balance and your "
    "transaction history. Nothing else.",
    "Why: only to run your account (log in, deposits, withdrawals, transfers and statements).",
    "Protection: your PIN is stored only as a salted hash, never as plain text, and is never "
    "shown to anyone - not even the administrator.",
    "Who can see your data: you, and the administrator for account support. Every time the "
    "administrator opens your account details, it is recorded in an audit log.",
    "No tracking: the program uses no cookies, no internet connection and no tracking of any kind.",
    "Your rights: you can download a copy of all data held about you at any time "
    "(Download My Data).",
    "Storage: data is kept only in the local files accounts.json and transactions.json.",
]

TERMS_OF_USE = [
    "This is an EDUCATIONAL simulation. No real money is involved and it is not connected "
    "to any bank.",
    "Minimum opening deposit " + format_money(MINIMUM_INITIAL_DEPOSIT) + ". Daily withdrawal "
    "limit " + format_money(DAILY_WITHDRAWAL_LIMIT) + ". Transfer fee " + format_money(TRANSFER_FEE)
    + " per transfer.",
    "Three wrong PINs lock your account; only the administrator can unlock it.",
    "Keep your PIN secret. The bank will never ask you for it.",
    "Every transaction is recorded and a receipt is given. Transfers need your confirmation "
    "before any money moves.",
]

# (code of conduct clause, principle, how this project applies it)
ETHICS_MAPPING = [
    ("ACM 1.2", "Avoid harm",
     "Every check happens before money moves. If saving fails, the change is undone. A damaged "
     "data file is never overwritten."),
    ("ACM 1.3", "Be honest and trustworthy",
     "The program clearly says it is an educational simulation, and its known limitations "
     "are listed openly."),
    ("ACM 1.4", "Be fair and take action not to discriminate",
     "Accessibility options: larger text, high contrast, full keyboard use, and messages that "
     "use words and symbols, not colour alone."),
    ("ACM 1.5", "Respect the work required to produce new ideas",
     "Original code under a stated licence; only the Python Standard Library is used."),
    ("ACM 1.6", "Respect privacy",
     "PINs are stored only as salted hashes. Customers can download all data held about them. "
     "Only the data needed is collected."),
    ("ACM 1.7", "Honor confidentiality",
     "PINs never appear on any screen or report. Each administrator view of a customer record "
     "is logged."),
    ("ACM 2.5", "Evaluate systems and their risks",
     "The suspicious-activity report flags large, rapid and account-draining transactions "
     "and locked accounts."),
    ("ACM 2.9", "Design robust and secure systems",
     "Account lock after 3 wrong PINs, admin login limit, automatic logout, and a hashed "
     "admin password kept out of the source code."),
    ("IEEE", "Hold paramount the safety and welfare of the public",
     "Transfers need confirmation and every transaction produces a receipt."),
    ("IEEE", "Acknowledge and correct errors; accept honest criticism",
     "Automated tests check every feature, and the limitations of the system are disclosed."),
    ("BCS", "Public interest",
     "Privacy, security and accessibility are built in for every user."),
    ("BCS", "Professional competence and integrity",
     "Documented, tested code; an audit trail of administrator actions; honest disclaimers."),
    ("Law", "Computer misuse (e.g. Pakistan PECA 2016, UK Computer Misuse Act 1990)",
     "Unauthorised access is blocked by account locking and limited admin logins, and "
     "attempts are recorded in the audit log."),
]

KNOWN_LIMITATIONS = [
    "Only one person can use the program at a time (the data is in local JSON files).",
    "The data files themselves are not encrypted; only PINs and the admin password are hashed.",
    "Customer names and balances are visible to the administrator (needed for support).",
    "The first-run administrator password (admin123) is a public demo value until it is "
    "changed in Change Admin Password.",
    "It is a simulation: there is no real cash, card or bank network.",
]

DISCLAIMER = ("This software is provided \"as is\", without warranty of any kind, for "
              "educational use only. It must not be used with real customer data or real money.")

LICENCE_SUMMARY = ("Source code: MIT License (see the LICENSE file). It uses only the Python "
                   "Standard Library (Python Software Foundation License) - no third-party "
                   "code or packages.")


def print_success(message):
    print("  [SUCCESS] " + message)


def get_current_date():
    return datetime.now().strftime(DATE_FORMAT)


def get_current_time():
    return datetime.now().strftime(TIME_FORMAT)


def report_file_error(message):
    """Shows a file problem on the console and remembers it for the GUI."""
    global last_file_error
    last_file_error = message
    print_error(message)


# =====================================================================
# SECTION 2: FILE HANDLING (loading and saving JSON data)
# =====================================================================

def load_json_file(file_path, empty_value):
    """
    Reads one JSON file and returns its contents.

    - If the file does not exist, or is empty, we return empty_value
      ({} for accounts, [] for transactions) so the program can start.
    - If the file is damaged (malformed JSON) we return None. The caller
      then stops the program instead of overwriting the file with empty
      data, so that real data is never lost by accident.
    """
    if not os.path.exists(file_path):
        return empty_value

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            text = file.read()
    except OSError as error:
        report_file_error("Could not read " + os.path.basename(file_path) + ": " + str(error))
        return None

    if text.strip() == "":          # an empty file is treated as "no data yet"
        return empty_value

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        report_file_error(os.path.basename(file_path) + " is damaged (invalid JSON).")
        print("          Details: " + str(error))
        return None

    # The file must hold the right kind of data: a dictionary of accounts
    # or a list of transactions.
    if type(data) != type(empty_value):
        report_file_error(os.path.basename(file_path) + " does not contain the expected data.")
        return None

    return data


def save_json_file(file_path, data):
    """
    Writes data to a JSON file. Returns True if it worked, False if not.

    We first write to a temporary file and then replace the real file
    with it. If the computer crashes half-way through writing, the old
    file is still complete, so the data cannot be half-written.
    """
    temporary_path = file_path + ".tmp"
    try:
        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
        os.replace(temporary_path, file_path)
        return True
    except (OSError, TypeError) as error:
        report_file_error("Could not save " + os.path.basename(file_path) + ": " + str(error))
        if os.path.exists(temporary_path):      # tidy up the unfinished temp file
            os.remove(temporary_path)
        return False


def load_data():
    """Loads both files. Returns (accounts, transactions), or (None, None) on failure."""
    accounts = load_json_file(ACCOUNTS_FILE, {})
    transactions = load_json_file(TRANSACTIONS_FILE, [])
    if accounts is None or transactions is None:
        return None, None
    return accounts, transactions


def save_data(accounts, transactions):
    """
    Saves both files. Returns True only if BOTH were saved.
    If accounts.json cannot be saved we stop and do NOT write
    transactions.json, so the files never record a transaction
    that the caller is about to cancel.
    """
    if not save_json_file(ACCOUNTS_FILE, accounts):
        return False
    return save_json_file(TRANSACTIONS_FILE, transactions)


def ensure_data_files(accounts, transactions):
    """
    Runs once at start-up:
    - creates the data files on the very first run so they always exist,
    - converts any plain-text PINs from older versions into salted hashes,
    - creates admin_config.json (with a hashed password) if it is missing.
    """
    upgraded = upgrade_plain_pins(accounts)
    files_missing = not os.path.exists(ACCOUNTS_FILE) or not os.path.exists(TRANSACTIONS_FILE)
    if upgraded > 0 or files_missing:
        save_data(accounts, transactions)
    if upgraded > 0:
        write_audit("SYSTEM", "PINS_HASHED",
                    str(upgraded) + " plain-text PIN(s) converted to salted hashes")
    load_admin_config()


# =====================================================================
# SECTION 2B: SECURITY - SALTED HASHING, ADMIN CONFIG AND AUDIT LOG
# =====================================================================

def make_hash(secret, salt_hex, iterations):
    digest = hashlib.pbkdf2_hmac("sha256", secret.encode("utf-8"),
                                 bytes.fromhex(salt_hex), iterations)
    return HASH_ALGORITHM + "$" + str(iterations) + "$" + salt_hex + "$" + digest.hex()


def hash_secret(secret):
    """
    Turns a PIN or password into a salted hash such as
    'pbkdf2_sha256$100000$<salt>$<hash>'. The original cannot be worked out
    from it. The random salt means two people with the same PIN still get
    different hashes.
    """
    return make_hash(secret, secrets.token_hex(16), HASH_ITERATIONS)


def secret_matches(secret, stored_hash):
    """True if 'secret' is the PIN/password that produced stored_hash."""
    parts = str(stored_hash).split("$")
    if len(parts) != 4 or parts[0] != HASH_ALGORITHM:
        return False
    try:
        candidate = make_hash(secret, parts[2], int(parts[1]))
    except ValueError:
        return False
    return hmac.compare_digest(candidate, stored_hash)    # constant-time comparison


def pin_matches(account, pin):
    return secret_matches(pin, account.get("pin_hash", ""))


def upgrade_plain_pins(accounts):
    """
    Accounts saved by older versions stored the PIN as plain text ("pin").
    This replaces each one with "pin_hash". Returns how many were converted.
    """
    count = 0
    for account in accounts.values():
        if "pin" in account:
            upgraded = {}
            for key, value in account.items():      # keep the same field order
                if key == "pin":
                    upgraded["pin_hash"] = hash_secret(str(value))
                else:
                    upgraded[key] = value
            account.clear()
            account.update(upgraded)
            count = count + 1
    return count


def load_admin_config():
    """
    Returns {"username", "password_hash", "changed_at"} from admin_config.json.
    On the very first run the file is created with the demo credentials,
    hashed. Returns None if the file exists but is damaged.
    """
    config = load_json_file(ADMIN_CONFIG_FILE, {})
    if config is None:
        return None
    if "username" not in config or "password_hash" not in config:
        config = {"username": DEFAULT_ADMIN_USERNAME,
                  "password_hash": hash_secret(DEFAULT_ADMIN_PASSWORD),
                  "changed_at": None}
        save_json_file(ADMIN_CONFIG_FILE, config)
    return config


def get_admin_username():
    config = load_admin_config()
    if config is None:
        return DEFAULT_ADMIN_USERNAME
    return config["username"]


def check_admin_credentials(username, password):
    config = load_admin_config()
    if config is None:
        return False
    return username == config["username"] and secret_matches(password, config["password_hash"])


def write_audit(actor, action, details=""):
    """
    Adds one entry to audit_log.json: who did what, and when.
    The program only ever ADDS entries; it never edits or deletes them.
    If the log file is damaged it is left alone (evidence is never overwritten).
    """
    log = load_json_file(AUDIT_LOG_FILE, [])
    if log is None:
        return False
    log.append({"time": now_text(), "actor": actor, "action": action, "details": details})
    return save_json_file(AUDIT_LOG_FILE, log)


def read_audit_log():
    """All audit entries, newest first."""
    log = load_json_file(AUDIT_LOG_FILE, [])
    if log is None:
        return []
    return list(reversed(log))


# =====================================================================
# SECTION 3: VALIDATION RULES
# These functions only CHECK values and return an error message (or
# None). They never print or ask for input, so the console version and
# the GUI version can both use them and always agree.
# =====================================================================

def is_valid_pin_format(pin):
    """A PIN is valid only if it is exactly 4 characters and all are digits."""
    return len(pin) == PIN_LENGTH and pin.isdigit()


def is_valid_account_number_format(account_number):
    """Account numbers are 6 digits, e.g. 100001."""
    return len(account_number) == 6 and account_number.isdigit()


def check_amount_text(text):
    """
    Checks a money amount typed by the user.
    Returns (amount, None) if valid, or (None, error_message) if not.

    Rules: must be a number, greater than zero, at most 2 decimal places,
    and not larger than MAX_TRANSACTION_AMOUNT. Commas are allowed ("5,000").
    """
    text = text.strip().replace(",", "")
    if text == "":
        return None, "Amount cannot be empty."

    try:
        amount = float(text)
    except ValueError:
        return None, "'" + text + "' is not a number. Use digits only, e.g. 1500"

    if not math.isfinite(amount):        # blocks "nan" and "inf"
        return None, "Please enter a normal number, e.g. 1500"
    if amount < 0:
        return None, "Amount cannot be negative."
    if amount == 0:
        return None, "Amount must be greater than zero."
    if round(amount, 2) != amount:
        return None, "Amount can have at most 2 decimal places (paisa)."
    if amount > MAX_TRANSACTION_AMOUNT:
        return None, ("Amount cannot be more than " + format_money(MAX_TRANSACTION_AMOUNT)
                      + " in a single transaction.")
    return amount, None


def check_name_text(text):
    """
    Checks a customer's full name.
    Returns (clean_name, None) if valid, or (None, error_message) if not.
    The clean name has single spaces and capital letters: "ali  ahmed" -> "Ali Ahmed".
    """
    name = " ".join(text.split())    # remove extra spaces: "  ali   khan " -> "ali khan"

    if name == "":
        return None, "Name cannot be empty."
    if len(name) < 3 or len(name) > 50:
        return None, "Name must be between 3 and 50 characters long."

    # Every character must be a letter or a space.
    for character in name:
        if not (character.isalpha() or character == " "):
            return None, "Name may only contain letters and spaces (no digits or symbols)."

    return name.title(), None             # "ali ahmed" -> "Ali Ahmed"


def check_initial_deposit(amount):
    """Returns an error message if the opening deposit is too small, otherwise None."""
    if amount < MINIMUM_INITIAL_DEPOSIT:
        return "The minimum opening deposit is " + format_money(MINIMUM_INITIAL_DEPOSIT) + "."
    return None


# =====================================================================
# SECTION 4: TRANSACTION RECORDING
# =====================================================================

def generate_transaction_id(transactions):
    """
    Transaction IDs look like TXN-00001, TXN-00002, ...
    We take the number from the LAST saved transaction and add 1.
    Because transactions are saved to a file, numbering continues
    correctly after the program restarts.
    """
    if len(transactions) == 0:
        next_number = 1
    else:
        last_id = transactions[-1]["transaction_id"]    # e.g. "TXN-00041"
        next_number = int(last_id[4:]) + 1               # "00041" -> 41 -> 42
    return "TXN-" + str(next_number).zfill(5)            # 42 -> "TXN-00042"


def record_transaction(accounts, transactions, account_number, transaction_type,
                       amount, balance_before, balance_after, description):
    """
    Creates one transaction record (a dictionary), adds it to the master
    transaction list, and stores its ID in the account's own list.
    Returns the record so receipts can show its ID and time.
    """
    record = {
        "transaction_id": generate_transaction_id(transactions),
        "account_number": account_number,
        "type": transaction_type,
        "amount": amount,
        "date": get_current_date(),
        "time": get_current_time(),
        "status": "SUCCESS",
        "description": description,
        "balance_before": balance_before,
        "balance_after": balance_after,
    }
    transactions.append(record)
    accounts[account_number]["transactions"].append(record["transaction_id"])
    return record


def undo_new_records(accounts, transactions, count_before):
    """
    Used only if saving to the file FAILS. Removes the records that were
    just added, so memory goes back to matching what is on disk.
    """
    while len(transactions) > count_before:
        record = transactions.pop()
        accounts[record["account_number"]]["transactions"].remove(record["transaction_id"])


def get_account_transactions(accounts, transactions, account_number):
    """Returns a list of all transaction records belonging to one account."""
    id_list = accounts[account_number]["transactions"]
    result = []
    for record in transactions:
        if record["transaction_id"] in id_list:
            result.append(record)
    return result


def is_money_in(transaction_type):
    """True if this kind of transaction adds money to the account."""
    return transaction_type in MONEY_IN_TYPES


def get_mini_statement(accounts, transactions, account_number):
    """Returns the last MINI_STATEMENT_SIZE transactions of an account, newest first."""
    history = get_account_transactions(accounts, transactions, account_number)
    last_records = history[-MINI_STATEMENT_SIZE:]     # slicing: the last 5 items
    last_records.reverse()                             # newest first
    return last_records


# =====================================================================
# SECTION 5: BANK OPERATIONS (shared by the console and the GUI)
# Each operation first checks everything, then changes the data, then
# saves. If saving fails, the change is undone so memory matches the
# files. Each one returns an error message (or None) instead of printing.
# =====================================================================

def generate_account_number(accounts):
    """
    Account numbers start at FIRST_ACCOUNT_NUMBER (100001).
    For every new account we find the BIGGEST existing number and add 1.
    Since the new number is always bigger than every existing one, it
    can never be a duplicate, even after accounts are reloaded from file.
    """
    if len(accounts) == 0:
        return str(FIRST_ACCOUNT_NUMBER)

    highest = 0
    for existing_number in accounts:        # dictionary keys are account numbers
        if int(existing_number) > highest:
            highest = int(existing_number)
    return str(highest + 1)


def open_account(accounts, transactions, name, initial_deposit, pin, agreed_to_terms):
    """
    Creates and saves a new account (name, deposit and PIN must already
    be valid). The customer must have agreed to the Terms & Privacy Notice.
    Returns (account_number, None) or (None, error_message).
    """
    if not agreed_to_terms:
        return None, "You must agree to the Terms & Privacy Notice to open an account."
    account_number = generate_account_number(accounts)
    created_at = get_current_date() + " " + get_current_time()

    # Each account is a dictionary stored under its account number.
    accounts[account_number] = {
        "name": name,
        "pin_hash": hash_secret(pin),         # the PIN itself is never stored
        "balance": initial_deposit,
        "is_locked": False,
        "failed_attempts": 0,
        "transactions": [],
        "created_at": created_at,
        "consent": {"terms_version": TERMS_VERSION, "accepted_at": created_at},
    }
    record_transaction(accounts, transactions, account_number, "ACCOUNT_CREATED",
                       initial_deposit, 0.0, initial_deposit, "Opening deposit")

    if not save_data(accounts, transactions):
        # Undo: remove the account so memory matches the files.
        undo_new_records(accounts, transactions, len(transactions) - 1)
        del accounts[account_number]
        return None, "The account could not be saved. Please try again."
    return account_number, None


def check_login_account(accounts, account_number):
    """Returns an error message if this account cannot log in, otherwise None."""
    if not is_valid_account_number_format(account_number):
        return "Account numbers have 6 digits, e.g. 100001."
    if account_number not in accounts:
        return "No account found with number " + account_number + "."
    if accounts[account_number]["is_locked"]:
        return "This account is LOCKED after too many wrong PIN attempts."
    return None


def try_customer_pin(accounts, transactions, account_number, pin):
    """
    Checks one PIN attempt. Returns (result, attempts_remaining) where
    result is PIN_OK, PIN_BAD_FORMAT, PIN_WRONG or PIN_LOCKED.

    Every wrong PIN increases 'failed_attempts' (saved to file, so it
    counts even across separate login tries). When it reaches
    MAX_PIN_ATTEMPTS the account is locked; only the admin can unlock it.
    A badly typed PIN (e.g. letters) is not counted as an attempt.
    """
    account = accounts[account_number]

    if not is_valid_pin_format(pin):
        return PIN_BAD_FORMAT, MAX_PIN_ATTEMPTS - account["failed_attempts"]

    if pin_matches(account, pin):
        account["failed_attempts"] = 0          # reset the counter
        save_data(accounts, transactions)
        return PIN_OK, MAX_PIN_ATTEMPTS

    # Wrong PIN
    account["failed_attempts"] = account["failed_attempts"] + 1
    remaining = MAX_PIN_ATTEMPTS - account["failed_attempts"]
    if remaining > 0:
        save_data(accounts, transactions)
        return PIN_WRONG, remaining

    # All attempts used up -> lock the account.
    account["is_locked"] = True
    save_data(accounts, transactions)
    write_audit("SYSTEM", "ACCOUNT_LOCKED", "Account " + account_number + " locked after "
                + str(MAX_PIN_ATTEMPTS) + " wrong PINs")
    return PIN_LOCKED, 0


def apply_deposit(accounts, transactions, account_number, amount):
    """Adds money to an account. Returns (record, None) or (None, error_message)."""
    account = accounts[account_number]
    previous_balance = account["balance"]
    new_balance = round(previous_balance + amount, 2)
    count_before = len(transactions)

    account["balance"] = new_balance
    record = record_transaction(accounts, transactions, account_number, "DEPOSIT",
                                amount, previous_balance, new_balance, "Cash deposit")

    if not save_data(accounts, transactions):
        account["balance"] = previous_balance                 # undo
        undo_new_records(accounts, transactions, count_before)
        return None, "Deposit could not be saved, so it was cancelled. Balance unchanged."
    return record, None


def get_withdrawn_today(transactions, account_number):
    """
    Adds up today's successful withdrawals for one account.

    We compare each record's "date" text (e.g. "2026-11-30") with
    today's date in the same format. Matching text = same day.
    """
    today = get_current_date()
    total = 0.0
    for record in transactions:
        if (record["account_number"] == account_number
                and record["type"] == "WITHDRAWAL"
                and record["status"] == "SUCCESS"
                and record["date"] == today):
            total = total + record["amount"]
    return total


def get_remaining_withdrawal_limit(transactions, account_number):
    return DAILY_WITHDRAWAL_LIMIT - get_withdrawn_today(transactions, account_number)


def check_withdrawal(accounts, transactions, account_number, amount):
    """Returns an error message if this withdrawal is not allowed, otherwise None."""
    remaining_limit = get_remaining_withdrawal_limit(transactions, account_number)
    balance = accounts[account_number]["balance"]
    if amount > balance:
        return "Insufficient balance. You can withdraw at most " + format_money(balance) + "."
    if amount > remaining_limit:
        return ("This exceeds your daily limit. You can withdraw at most "
                + format_money(remaining_limit) + " more today.")
    return None


def apply_withdrawal(accounts, transactions, account_number, amount):
    """
    Withdraws money (all checks happen BEFORE the balance is touched).
    Returns (record, None) or (None, error_message).
    """
    problem = check_withdrawal(accounts, transactions, account_number, amount)
    if problem is not None:
        return None, problem

    account = accounts[account_number]
    previous_balance = account["balance"]
    new_balance = round(previous_balance - amount, 2)
    count_before = len(transactions)

    account["balance"] = new_balance
    record = record_transaction(accounts, transactions, account_number, "WITHDRAWAL",
                                amount, previous_balance, new_balance, "Cash withdrawal")

    if not save_data(accounts, transactions):
        account["balance"] = previous_balance                 # undo
        undo_new_records(accounts, transactions, count_before)
        return None, "Withdrawal could not be saved, so it was cancelled. Balance unchanged."
    return record, None


def check_transfer_recipient(accounts, sender_number, recipient_number):
    """Returns an error message if money cannot be sent to this account, otherwise None."""
    if not is_valid_account_number_format(recipient_number):
        return "Account numbers have 6 digits, e.g. 100002."
    if recipient_number == sender_number:
        return "You cannot transfer money to your own account."
    if recipient_number not in accounts:
        return "No account found with number " + recipient_number + "."
    return None


def check_transfer_amount(accounts, sender_number, amount):
    """Returns an error message if the sender cannot pay amount + fee, otherwise None."""
    total_deduction = amount + TRANSFER_FEE
    balance = accounts[sender_number]["balance"]
    if total_deduction > balance:
        return ("Insufficient balance. Amount + fee = " + format_money(total_deduction)
                + ", but your balance is " + format_money(balance) + ".")
    return None


def apply_transfer(accounts, transactions, sender_number, recipient_number, amount):
    """
    Moves money between two accounts and charges the transfer fee.
    Returns (sent_record, fee_record, None) or (None, None, error_message).

    Every check is done before any balance changes, so a failed transfer
    leaves both accounts exactly as they were.
    """
    problem = check_transfer_recipient(accounts, sender_number, recipient_number)
    if problem is None:
        problem = check_transfer_amount(accounts, sender_number, amount)
    if problem is not None:
        return None, None, problem

    sender = accounts[sender_number]
    recipient = accounts[recipient_number]
    sender_before = sender["balance"]
    recipient_before = recipient["balance"]
    sender_after_transfer = round(sender_before - amount, 2)
    sender_after_fee = round(sender_after_transfer - TRANSFER_FEE, 2)
    recipient_after = round(recipient_before + amount, 2)
    count_before = len(transactions)

    sender["balance"] = sender_after_fee
    recipient["balance"] = recipient_after

    sent = record_transaction(accounts, transactions, sender_number, "TRANSFER_SENT",
                              amount, sender_before, sender_after_transfer,
                              "Transfer to " + recipient_number)
    # The fee and received records mention the sent record's ID, which links them.
    fee = record_transaction(accounts, transactions, sender_number, "TRANSFER_FEE",
                             TRANSFER_FEE, sender_after_transfer, sender_after_fee,
                             "Fee for " + sent["transaction_id"])
    record_transaction(accounts, transactions, recipient_number, "TRANSFER_RECEIVED",
                       amount, recipient_before, recipient_after,
                       "Transfer from " + sender_number + " (ref " + sent["transaction_id"] + ")")

    if not save_data(accounts, transactions):
        sender["balance"] = sender_before                     # undo both sides
        recipient["balance"] = recipient_before
        undo_new_records(accounts, transactions, count_before)
        return None, None, "Transfer could not be saved, so it was cancelled. No money was moved."
    return sent, fee, None


def check_new_pin_choice(account, new_pin):
    """Returns an error message if new_pin cannot replace the current PIN, otherwise None."""
    if not is_valid_pin_format(new_pin):
        return "New PIN must be exactly 4 digits. PIN was not changed."
    if pin_matches(account, new_pin):
        return "New PIN must be different from the current PIN. PIN was not changed."
    return None


def apply_pin_change(accounts, transactions, account_number, new_pin):
    """Saves a new PIN. Returns None if it worked, otherwise an error message."""
    account = accounts[account_number]
    old_hash = account["pin_hash"]
    account["pin_hash"] = hash_secret(new_pin)
    if not save_data(accounts, transactions):
        account["pin_hash"] = old_hash                         # undo
        return "New PIN could not be saved. Your old PIN still works."
    return None


def admin_login_attempt(username, password):
    """Checks the admin login and records the attempt in the audit log."""
    if check_admin_credentials(username, password):
        write_audit(username, "ADMIN_LOGIN", "Administrator signed in")
        return True
    write_audit(username if username else "(blank)", "ADMIN_LOGIN_FAILED",
                "Wrong username or password")
    return False


def check_new_admin_password(new_password, confirm_password):
    """Password rules. Returns an error message, or None if the new password is acceptable."""
    if len(new_password) < MIN_ADMIN_PASSWORD_LENGTH:
        return ("New password must be at least " + str(MIN_ADMIN_PASSWORD_LENGTH)
                + " characters long.")
    has_letter = any(character.isalpha() for character in new_password)
    has_digit = any(character.isdigit() for character in new_password)
    if not (has_letter and has_digit):
        return "New password must contain at least one letter and one digit."
    if new_password.lower() == get_admin_username().lower():
        return "New password must not be the same as the username."
    if confirm_password != new_password:
        return "The new passwords do not match."
    return None


def change_admin_password(current_password, new_password, confirm_password):
    """Changes the admin password. Returns None if it worked, otherwise an error message."""
    config = load_admin_config()
    if config is None:
        return "admin_config.json could not be read, so the password was not changed."
    if not secret_matches(current_password, config["password_hash"]):
        write_audit(config["username"], "ADMIN_PASSWORD_CHANGE_FAILED", "Wrong current password")
        return "Current password is incorrect. Password was not changed."
    error = check_new_admin_password(new_password, confirm_password)
    if error is not None:
        return error
    if secret_matches(new_password, config["password_hash"]):
        return "New password must be different from the current password."

    config["password_hash"] = hash_secret(new_password)
    config["changed_at"] = now_text()
    if not save_json_file(ADMIN_CONFIG_FILE, config):
        return "New password could not be saved. The old password still works."
    write_audit(config["username"], "ADMIN_PASSWORD_CHANGED", "Administrator password changed")
    return None


def get_status_text(account):
    if account["is_locked"]:
        return "LOCKED"
    return "ACTIVE"


def count_accounts(accounts):
    """Returns (total, active, locked) account counts."""
    locked_count = 0
    for account_number in accounts:
        if accounts[account_number]["is_locked"]:
            locked_count = locked_count + 1
    return len(accounts), len(accounts) - locked_count, locked_count


def get_total_money(accounts):
    """
    Adds up every account's balance.
    NOTE: this is a simple educational report, not a real bank
    accounting system (real banks track much more than balances).
    """
    total = 0.0
    for account_number in accounts:
        total = total + accounts[account_number]["balance"]
    return round(total, 2)


# Rows of the transaction report: (label, transaction type).
# Each transfer has a SENT and a RECEIVED record; we count only SENT
# so one transfer is not counted twice.
REPORT_ROWS = [
    ("Opening Deposits", "ACCOUNT_CREATED"),
    ("Deposits", "DEPOSIT"),
    ("Withdrawals", "WITHDRAWAL"),
    ("Transfers", "TRANSFER_SENT"),
    ("Transfer Fees", "TRANSFER_FEE"),
]


def summarize_transactions(transactions):
    """
    Loops once through all transactions and returns a dictionary
    {transaction type: [count, total amount]} for successful records.
    """
    summary = {}
    for label, transaction_type in REPORT_ROWS:
        summary[transaction_type] = [0, 0.0]

    for record in transactions:
        if record["status"] != "SUCCESS":
            continue
        if record["type"] in summary:
            summary[record["type"]][0] = summary[record["type"]][0] + 1
            summary[record["type"]][1] = summary[record["type"]][1] + record["amount"]
    return summary


def apply_unlock(accounts, transactions, account_number):
    """
    Unlocks a locked account and resets its failed attempts.
    Returns (True, message) if it was unlocked, otherwise (False, message).
    """
    if account_number not in accounts:
        return False, "No account found with number '" + account_number + "'."
    account = accounts[account_number]
    if not account["is_locked"]:
        return False, "Account " + account_number + " is already ACTIVE. Nothing to unlock."

    account["is_locked"] = False
    account["failed_attempts"] = 0
    if not save_data(accounts, transactions):
        account["is_locked"] = True                            # undo
        account["failed_attempts"] = MAX_PIN_ATTEMPTS
        return False, "Change could not be saved. The account is still locked."
    write_audit(get_admin_username(), "UNLOCK_ACCOUNT", "Unlocked account " + account_number)
    return True, ("Account " + account_number + " (" + account["name"]
                  + ") has been unlocked. Failed attempts reset to 0.")


# =====================================================================
# SECTION 5B: REPORTS FOR PROFESSIONAL PRACTICE
# (fraud detection, financial statements, customer data export)
# =====================================================================

def record_datetime(record):
    return datetime.strptime(record["date"] + " " + record["time"],
                             DATE_FORMAT + " " + TIME_FORMAT)


SEVERITY_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def find_suspicious_activity(accounts, transactions):
    """
    Looks through all accounts and transactions for warning signs of fraud
    or misuse. Returns a list of alerts (dictionaries), most serious first.
    It only READS the data - nothing is changed.
    """
    alerts = []

    def add(severity, account_number, rule, details, when):
        alerts.append({"severity": severity, "account_number": account_number,
                       "rule": rule, "details": details, "when": when})

    transfer_times = {}       # account number -> list of transfer times
    for record in transactions:
        if record["status"] != "SUCCESS":
            continue
        when = record["date"] + " " + record["time"]
        kind = record["type"].replace("_", " ").title()

        # Rule 1: a single very large transaction
        if (record["type"] in ("ACCOUNT_CREATED", "DEPOSIT", "WITHDRAWAL", "TRANSFER_SENT")
                and record["amount"] >= LARGE_TRANSACTION_ALERT):
            add("HIGH", record["account_number"], "Large transaction",
                kind + " of " + format_money(record["amount"]) + " (" + record["transaction_id"]
                + "); alert level is " + format_money(LARGE_TRANSACTION_ALERT), when)

        # Rule 2: one payment that almost empties the account
        if (record["type"] in ("WITHDRAWAL", "TRANSFER_SENT")
                and record["amount"] >= DRAIN_MINIMUM_AMOUNT
                and record["balance_after"] < record["balance_before"] * DRAIN_PERCENT_LEFT / 100):
            add("MEDIUM", record["account_number"], "Account nearly emptied",
                kind + " of " + format_money(record["amount"]) + " left only "
                + format_money(record["balance_after"]) + " (" + record["transaction_id"] + ")",
                when)

        if record["type"] == "TRANSFER_SENT":
            transfer_times.setdefault(record["account_number"], []).append(record_datetime(record))

    # Rule 3: many transfers in a short time (each burst reported once)
    for account_number, times in transfer_times.items():
        times.sort()
        start = 0
        while start < len(times):
            end = start
            while (end + 1 < len(times) and (times[end + 1] - times[start]).total_seconds()
                   <= RAPID_TRANSFER_MINUTES * 60):
                end = end + 1
            count = end - start + 1
            if count >= RAPID_TRANSFER_COUNT:
                add("HIGH", account_number, "Rapid transfers",
                    str(count) + " transfers within " + str(RAPID_TRANSFER_MINUTES) + " minutes",
                    times[end].strftime(DATE_FORMAT + " " + TIME_FORMAT))
                start = end + 1
            else:
                start = start + 1

    # Rule 4 and 5: possible PIN guessing
    for account_number, account in accounts.items():
        if account["is_locked"]:
            add("HIGH", account_number, "Account locked",
                str(MAX_PIN_ATTEMPTS) + " wrong PINs - possible PIN guessing", "")
        elif account["failed_attempts"] > 0:
            add("LOW", account_number, "Recent failed PIN attempts",
                str(account["failed_attempts"]) + " wrong PIN(s) since the last successful login",
                "")

    # Most serious first; within the same level, newest first.
    alerts.sort(key=lambda alert: alert["when"], reverse=True)
    alerts.sort(key=lambda alert: SEVERITY_ORDER[alert["severity"]])
    return alerts


def build_financial_statements(accounts, transactions):
    """
    Simple financial statements for the bank, worked out from the records.

    - Cash held (ASSET)            = money customers paid in - money paid out
    - Customer deposits (LIABILITY) = the bank owes every balance back
    - Retained earnings (EQUITY)    = transfer fees the bank has earned
    The balance sheet balances when: assets = liabilities + equity.
    (Transfers only move money between customers, so they do not change cash.)
    """
    cash_in = cash_out = fee_income = 0.0
    monthly = {}
    for record in transactions:
        if record["status"] != "SUCCESS":
            continue
        month = record["date"][:7]                 # "2026-12"
        row = monthly.setdefault(month, {"cash_in": 0.0, "cash_out": 0.0, "fees": 0.0,
                                         "count": 0})
        row["count"] = row["count"] + 1
        if record["type"] in ("ACCOUNT_CREATED", "DEPOSIT"):
            cash_in = cash_in + record["amount"]
            row["cash_in"] = row["cash_in"] + record["amount"]
        elif record["type"] == "WITHDRAWAL":
            cash_out = cash_out + record["amount"]
            row["cash_out"] = row["cash_out"] + record["amount"]
        elif record["type"] == "TRANSFER_FEE":
            fee_income = fee_income + record["amount"]
            row["fees"] = row["fees"] + record["amount"]

    cash_held = round(cash_in - cash_out, 2)
    customer_deposits = get_total_money(accounts)
    retained = round(fee_income, 2)
    return {
        "as_at": now_text(),
        "cash_held": cash_held,
        "customer_deposits": customer_deposits,
        "retained_earnings": retained,
        "liabilities_and_equity": round(customer_deposits + retained, 2),
        "difference": round(cash_held - customer_deposits - retained, 2),
        "fee_income": retained,
        "expenses": 0.0,
        "net_profit": retained,
        "cash_in": round(cash_in, 2),
        "cash_out": round(cash_out, 2),
        "net_cash_flow": round(cash_in - cash_out, 2),
        "monthly": sorted(monthly.items()),
    }


def build_customer_data(accounts, transactions, account_number):
    """Everything the bank holds about one customer, EXCEPT the PIN hash."""
    account = accounts[account_number]
    return {
        "exported_at": now_text(),
        "notice": "This file contains all personal data the ATM Simulator holds about you. "
                  "Your PIN is not included: it is stored only as a secure salted hash.",
        "account_number": account_number,
        "name": account["name"],
        "balance": account["balance"],
        "account_status": get_status_text(account),
        "failed_pin_attempts": account["failed_attempts"],
        "created_at": account["created_at"],
        "consent": account.get("consent"),
        "transactions": get_account_transactions(accounts, transactions, account_number),
    }


def export_customer_data(accounts, transactions, account_number):
    """
    Saves the customer's data to exports/my_data_<account>_<time>.json.
    Returns (file_path, None) or (None, error_message).
    """
    try:
        os.makedirs(EXPORT_FOLDER, exist_ok=True)
    except OSError as error:
        return None, "The exports folder could not be created: " + str(error)
    file_name = ("my_data_" + account_number + "_"
                 + datetime.now().strftime("%Y%m%d_%H%M%S") + ".json")
    path = os.path.join(EXPORT_FOLDER, file_name)
    if not save_json_file(path, build_customer_data(accounts, transactions, account_number)):
        return None, "Your data could not be saved. Please try again."
    write_audit("customer " + account_number, "DATA_EXPORT", "Downloaded own data: " + file_name)
    return path, None


# =====================================================================
# SECTION 6: CONSOLE INPUT HELPERS
# =====================================================================

def read_secret(prompt):
    """
    Reads a PIN or password. In a real terminal the typed characters
    are hidden (getpass). When input comes from a file or a test
    script there is no terminal, so normal input() is used instead.
    """
    if sys.stdin.isatty():
        return getpass.getpass(prompt).strip()
    return input(prompt).strip()


def get_menu_choice(prompt, valid_choices):
    """Keeps asking until the user types one of the valid_choices."""
    while True:
        choice = input(prompt).strip()
        if choice in valid_choices:
            return choice
        if choice == "":
            print_error("You did not enter anything. Please type a menu number.")
        else:
            print_error("'" + choice + "' is not a valid option. Choose from: "
                        + ", ".join(valid_choices))


def get_amount(prompt):
    """
    Asks for a money amount until a valid one is entered.
    Returns the amount as a float, or None if the user types X to cancel.
    """
    while True:
        text = input(prompt).strip().replace(",", "")   # allow "5,000"

        if text.upper() == "X":
            print("  Operation cancelled.")
            return None
        if text == "":
            print_error("Amount cannot be empty. Enter a number, or X to cancel.")
            continue

        amount, error = check_amount_text(text)
        if error is not None:
            print_error(error)
            continue
        return amount


def get_yes_no(prompt):
    """Keeps asking until the user answers Y or N. Returns True for yes."""
    while True:
        answer = input(prompt).strip().upper()
        if answer in ("Y", "YES"):
            return True
        if answer in ("N", "NO"):
            return False
        print_error("Please type Y for yes or N for no.")


def print_receipt(title, lines):
    """Prints a receipt. 'lines' is a list of (label, value) pairs."""
    print_header(title)
    for label, value in lines:
        print("  " + label.ljust(20) + ": " + value)
    print(LINE)


# =====================================================================
# SECTION 7: CONSOLE SCREENS - ACCOUNT CREATION AND LOGIN
# =====================================================================

def get_valid_name():
    """Asks for the customer's full name until it is valid."""
    while True:
        name, error = check_name_text(input("  Enter full name: "))
        if error is not None:
            print_error(error)
            continue
        return name


def get_initial_deposit():
    """Asks for the opening deposit (minimum MINIMUM_INITIAL_DEPOSIT)."""
    print("  (Minimum opening deposit is " + format_money(MINIMUM_INITIAL_DEPOSIT) + ")")
    while True:
        amount = get_amount("  Enter initial deposit amount (or X to cancel): ")
        if amount is None:
            return None
        error = check_initial_deposit(amount)
        if error is not None:
            print_error(error)
            continue
        return amount


def get_new_pin():
    """Asks for a new 4-digit PIN twice and returns it once both match."""
    while True:
        pin = read_secret("  Choose a 4-digit PIN: ")
        if not is_valid_pin_format(pin):
            print_error("PIN must be exactly 4 digits (0-9) with no letters or spaces.")
            continue
        confirm_pin = read_secret("  Re-enter PIN to confirm: ")
        if pin != confirm_pin:
            print_error("The two PINs do not match. Please try again.")
            continue
        return pin


def create_account(accounts, transactions):
    """Feature 2: collects details, creates the account, and saves it."""
    print_header("CREATE NEW ACCOUNT")

    name = get_valid_name()
    initial_deposit = get_initial_deposit()
    if initial_deposit is None:
        print("  Account was not created.")
        return
    pin = get_new_pin()

    print_header("TERMS & PRIVACY NOTICE")
    for line in TERMS_OF_USE + PRIVACY_NOTICE:
        print(textwrap.fill(line, width=66, initial_indent="  - ", subsequent_indent="    "))
    print(LINE)
    if not get_yes_no("  Do you agree to the Terms & Privacy Notice? (Y/N): "):
        print("  Account was not created. You must agree to open an account.")
        return

    account_number, error = open_account(accounts, transactions, name, initial_deposit, pin,
                                         True)
    if error is not None:
        print_error(error)
        return

    print_header("ACCOUNT CREATED SUCCESSFULLY")
    print("  Account Holder : " + name)
    print("  Account Number : " + account_number)
    print("  Opening Balance: " + format_money(initial_deposit))
    print("  Created On     : " + accounts[account_number]["created_at"])
    print(THIN_LINE)
    print("  IMPORTANT: Please remember your account number")
    print("  and PIN. You need both to log in.")
    print(LINE)


def customer_login(accounts, transactions):
    """Feature 3. Returns the account number if login succeeds, otherwise None."""
    print_header("CUSTOMER LOGIN")
    account_number = input("  Enter account number: ").strip()

    error = check_login_account(accounts, account_number)
    if error is not None:
        print_error(error)
        if account_number in accounts and accounts[account_number]["is_locked"]:
            print("          Please contact the administrator to unlock it.")
        return None

    while True:
        pin = read_secret("  Enter 4-digit PIN: ")
        result, remaining = try_customer_pin(accounts, transactions, account_number, pin)

        if result == PIN_BAD_FORMAT:
            print_error("PIN must be exactly 4 digits. This try was not counted.")
        elif result == PIN_OK:
            print_success("Login successful. Welcome, " + accounts[account_number]["name"] + "!")
            return account_number
        elif result == PIN_WRONG:
            print_error("Incorrect PIN. Attempts remaining: " + str(remaining))
        else:   # PIN_LOCKED
            print_error("Incorrect PIN entered " + str(MAX_PIN_ATTEMPTS) + " times.")
            print("          Your account has been LOCKED for security.")
            print("          Please contact the administrator to unlock it.")
            return None


# =====================================================================
# SECTION 8: CONSOLE SCREENS - CUSTOMER FEATURES
# =====================================================================

def check_balance(accounts, account_number):
    """Feature 5: shows the balance (never the PIN)."""
    account = accounts[account_number]
    print_header("BALANCE ENQUIRY")
    print("  Account Holder   : " + account["name"])
    print("  Account Number   : " + account_number)
    print("  Available Balance: " + format_money(account["balance"]))
    print(LINE)


def deposit_receipt_lines(record):
    return [
        ("Transaction ID", record["transaction_id"]),
        ("Account Number", record["account_number"]),
        ("Amount Deposited", format_money(record["amount"])),
        ("Previous Balance", format_money(record["balance_before"])),
        ("New Balance", format_money(record["balance_after"])),
        ("Date & Time", record["date"] + " " + record["time"]),
        ("Status", record["status"]),
    ]


def withdrawal_receipt_lines(record, limit_left):
    return [
        ("Transaction ID", record["transaction_id"]),
        ("Account Number", record["account_number"]),
        ("Amount Withdrawn", format_money(record["amount"])),
        ("Previous Balance", format_money(record["balance_before"])),
        ("New Balance", format_money(record["balance_after"])),
        ("Limit Left Today", format_money(limit_left)),
        ("Date & Time", record["date"] + " " + record["time"]),
        ("Status", record["status"]),
    ]


def transfer_receipt_lines(accounts, sent, fee, recipient_number):
    return [
        ("Transaction ID", sent["transaction_id"]),
        ("Fee Transaction ID", fee["transaction_id"]),
        ("From Account", sent["account_number"]),
        ("To Account", recipient_number),
        ("Recipient Name", accounts[recipient_number]["name"]),
        ("Transfer Amount", format_money(sent["amount"])),
        ("Transfer Fee", format_money(fee["amount"])),
        ("Total Deducted", format_money(sent["amount"] + fee["amount"])),
        ("Previous Balance", format_money(sent["balance_before"])),
        ("New Balance", format_money(fee["balance_after"])),
        ("Date & Time", sent["date"] + " " + sent["time"]),
        ("Status", sent["status"]),
    ]


def deposit_money(accounts, transactions, account_number):
    """Feature 6: adds money to the account and prints a receipt."""
    print_header("DEPOSIT MONEY")
    amount = get_amount("  Enter amount to deposit (or X to cancel): ")
    if amount is None:
        return

    record, error = apply_deposit(accounts, transactions, account_number, amount)
    if error is not None:
        print_error(error)
        return
    print_receipt("DEPOSIT RECEIPT", deposit_receipt_lines(record))


def withdraw_money(accounts, transactions, account_number):
    """Feature 7: withdraws money, respecting balance and the daily limit."""
    account = accounts[account_number]
    withdrawn_today = get_withdrawn_today(transactions, account_number)
    remaining_limit = DAILY_WITHDRAWAL_LIMIT - withdrawn_today

    print_header("WITHDRAW MONEY")
    print("  Available Balance     : " + format_money(account["balance"]))
    print("  Daily Withdrawal Limit: " + format_money(DAILY_WITHDRAWAL_LIMIT))
    print("  Withdrawn Today       : " + format_money(withdrawn_today))
    print("  Remaining Limit Today : " + format_money(remaining_limit))
    print(THIN_LINE)

    if remaining_limit <= 0:
        print_error("You have reached today's withdrawal limit. Please try again tomorrow.")
        return

    amount = get_amount("  Enter amount to withdraw (or X to cancel): ")
    if amount is None:
        return

    record, error = apply_withdrawal(accounts, transactions, account_number, amount)
    if error is not None:
        print_error(error)
        return
    print_receipt("WITHDRAWAL RECEIPT", withdrawal_receipt_lines(record, remaining_limit - amount))
    print("  Please collect your cash.")


def transfer_money(accounts, transactions, account_number):
    """
    Feature 8: sends money to another account.

    Steps: (1) validate the recipient, (2) validate the amount,
    (3) check the sender can pay amount + fee, (4) ask for confirmation,
    (5) only then change BOTH balances and record the transactions.
    """
    sender = accounts[account_number]
    print_header("TRANSFER MONEY")
    print("  Available Balance: " + format_money(sender["balance"]))
    print("  Transfer Fee     : " + format_money(TRANSFER_FEE) + " per transfer")
    print(THIN_LINE)

    # Step 1: recipient
    recipient_number = input("  Enter recipient account number: ").strip()
    error = check_transfer_recipient(accounts, account_number, recipient_number)
    if error is not None:
        print_error(error)
        return
    recipient = accounts[recipient_number]

    # Step 2: amount
    amount = get_amount("  Enter amount to transfer (or X to cancel): ")
    if amount is None:
        return

    # Step 3: can the sender afford amount + fee?
    error = check_transfer_amount(accounts, account_number, amount)
    if error is not None:
        print_error(error)
        return

    # Step 4: confirmation
    print_header("CONFIRM TRANSFER")
    print("  Recipient Name   : " + recipient["name"])
    print("  Recipient Account: " + recipient_number)
    print("  Transfer Amount  : " + format_money(amount))
    print("  Transfer Fee     : " + format_money(TRANSFER_FEE))
    print("  Total Deduction  : " + format_money(amount + TRANSFER_FEE))
    print(LINE)
    if not get_yes_no("  Confirm this transfer? (Y/N): "):
        print("  Transfer cancelled. No money was moved.")
        return

    # Step 5: update balances and record linked transactions
    sent, fee, error = apply_transfer(accounts, transactions, account_number,
                                      recipient_number, amount)
    if error is not None:
        print_error(error)
        return
    print_receipt("TRANSFER RECEIPT", transfer_receipt_lines(accounts, sent, fee, recipient_number))


def show_mini_statement(accounts, transactions, account_number):
    """Feature 9: shows the last MINI_STATEMENT_SIZE transactions, newest first."""
    print_header("MINI STATEMENT")
    print("  Account Number: " + account_number)
    print("  Account Holder: " + accounts[account_number]["name"])
    print(THIN_LINE)

    last_records = get_mini_statement(accounts, transactions, account_number)
    if len(last_records) == 0:
        print("  No transactions found.")
        print(LINE)
        return

    number = 1
    for record in last_records:
        # Money coming IN gets a "+" sign; money going OUT gets a "-" sign.
        if is_money_in(record["type"]):
            sign = "+"
        else:
            sign = "-"
        amount_text = sign + format_money(record["amount"])
        print("  " + str(number) + ". " + record["type"].ljust(18) + amount_text.rjust(18))
        print("     ID: " + record["transaction_id"] + " | " + record["date"] + " "
              + record["time"] + " | " + record["status"])
        print("     " + record["description"] + " | Balance after: "
              + format_money(record["balance_after"]))
        number = number + 1

    print(THIN_LINE)
    print("  Current Balance: " + format_money(accounts[account_number]["balance"]))
    print(LINE)


def change_pin(accounts, transactions, account_number):
    """Feature 10: changes the PIN after verifying the current one."""
    account = accounts[account_number]
    print_header("CHANGE PIN")

    current_pin = read_secret("  Enter current PIN: ")
    if not pin_matches(account, current_pin):
        print_error("Current PIN is incorrect. PIN was not changed.")
        return

    new_pin = read_secret("  Enter new 4-digit PIN: ")
    error = check_new_pin_choice(account, new_pin)
    if error is not None:
        print_error(error)
        return

    confirm_pin = read_secret("  Confirm new PIN: ")
    if confirm_pin != new_pin:
        print_error("PINs do not match. PIN was not changed.")
        return

    error = apply_pin_change(accounts, transactions, account_number, new_pin)
    if error is not None:
        print_error(error)
        return
    print_success("Your PIN has been changed. Use the new PIN next time you log in.")


def download_my_data(accounts, transactions, account_number):
    """Feature 11: saves a copy of all data held about the customer."""
    print_header("DOWNLOAD MY DATA")
    print("  This saves a copy of ALL data we hold about you.")
    print("  Your PIN is NOT included (it is stored only as a secure hash).")
    path, error = export_customer_data(accounts, transactions, account_number)
    if error is not None:
        print_error(error)
        return
    print_success("Your data was saved to:")
    print("  " + path)
    print(LINE)


def customer_dashboard(accounts, transactions, account_number):
    """Feature 4: the customer menu. Repeats until the customer logs out."""
    while True:
        print_header("CUSTOMER DASHBOARD")
        print("  Welcome, " + accounts[account_number]["name"] + "!")
        print()
        print("  1. Check Balance")
        print("  2. Deposit Money")
        print("  3. Withdraw Money")
        print("  4. Transfer Money")
        print("  5. Mini Statement")
        print("  6. Change PIN")
        print("  7. Download My Data")
        print("  8. Logout")
        print()
        choice = get_menu_choice("  Select an option: ",
                                 ["1", "2", "3", "4", "5", "6", "7", "8"])

        if choice == "1":
            check_balance(accounts, account_number)
        elif choice == "2":
            deposit_money(accounts, transactions, account_number)
        elif choice == "3":
            withdraw_money(accounts, transactions, account_number)
        elif choice == "4":
            transfer_money(accounts, transactions, account_number)
        elif choice == "5":
            show_mini_statement(accounts, transactions, account_number)
        elif choice == "6":
            change_pin(accounts, transactions, account_number)
        elif choice == "7":
            download_my_data(accounts, transactions, account_number)
        elif choice == "8":
            print("  You have been logged out. Thank you for banking with us!")
            break


# =====================================================================
# SECTION 9: CONSOLE SCREENS - ADMINISTRATOR FEATURES
# =====================================================================

def admin_login():
    """Returns True if the admin enters correct credentials within 3 tries."""
    print_header("ADMINISTRATOR LOGIN")
    attempts = 0
    while attempts < MAX_ADMIN_ATTEMPTS:
        username = input("  Username: ").strip()
        password = read_secret("  Password: ")
        if admin_login_attempt(username, password):
            print_success("Administrator login successful.")
            return True
        attempts = attempts + 1
        print_error("Invalid username or password. Attempts remaining: "
                    + str(MAX_ADMIN_ATTEMPTS - attempts))
    write_audit("SYSTEM", "ADMIN_LOGIN_BLOCKED",
                str(MAX_ADMIN_ATTEMPTS) + " failed administrator logins in a row")
    print_error("Too many failed attempts. Returning to the main menu.")
    return False


def view_all_accounts(accounts):
    """Admin 1: table of all accounts (PINs are never shown)."""
    print_header("ALL ACCOUNTS")
    if len(accounts) == 0:
        print("  No accounts found.")
        return
    print("  " + "Acc No".ljust(8) + "Name".ljust(22) + "Balance".rjust(18) + "  Status")
    print("  " + "-" * 56)
    for account_number in accounts:
        account = accounts[account_number]
        print("  " + account_number.ljust(8) + account["name"][:21].ljust(22)
              + format_money(account["balance"]).rjust(18) + "  " + get_status_text(account))
    print("  " + "-" * 56)
    print("  Total accounts: " + str(len(accounts)))


def search_account(accounts):
    """Admin 2: shows full details of one account (no PIN)."""
    print_header("SEARCH ACCOUNT")
    account_number = input("  Enter account number to search: ").strip()
    if account_number not in accounts:
        print_error("No account found with number '" + account_number + "'.")
        return
    account = accounts[account_number]
    write_audit(get_admin_username(), "SEARCH_ACCOUNT", "Viewed details of account "
                + account_number)
    print(THIN_LINE)
    print("  Account Number   : " + account_number)
    print("  Customer Name    : " + account["name"])
    print("  Balance          : " + format_money(account["balance"]))
    print("  Account Status   : " + get_status_text(account))
    print("  Failed PIN Tries : " + str(account["failed_attempts"]))
    print("  Created On       : " + account["created_at"])
    print("  Transaction Count: " + str(len(account["transactions"])))
    print(LINE)


def total_accounts_report(accounts):
    """Admin 3: counts total, active and locked accounts."""
    total, active_count, locked_count = count_accounts(accounts)
    print_header("TOTAL ACCOUNTS REPORT")
    print("  Total Accounts : " + str(total))
    print("  Active Accounts: " + str(active_count))
    print("  Locked Accounts: " + str(locked_count))
    print(LINE)


def total_money_report(accounts):
    """Admin 4: adds up every account's balance."""
    print_header("TOTAL MONEY IN BANK")
    print("  Number of Accounts     : " + str(len(accounts)))
    print("  Total Customer Deposits: " + format_money(get_total_money(accounts)))
    print(LINE)


def transaction_report(transactions):
    """Admin 5: summarises all transactions by type."""
    summary = summarize_transactions(transactions)

    print_header("TRANSACTION REPORT")
    print("  Total Transaction Records: " + str(len(transactions)))
    print(THIN_LINE)
    print("  " + "Type".ljust(18) + "Count".rjust(7) + "Total Amount".rjust(22))
    for label, transaction_type in REPORT_ROWS:
        count, total = summary[transaction_type]
        print("  " + label.ljust(18) + str(count).rjust(7) + format_money(total).rjust(22))
    print(THIN_LINE)
    print("  Total Transfer Fees Collected: " + format_money(summary["TRANSFER_FEE"][1]))
    print(LINE)


def unlock_account(accounts, transactions):
    """Admin 6: unlocks a locked account and resets its failed attempts."""
    print_header("UNLOCK CUSTOMER ACCOUNT")
    account_number = input("  Enter account number to unlock: ").strip()
    unlocked, message = apply_unlock(accounts, transactions, account_number)
    if unlocked:
        print_success(message)
    elif account_number in accounts and not accounts[account_number]["is_locked"]:
        print("  " + message)            # already active: information, not an error
    else:
        print_error(message)


def suspicious_activity_report(accounts, transactions):
    """Admin 7: possible fraud or misuse."""
    alerts = find_suspicious_activity(accounts, transactions)
    print_header("SUSPICIOUS ACTIVITY REPORT")
    print("  Rules: single transaction >= " + format_money(LARGE_TRANSACTION_ALERT) + "; "
          + str(RAPID_TRANSFER_COUNT) + "+ transfers in " + str(RAPID_TRANSFER_MINUTES) + " min;")
    print("  payment leaving < " + str(DRAIN_PERCENT_LEFT) + "% of the balance; "
          "locked accounts; failed PINs.")
    print(THIN_LINE)
    if len(alerts) == 0:
        print("  No suspicious activity found.")
    number = 1
    for alert in alerts:
        print("  " + str(number) + ". [" + alert["severity"] + "] " + alert["rule"]
              + " - account " + alert["account_number"])
        when = (" | " + alert["when"]) if alert["when"] else ""
        print("     " + alert["details"] + when)
        number = number + 1
    print(THIN_LINE)
    print("  Total alerts: " + str(len(alerts)))
    print(LINE)


def print_amount_row(label, amount):
    print("  " + label.ljust(40) + format_money(amount).rjust(18))


def financial_statements_report(accounts, transactions):
    """Admin 8: balance sheet, income statement and cash flow statement."""
    report = build_financial_statements(accounts, transactions)
    print_header("BANK FINANCIAL STATEMENTS")
    print("  BALANCE SHEET (as at " + report["as_at"] + ")")
    print("  Assets")
    print_amount_row("    Cash held by the bank", report["cash_held"])
    print("  Liabilities")
    print_amount_row("    Customer deposits (owed to customers)", report["customer_deposits"])
    print("  Equity")
    print_amount_row("    Retained earnings (fee income)", report["retained_earnings"])
    print_amount_row("  Liabilities + Equity", report["liabilities_and_equity"])
    if abs(report["difference"]) < 0.005:
        print("  Check: BALANCED (assets = liabilities + equity)")
    else:
        print("  Check: NOT BALANCED - difference " + format_money(report["difference"]))
    print(THIN_LINE)
    print("  INCOME STATEMENT")
    print_amount_row("    Transfer fee income", report["fee_income"])
    print_amount_row("    Expenses (none in this simulation)", report["expenses"])
    print_amount_row("  Net profit", report["net_profit"])
    print(THIN_LINE)
    print("  CASH FLOW STATEMENT")
    print_amount_row("    Cash in (opening deposits + deposits)", report["cash_in"])
    print_amount_row("    Cash out (withdrawals)", report["cash_out"])
    print_amount_row("  Net cash flow", report["net_cash_flow"])
    print(THIN_LINE)
    print("  " + "Month".ljust(9) + "Cash In".rjust(17) + "Cash Out".rjust(17) + "Fees".rjust(14))
    for month, row in report["monthly"]:
        print("  " + month.ljust(9) + format_money(row["cash_in"]).rjust(17)
              + format_money(row["cash_out"]).rjust(17) + format_money(row["fees"]).rjust(14))
    print(LINE)


def audit_log_report():
    """Admin 9: the most recent audit log entries."""
    entries = read_audit_log()
    print_header("AUDIT LOG (newest first)")
    if len(entries) == 0:
        print("  The audit log is empty.")
    for entry in entries[:20]:
        print("  " + entry["time"] + " | " + entry["actor"] + " | " + entry["action"])
        if entry["details"]:
            print("      " + entry["details"])
    print(THIN_LINE)
    print("  Showing " + str(min(len(entries), 20)) + " of " + str(len(entries)) + " entries.")
    print(LINE)


def change_admin_password_console():
    """Admin 10: change the administrator password (stored hashed)."""
    print_header("CHANGE ADMIN PASSWORD")
    print("  Rules: at least " + str(MIN_ADMIN_PASSWORD_LENGTH)
          + " characters, with at least one letter and one digit.")
    current = read_secret("  Current password: ")
    new = read_secret("  New password: ")
    confirm = read_secret("  Confirm new password: ")
    error = change_admin_password(current, new, confirm)
    if error is not None:
        print_error(error)
        return
    print_success("Administrator password changed. It is stored only as a salted hash.")


def admin_dashboard(accounts, transactions):
    """The admin menu. Repeats until the admin chooses Exit."""
    while True:
        print_header("ADMIN DASHBOARD")
        print("  1. View All Accounts")
        print("  2. Search Account")
        print("  3. Total Accounts Report")
        print("  4. Total Money in Bank")
        print("  5. View Transaction Report")
        print("  6. Unlock Customer Account")
        print("  7. Suspicious Activity Report")
        print("  8. Financial Statements")
        print("  9. Audit Log")
        print("  10. Change Admin Password")
        print("  11. Exit Admin Dashboard")
        print()
        choice = get_menu_choice("  Select an option: ",
                                 ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"])

        if choice == "1":
            view_all_accounts(accounts)
        elif choice == "2":
            search_account(accounts)
        elif choice == "3":
            total_accounts_report(accounts)
        elif choice == "4":
            total_money_report(accounts)
        elif choice == "5":
            transaction_report(transactions)
        elif choice == "6":
            unlock_account(accounts, transactions)
        elif choice == "7":
            suspicious_activity_report(accounts, transactions)
        elif choice == "8":
            financial_statements_report(accounts, transactions)
        elif choice == "9":
            audit_log_report()
        elif choice == "10":
            change_admin_password_console()
        elif choice == "11":
            write_audit(get_admin_username(), "ADMIN_LOGOUT", "Administrator signed out")
            print("  Logged out of the admin dashboard.")
            break


# =====================================================================
# SECTION 10: MAIN MENU (program starts here)
# =====================================================================

def show_welcome_screen():
    print()
    print(LINE)
    print(BANK_NAME.center(50))
    print("ATM SIMULATOR".center(50))
    print(LINE)
    print("  Welcome to our banking system.")
    print()
    print("  1. Customer Login")
    print("  2. Create New Account")
    print("  3. Administrator Login")
    print("  4. About & Ethics")
    print("  5. Exit")
    print()


def show_about():
    """Feature: professional codes, privacy notice, terms, licence and limitations."""
    def show_lines(lines):
        for line in lines:
            print(textwrap.fill(line, width=66, initial_indent="  - ", subsequent_indent="    "))

    print_header("ABOUT & ETHICS")
    print(textwrap.fill(DISCLAIMER, width=66, initial_indent="  ", subsequent_indent="  "))
    print(THIN_LINE)
    print("  PROFESSIONAL CODES OF CONDUCT IN THIS PROJECT")
    for code, principle, how in ETHICS_MAPPING:
        print("  [" + code + "] " + principle)
        print(textwrap.fill(how, width=66, initial_indent="      ", subsequent_indent="      "))
    print(THIN_LINE)
    print("  PRIVACY NOTICE")
    show_lines(PRIVACY_NOTICE)
    print(THIN_LINE)
    print("  TERMS OF USE")
    show_lines(TERMS_OF_USE)
    print(THIN_LINE)
    print("  KNOWN LIMITATIONS (honest disclosure)")
    show_lines(KNOWN_LIMITATIONS)
    print(THIN_LINE)
    print(textwrap.fill(LICENCE_SUMMARY, width=66, initial_indent="  ", subsequent_indent="  "))
    print(LINE)


def main():
    """The console version of the program."""
    accounts, transactions = load_data()
    if accounts is None:
        # We stop here on purpose: starting with empty data and then
        # saving would ERASE the existing (damaged) data files.
        print()
        print("  The program cannot start because a data file could not be loaded.")
        print("  Fix or restore the file, or delete BOTH accounts.json and")
        print("  transactions.json to start again with empty demo data.")
        return

    ensure_data_files(accounts, transactions)

    while True:
        show_welcome_screen()
        choice = get_menu_choice("  Please select an option: ", ["1", "2", "3", "4", "5"])

        if choice == "1":
            account_number = customer_login(accounts, transactions)
            if account_number is not None:
                customer_dashboard(accounts, transactions, account_number)
        elif choice == "2":
            create_account(accounts, transactions)
        elif choice == "3":
            if admin_login():
                admin_dashboard(accounts, transactions)
        elif choice == "4":
            show_about()
        elif choice == "5":
            print()
            print("  Thank you for using the ATM Simulator. Goodbye!")
            print(LINE)
            break


def run_console():
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or the end of input: exit politely instead of crashing.
        # All completed transactions were already saved.
        print()
        print("  Program closed. All completed transactions were already saved.")


def run_gui():
    """
    Starts the graphical version (gui.py). Returns False if no GUI is
    available on this computer (no tkinter, or no screen), so the
    caller can fall back to the console version.
    """
    try:
        import tkinter
    except ImportError:
        return False

    # gui.py does "import main". This line makes it reuse THIS already
    # loaded file instead of loading main.py a second time.
    sys.modules.setdefault("main", sys.modules[__name__])
    import gui
    try:
        gui.run_app()
    except tkinter.TclError as error:          # e.g. no display available
        print("  The GUI could not be opened (" + str(error) + ").")
        return False
    return True


# This 'if' means the program runs only when this file is started
# directly (python main.py), not when it is imported by another file.
if __name__ == "__main__":
    if "--console" in sys.argv[1:]:
        run_console()
    elif not run_gui():
        print("  Starting the console version instead.")
        run_console()
