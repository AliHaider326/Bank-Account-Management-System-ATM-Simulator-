"""
=====================================================================
  BANK ACCOUNT MANAGEMENT SYSTEM (ATM SIMULATOR)
  Professional Practices In IT (PPIT) - Semester Project
=====================================================================

An EDUCATIONAL console program that simulates basic ATM / banking
operations. It is NOT connected to any real bank and must never be
used with real customer information.

How to run (from inside the Source_Code folder):
    python main.py

Data is stored in two JSON files that live next to this file:
    accounts.json      -> all customer accounts (a dictionary)
    transactions.json  -> every transaction record (a list)

Only Python's built-in modules are used, so nothing needs installing.
"""

import json        # reading and writing the JSON data files
import os          # building file paths and replacing files safely
import sys         # checking whether we are running in a real terminal
import math        # math.isfinite() rejects "nan" and "inf" as amounts
import getpass     # hides the PIN / password while it is typed
from datetime import datetime   # dates and times for transactions


# ---------------------------------------------------------------------
# CONSTANTS (important rules of the bank, kept in one place)
# Changing a value here changes the behaviour of the whole program.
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

# Demonstration credentials ONLY - a real system must never do this.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# The data files are stored in the same folder as main.py, so the
# program finds them no matter which folder it is started from.
PROGRAM_FOLDER = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(PROGRAM_FOLDER, "accounts.json")
TRANSACTIONS_FILE = os.path.join(PROGRAM_FOLDER, "transactions.json")

DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"
LINE = "=" * 50
THIN_LINE = "-" * 50


# =====================================================================
# SECTION 1: DISPLAY HELPERS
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


def print_success(message):
    print("  [SUCCESS] " + message)


def get_current_date():
    return datetime.now().strftime(DATE_FORMAT)


def get_current_time():
    return datetime.now().strftime(TIME_FORMAT)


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
        print_error("Could not read " + os.path.basename(file_path) + ": " + str(error))
        return None

    if text.strip() == "":          # an empty file is treated as "no data yet"
        return empty_value

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        print_error(os.path.basename(file_path) + " is damaged (invalid JSON).")
        print("          Details: " + str(error))
        return None

    # The file must hold the right kind of data: a dictionary of accounts
    # or a list of transactions.
    if type(data) != type(empty_value):
        print_error(os.path.basename(file_path) + " does not contain the expected data.")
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
        print_error("Could not save " + os.path.basename(file_path) + ": " + str(error))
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


# =====================================================================
# SECTION 3: INPUT VALIDATION HELPERS (re-used by many features)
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


def is_valid_pin_format(pin):
    """A PIN is valid only if it is exactly 4 characters and all are digits."""
    return len(pin) == PIN_LENGTH and pin.isdigit()


def is_valid_account_number_format(account_number):
    """Account numbers are 6 digits, e.g. 100001."""
    return len(account_number) == 6 and account_number.isdigit()


def get_amount(prompt):
    """
    Asks for a money amount until a valid one is entered.
    Returns the amount as a float, or None if the user types X to cancel.

    Rules: must be a number, greater than zero, at most 2 decimal places,
    and not larger than MAX_TRANSACTION_AMOUNT.
    """
    while True:
        text = input(prompt).strip().replace(",", "")   # allow "5,000"

        if text.upper() == "X":
            print("  Operation cancelled.")
            return None
        if text == "":
            print_error("Amount cannot be empty. Enter a number, or X to cancel.")
            continue

        try:
            amount = float(text)
        except ValueError:
            print_error("'" + text + "' is not a number. Use digits only, e.g. 1500")
            continue

        if not math.isfinite(amount):        # blocks "nan" and "inf"
            print_error("Please enter a normal number, e.g. 1500")
        elif amount < 0:
            print_error("Amount cannot be negative.")
        elif amount == 0:
            print_error("Amount must be greater than zero.")
        elif round(amount, 2) != amount:
            print_error("Amount can have at most 2 decimal places (paisa).")
        elif amount > MAX_TRANSACTION_AMOUNT:
            print_error("Amount cannot be more than " + format_money(MAX_TRANSACTION_AMOUNT)
                        + " in a single transaction.")
        else:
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


# =====================================================================
# SECTION 5: ACCOUNT CREATION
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


def get_valid_name():
    """Asks for the customer's full name until it is valid."""
    while True:
        name = input("  Enter full name: ")
        name = " ".join(name.split())    # remove extra spaces: "  ali   khan " -> "ali khan"

        if name == "":
            print_error("Name cannot be empty.")
            continue
        if len(name) < 3 or len(name) > 50:
            print_error("Name must be between 3 and 50 characters long.")
            continue

        # Every character must be a letter or a space.
        all_valid = True
        for character in name:
            if not (character.isalpha() or character == " "):
                all_valid = False
        if not all_valid:
            print_error("Name may only contain letters and spaces (no digits or symbols).")
            continue

        return name.title()             # "ali ahmed" -> "Ali Ahmed"


def get_initial_deposit():
    """Asks for the opening deposit (minimum MINIMUM_INITIAL_DEPOSIT)."""
    print("  (Minimum opening deposit is " + format_money(MINIMUM_INITIAL_DEPOSIT) + ")")
    while True:
        amount = get_amount("  Enter initial deposit amount (or X to cancel): ")
        if amount is None:
            return None
        if amount < MINIMUM_INITIAL_DEPOSIT:
            print_error("The minimum opening deposit is " + format_money(MINIMUM_INITIAL_DEPOSIT) + ".")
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

    account_number = generate_account_number(accounts)
    created_at = get_current_date() + " " + get_current_time()

    # Each account is a dictionary stored under its account number.
    accounts[account_number] = {
        "name": name,
        "pin": pin,
        "balance": initial_deposit,
        "is_locked": False,
        "failed_attempts": 0,
        "transactions": [],
        "created_at": created_at,
    }
    record_transaction(accounts, transactions, account_number, "ACCOUNT_CREATED",
                       initial_deposit, 0.0, initial_deposit, "Opening deposit")

    if not save_data(accounts, transactions):
        # Undo: remove the account so memory matches the files.
        undo_new_records(accounts, transactions, len(transactions) - 1)
        del accounts[account_number]
        print_error("The account could not be saved. Please try again.")
        return

    print_header("ACCOUNT CREATED SUCCESSFULLY")
    print("  Account Holder : " + name)
    print("  Account Number : " + account_number)
    print("  Opening Balance: " + format_money(initial_deposit))
    print("  Created On     : " + created_at)
    print(THIN_LINE)
    print("  IMPORTANT: Please remember your account number")
    print("  and PIN. You need both to log in.")
    print(LINE)


# =====================================================================
# SECTION 6: CUSTOMER LOGIN (with account locking)
# =====================================================================

def customer_login(accounts, transactions):
    """
    Feature 3. Returns the account number if login succeeds, otherwise None.

    Every wrong PIN increases 'failed_attempts' (saved to file, so it
    counts even across separate login tries). When it reaches
    MAX_PIN_ATTEMPTS the account is locked; only the admin can unlock it.
    """
    print_header("CUSTOMER LOGIN")
    account_number = input("  Enter account number: ").strip()

    if not is_valid_account_number_format(account_number):
        print_error("Account numbers have 6 digits, e.g. 100001.")
        return None
    if account_number not in accounts:
        print_error("No account found with number " + account_number + ".")
        return None

    account = accounts[account_number]
    if account["is_locked"]:
        print_error("This account is LOCKED after too many wrong PIN attempts.")
        print("          Please contact the administrator to unlock it.")
        return None

    while account["failed_attempts"] < MAX_PIN_ATTEMPTS:
        pin = read_secret("  Enter 4-digit PIN: ")

        if not is_valid_pin_format(pin):
            # A badly typed PIN (e.g. letters) is not counted as an attempt.
            print_error("PIN must be exactly 4 digits. This try was not counted.")
            continue

        if pin == account["pin"]:
            account["failed_attempts"] = 0          # reset the counter
            save_data(accounts, transactions)
            print_success("Login successful. Welcome, " + account["name"] + "!")
            return account_number

        # Wrong PIN
        account["failed_attempts"] = account["failed_attempts"] + 1
        remaining = MAX_PIN_ATTEMPTS - account["failed_attempts"]
        if remaining > 0:
            save_data(accounts, transactions)
            print_error("Incorrect PIN. Attempts remaining: " + str(remaining))

    # The loop ended because all attempts were used up -> lock the account.
    account["is_locked"] = True
    save_data(accounts, transactions)
    print_error("Incorrect PIN entered " + str(MAX_PIN_ATTEMPTS) + " times.")
    print("          Your account has been LOCKED for security.")
    print("          Please contact the administrator to unlock it.")
    return None


# =====================================================================
# SECTION 7: CUSTOMER FEATURES
# =====================================================================

def check_balance(accounts, account_number):
    """Feature 5: shows the balance (never the PIN)."""
    account = accounts[account_number]
    print_header("BALANCE ENQUIRY")
    print("  Account Holder   : " + account["name"])
    print("  Account Number   : " + account_number)
    print("  Available Balance: " + format_money(account["balance"]))
    print(LINE)


def print_receipt(title, lines):
    """Prints a receipt. 'lines' is a list of (label, value) pairs."""
    print_header(title)
    for label, value in lines:
        print("  " + label.ljust(20) + ": " + value)
    print(LINE)


def deposit_money(accounts, transactions, account_number):
    """Feature 6: adds money to the account and prints a receipt."""
    print_header("DEPOSIT MONEY")
    amount = get_amount("  Enter amount to deposit (or X to cancel): ")
    if amount is None:
        return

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
        print_error("Deposit could not be saved, so it was cancelled. Balance unchanged.")
        return

    print_receipt("DEPOSIT RECEIPT", [
        ("Transaction ID", record["transaction_id"]),
        ("Account Number", account_number),
        ("Amount Deposited", format_money(amount)),
        ("Previous Balance", format_money(previous_balance)),
        ("New Balance", format_money(new_balance)),
        ("Date & Time", record["date"] + " " + record["time"]),
        ("Status", record["status"]),
    ])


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

    # All checks happen BEFORE the balance is touched.
    if amount > account["balance"]:
        print_error("Insufficient balance. You can withdraw at most "
                    + format_money(account["balance"]) + ".")
        return
    if amount > remaining_limit:
        print_error("This exceeds your daily limit. You can withdraw at most "
                    + format_money(remaining_limit) + " more today.")
        return

    previous_balance = account["balance"]
    new_balance = round(previous_balance - amount, 2)
    count_before = len(transactions)

    account["balance"] = new_balance
    record = record_transaction(accounts, transactions, account_number, "WITHDRAWAL",
                                amount, previous_balance, new_balance, "Cash withdrawal")

    if not save_data(accounts, transactions):
        account["balance"] = previous_balance                 # undo
        undo_new_records(accounts, transactions, count_before)
        print_error("Withdrawal could not be saved, so it was cancelled. Balance unchanged.")
        return

    print_receipt("WITHDRAWAL RECEIPT", [
        ("Transaction ID", record["transaction_id"]),
        ("Account Number", account_number),
        ("Amount Withdrawn", format_money(amount)),
        ("Previous Balance", format_money(previous_balance)),
        ("New Balance", format_money(new_balance)),
        ("Limit Left Today", format_money(remaining_limit - amount)),
        ("Date & Time", record["date"] + " " + record["time"]),
        ("Status", record["status"]),
    ])
    print("  Please collect your cash.")


def transfer_money(accounts, transactions, account_number):
    """
    Feature 8: sends money to another account.

    Steps: (1) validate the recipient, (2) validate the amount,
    (3) check the sender can pay amount + fee, (4) ask for confirmation,
    (5) only then change BOTH balances and record the transactions.
    Because every check is done before any balance changes, a failed
    or cancelled transfer leaves both accounts exactly as they were.
    """
    sender = accounts[account_number]
    print_header("TRANSFER MONEY")
    print("  Available Balance: " + format_money(sender["balance"]))
    print("  Transfer Fee     : " + format_money(TRANSFER_FEE) + " per transfer")
    print(THIN_LINE)

    # Step 1: recipient
    recipient_number = input("  Enter recipient account number: ").strip()
    if not is_valid_account_number_format(recipient_number):
        print_error("Account numbers have 6 digits, e.g. 100002.")
        return
    if recipient_number == account_number:
        print_error("You cannot transfer money to your own account.")
        return
    if recipient_number not in accounts:
        print_error("No account found with number " + recipient_number + ".")
        return
    recipient = accounts[recipient_number]

    # Step 2: amount
    amount = get_amount("  Enter amount to transfer (or X to cancel): ")
    if amount is None:
        return

    # Step 3: can the sender afford amount + fee?
    total_deduction = amount + TRANSFER_FEE
    if total_deduction > sender["balance"]:
        print_error("Insufficient balance. Amount + fee = " + format_money(total_deduction)
                    + ", but your balance is " + format_money(sender["balance"]) + ".")
        return

    # Step 4: confirmation
    print_header("CONFIRM TRANSFER")
    print("  Recipient Name   : " + recipient["name"])
    print("  Recipient Account: " + recipient_number)
    print("  Transfer Amount  : " + format_money(amount))
    print("  Transfer Fee     : " + format_money(TRANSFER_FEE))
    print("  Total Deduction  : " + format_money(total_deduction))
    print(LINE)
    if not get_yes_no("  Confirm this transfer? (Y/N): "):
        print("  Transfer cancelled. No money was moved.")
        return

    # Step 5: update balances and record linked transactions
    sender_before = sender["balance"]
    recipient_before = recipient["balance"]
    sender_after_transfer = round(sender_before - amount, 2)
    sender_after_fee = round(sender_after_transfer - TRANSFER_FEE, 2)
    recipient_after = round(recipient_before + amount, 2)
    count_before = len(transactions)

    sender["balance"] = sender_after_fee
    recipient["balance"] = recipient_after

    sent = record_transaction(accounts, transactions, account_number, "TRANSFER_SENT",
                              amount, sender_before, sender_after_transfer,
                              "Transfer to " + recipient_number)
    # The fee and received records mention the sent record's ID, which links them.
    fee = record_transaction(accounts, transactions, account_number, "TRANSFER_FEE",
                             TRANSFER_FEE, sender_after_transfer, sender_after_fee,
                             "Fee for " + sent["transaction_id"])
    record_transaction(accounts, transactions, recipient_number, "TRANSFER_RECEIVED",
                       amount, recipient_before, recipient_after,
                       "Transfer from " + account_number + " (ref " + sent["transaction_id"] + ")")

    if not save_data(accounts, transactions):
        sender["balance"] = sender_before                     # undo both sides
        recipient["balance"] = recipient_before
        undo_new_records(accounts, transactions, count_before)
        print_error("Transfer could not be saved, so it was cancelled. No money was moved.")
        return

    print_receipt("TRANSFER RECEIPT", [
        ("Transaction ID", sent["transaction_id"]),
        ("Fee Transaction ID", fee["transaction_id"]),
        ("From Account", account_number),
        ("To Account", recipient_number),
        ("Recipient Name", recipient["name"]),
        ("Transfer Amount", format_money(amount)),
        ("Transfer Fee", format_money(TRANSFER_FEE)),
        ("Total Deducted", format_money(total_deduction)),
        ("Previous Balance", format_money(sender_before)),
        ("New Balance", format_money(sender_after_fee)),
        ("Date & Time", sent["date"] + " " + sent["time"]),
        ("Status", sent["status"]),
    ])


def show_mini_statement(accounts, transactions, account_number):
    """Feature 9: shows the last MINI_STATEMENT_SIZE transactions, newest first."""
    print_header("MINI STATEMENT")
    print("  Account Number: " + account_number)
    print("  Account Holder: " + accounts[account_number]["name"])
    print(THIN_LINE)

    history = get_account_transactions(accounts, transactions, account_number)
    if len(history) == 0:
        print("  No transactions found.")
        print(LINE)
        return

    # Money coming IN gets a "+" sign; money going OUT gets a "-" sign.
    money_in_types = ["ACCOUNT_CREATED", "DEPOSIT", "TRANSFER_RECEIVED"]

    last_records = history[-MINI_STATEMENT_SIZE:]     # slicing: the last 5 items
    last_records.reverse()                             # newest first

    number = 1
    for record in last_records:
        if record["type"] in money_in_types:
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
    if current_pin != account["pin"]:
        print_error("Current PIN is incorrect. PIN was not changed.")
        return

    new_pin = read_secret("  Enter new 4-digit PIN: ")
    if not is_valid_pin_format(new_pin):
        print_error("New PIN must be exactly 4 digits. PIN was not changed.")
        return
    if new_pin == account["pin"]:
        print_error("New PIN must be different from the current PIN. PIN was not changed.")
        return

    confirm_pin = read_secret("  Confirm new PIN: ")
    if confirm_pin != new_pin:
        print_error("PINs do not match. PIN was not changed.")
        return

    old_pin = account["pin"]
    account["pin"] = new_pin
    if not save_data(accounts, transactions):
        account["pin"] = old_pin                               # undo
        print_error("New PIN could not be saved. Your old PIN still works.")
        return
    print_success("Your PIN has been changed. Use the new PIN next time you log in.")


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
        print("  7. Logout")
        print()
        choice = get_menu_choice("  Select an option: ", ["1", "2", "3", "4", "5", "6", "7"])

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
            print("  You have been logged out. Thank you for banking with us!")
            break


# =====================================================================
# SECTION 8: ADMINISTRATOR FEATURES
# =====================================================================

def admin_login():
    """Returns True if the admin enters correct credentials within 3 tries."""
    print_header("ADMINISTRATOR LOGIN")
    attempts = 0
    while attempts < MAX_ADMIN_ATTEMPTS:
        username = input("  Username: ").strip()
        password = read_secret("  Password: ")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            print_success("Administrator login successful.")
            return True
        attempts = attempts + 1
        print_error("Invalid username or password. Attempts remaining: "
                    + str(MAX_ADMIN_ATTEMPTS - attempts))
    print_error("Too many failed attempts. Returning to the main menu.")
    return False


def get_status_text(account):
    if account["is_locked"]:
        return "LOCKED"
    return "ACTIVE"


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
    locked_count = 0
    for account_number in accounts:
        if accounts[account_number]["is_locked"]:
            locked_count = locked_count + 1
    active_count = len(accounts) - locked_count

    print_header("TOTAL ACCOUNTS REPORT")
    print("  Total Accounts : " + str(len(accounts)))
    print("  Active Accounts: " + str(active_count))
    print("  Locked Accounts: " + str(locked_count))
    print(LINE)


def total_money_report(accounts):
    """
    Admin 4: adds up every account's balance.
    NOTE: this is a simple educational report, not a real bank
    accounting system (real banks track much more than balances).
    """
    total = 0.0
    for account_number in accounts:
        total = total + accounts[account_number]["balance"]

    print_header("TOTAL MONEY IN BANK")
    print("  Number of Accounts     : " + str(len(accounts)))
    print("  Total Customer Deposits: " + format_money(round(total, 2)))
    print(LINE)


def transaction_report(transactions):
    """
    Admin 5: summarises all transactions.
    We loop once through the list and add each record's amount to the
    matching total, while also counting how many of each type there are.
    """
    opening_total = deposit_total = withdrawal_total = transfer_total = fee_total = 0.0
    opening_count = deposit_count = withdrawal_count = transfer_count = fee_count = 0

    for record in transactions:
        if record["status"] != "SUCCESS":
            continue
        if record["type"] == "ACCOUNT_CREATED":
            opening_count = opening_count + 1
            opening_total = opening_total + record["amount"]
        elif record["type"] == "DEPOSIT":
            deposit_count = deposit_count + 1
            deposit_total = deposit_total + record["amount"]
        elif record["type"] == "WITHDRAWAL":
            withdrawal_count = withdrawal_count + 1
            withdrawal_total = withdrawal_total + record["amount"]
        elif record["type"] == "TRANSFER_SENT":
            # Each transfer has a SENT and a RECEIVED record; we count only
            # SENT so one transfer is not counted twice.
            transfer_count = transfer_count + 1
            transfer_total = transfer_total + record["amount"]
        elif record["type"] == "TRANSFER_FEE":
            fee_count = fee_count + 1
            fee_total = fee_total + record["amount"]

    print_header("TRANSACTION REPORT")
    print("  Total Transaction Records: " + str(len(transactions)))
    print(THIN_LINE)
    print("  " + "Type".ljust(18) + "Count".rjust(7) + "Total Amount".rjust(22))
    print("  " + "Opening Deposits".ljust(18) + str(opening_count).rjust(7) + format_money(opening_total).rjust(22))
    print("  " + "Deposits".ljust(18) + str(deposit_count).rjust(7) + format_money(deposit_total).rjust(22))
    print("  " + "Withdrawals".ljust(18) + str(withdrawal_count).rjust(7) + format_money(withdrawal_total).rjust(22))
    print("  " + "Transfers".ljust(18) + str(transfer_count).rjust(7) + format_money(transfer_total).rjust(22))
    print("  " + "Transfer Fees".ljust(18) + str(fee_count).rjust(7) + format_money(fee_total).rjust(22))
    print(THIN_LINE)
    print("  Total Transfer Fees Collected: " + format_money(fee_total))
    print(LINE)


def unlock_account(accounts, transactions):
    """Admin 6: unlocks a locked account and resets its failed attempts."""
    print_header("UNLOCK CUSTOMER ACCOUNT")
    account_number = input("  Enter account number to unlock: ").strip()
    if account_number not in accounts:
        print_error("No account found with number '" + account_number + "'.")
        return
    account = accounts[account_number]
    if not account["is_locked"]:
        print("  Account " + account_number + " is already ACTIVE. Nothing to unlock.")
        return

    account["is_locked"] = False
    account["failed_attempts"] = 0
    if not save_data(accounts, transactions):
        account["is_locked"] = True                            # undo
        account["failed_attempts"] = MAX_PIN_ATTEMPTS
        print_error("Change could not be saved. The account is still locked.")
        return
    print_success("Account " + account_number + " (" + account["name"]
                  + ") has been unlocked. Failed attempts reset to 0.")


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
        print("  7. Exit Admin Dashboard")
        print()
        choice = get_menu_choice("  Select an option: ", ["1", "2", "3", "4", "5", "6", "7"])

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
            print("  Logged out of the admin dashboard.")
            break


# =====================================================================
# SECTION 9: MAIN MENU (program starts here)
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
    print("  4. Exit")
    print()


def main():
    accounts, transactions = load_data()
    if accounts is None:
        # We stop here on purpose: starting with empty data and then
        # saving would ERASE the existing (damaged) data files.
        print()
        print("  The program cannot start because a data file could not be loaded.")
        print("  Fix or restore the file, or delete BOTH accounts.json and")
        print("  transactions.json to start again with empty demo data.")
        return

    # Create the files on the very first run so they always exist.
    if not os.path.exists(ACCOUNTS_FILE) or not os.path.exists(TRANSACTIONS_FILE):
        save_data(accounts, transactions)

    while True:
        show_welcome_screen()
        choice = get_menu_choice("  Please select an option: ", ["1", "2", "3", "4"])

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
            print()
            print("  Thank you for using the ATM Simulator. Goodbye!")
            print(LINE)
            break


# This 'if' means main() runs only when this file is started directly
# (python main.py), not when it is imported by another file.
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or the end of input: exit politely instead of crashing.
        # All completed transactions were already saved.
        print()
        print("  Program closed. All completed transactions were already saved.")
