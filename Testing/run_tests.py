"""
Automated test script for the ATM Simulator (optional - for checking).

How it works:
  1. main.py is copied into a temporary folder, so the real
     accounts.json / transactions.json are NEVER touched.
  2. Each test starts "main.py --console" (the text version) and "types" the
     inputs for it (the same keys a person would press).
  3. The test then checks the printed output and the saved JSON files.

Run it from the project folder with:
    python Testing/run_tests.py
"""

import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

SOURCE_MAIN = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "Source_Code", "main.py")

work_folder = tempfile.mkdtemp(prefix="atm_test_")
shutil.copy(SOURCE_MAIN, os.path.join(work_folder, "main.py"))
ACCOUNTS = os.path.join(work_folder, "accounts.json")
TRANSACTIONS = os.path.join(work_folder, "transactions.json")

results = []   # list of (test_id, feature, input, expected, actual, passed)


def run_program(inputs):
    """Runs main.py once, typing each item of 'inputs' followed by Enter."""
    typed = "\n".join(inputs) + "\n"
    completed = subprocess.run([sys.executable, "main.py", "--console"], input=typed, text=True,
                               capture_output=True, cwd=work_folder, timeout=30)
    return completed.stdout + completed.stderr


def read_accounts():
    with open(ACCOUNTS, encoding="utf-8") as f:
        return json.load(f)


def read_transactions():
    with open(TRANSACTIONS, encoding="utf-8") as f:
        return json.load(f)


def pin_is(account, pin):
    """PINs are stored as 'pbkdf2_sha256$<iterations>$<salt>$<hash>'; re-hash and compare."""
    algorithm, iterations, salt, digest = account["pin_hash"].split("$")
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), bytes.fromhex(salt),
                               int(iterations)).hex() == digest


def read_audit():
    path = os.path.join(work_folder, "audit_log.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check(test_id, feature, test_input, expected, passed, actual):
    results.append((test_id, feature, test_input, expected, actual, passed))
    print(("PASS" if passed else "FAIL") + "  " + test_id + "  " + feature + " -> " + actual)


def login(account, pin):
    return ["1", account, pin]


# ---------------------------------------------------------------- setup / files
out = run_program(["5"])
check("TC30", "First run (no data files)", "Start program with no JSON files, choose 4",
      "Files created with empty data, program exits normally",
      os.path.exists(ACCOUNTS) and read_accounts() == {} and read_transactions() == []
      and "Goodbye" in out,
      "accounts.json = {}, transactions.json = [] created; exited with Goodbye")

# ---------------------------------------------------------------- account creation
out = run_program(["2", "ali ahmed", "5000", "1234", "1234", "Y", "5"])
acc = read_accounts()
check("TC01", "Create valid account", "Name 'ali ahmed', deposit 5000, PIN 1234",
      "Account created successfully",
      "ACCOUNT CREATED SUCCESSFULLY" in out and "100001" in acc
      and acc["100001"]["name"] == "Ali Ahmed" and acc["100001"]["balance"] == 5000,
      "Account 100001 'Ali Ahmed' created with PKR 5,000.00")

out = run_program(["2", "", "   ", "Valid Name", "X", "5"])
check("TC02", "Create account with empty name", "Name '' and '   '",
      "Rejected", "Name cannot be empty." in out and len(read_accounts()) == 1,
      "'Name cannot be empty.' shown twice; no account created")

out = run_program(["2", "Ali123", "Ali@Khan", "X", "Valid Name", "X", "5"])
check("TC31", "Create account with digits/symbols in name", "'Ali123', 'Ali@Khan'",
      "Rejected", out.count("may only contain letters") == 2,
      "'Name may only contain letters and spaces' shown for both")

out = run_program(["2", "sara khan", "3000", "12a4", "123", "12345", "5678", "5678", "Y", "5"])
acc = read_accounts()
check("TC03", "Create account with invalid PIN", "PINs '12a4', '123', '12345' then 5678",
      "Rejected; valid PIN then accepted",
      out.count("PIN must be exactly 4 digits") == 3 and "100002" in acc,
      "Invalid PINs rejected 3 times; account 100002 created with 5678")

out = run_program(["2", "Test User", "-500", "X", "5"])
check("TC04", "Create account with negative deposit", "Deposit -500",
      "Rejected", "Amount cannot be negative." in out and len(read_accounts()) == 2,
      "'Amount cannot be negative.' shown; no account created")

out = run_program(["2", "Test User", "100", "abc", "X", "5"])
check("TC32", "Create account below minimum deposit", "Deposit 100 then 'abc'",
      "Rejected (minimum PKR 500)",
      "minimum opening deposit is PKR 500.00" in out and "is not a number" in out
      and len(read_accounts()) == 2,
      "Minimum deposit message and 'not a number' message shown")

out = run_program(["2", "bilal raza", "1000", "1111", "2222", "1111", "1111", "Y", "5"])
check("TC33", "PIN confirmation mismatch on creation", "PIN 1111 / confirm 2222",
      "Rejected, asked again", "do not match" in out and "100003" in read_accounts(),
      "'The two PINs do not match' shown, then account 100003 created")

# ---------------------------------------------------------------- login
out = run_program(login("100001", "1234") + ["8", "5"])
check("TC05", "Login using correct PIN", "100001 / 1234",
      "Login successful", "Login successful. Welcome, Ali Ahmed!" in out
      and "CUSTOMER DASHBOARD" in out, "Success message and dashboard shown")

out = run_program(login("100001", "9999") + ["1234", "8", "5"])
check("TC06", "Login using incorrect PIN", "100001 / 9999 then 1234",
      "Failed attempt recorded; correct PIN resets counter",
      "Incorrect PIN. Attempts remaining: 2" in out and "Login successful" in out
      and read_accounts()["100001"]["failed_attempts"] == 0,
      "'Attempts remaining: 2' shown; then login OK and counter reset to 0")

run_program(["1", "100001", "9999", "abcd"])   # ends input after 1 wrong + 1 badly formatted
check("TC34", "Failed attempts saved; bad-format PIN not counted", "9999 then 'abcd' then quit",
      "failed_attempts = 1 saved to file",
      read_accounts()["100001"]["failed_attempts"] == 1,
      "failed_attempts = " + str(read_accounts()["100001"]["failed_attempts"]) + " in accounts.json")
run_program(login("100001", "1234") + ["8", "5"])   # reset counter

out = run_program(login("100003", "0000") + ["0001", "0002", "5"])
acc = read_accounts()
check("TC07", "Three incorrect PIN attempts", "100003 / 0000, 0001, 0002",
      "Account locked", "has been LOCKED" in out and acc["100003"]["is_locked"] is True,
      "Lock message shown; is_locked = true in accounts.json")

out = run_program(login("100003", "1111") + ["5"])
check("TC08", "Login to locked account", "100003 (locked) / correct PIN",
      "Login denied", "This account is LOCKED" in out and "Login successful" not in out,
      "'This account is LOCKED' shown before PIN is asked")

out = run_program(["1", "999999", "1", "12ab", "5"])
check("TC35", "Login with non-existent / badly formatted account", "999999 and 12ab",
      "Rejected", "No account found with number 999999" in out
      and "Account numbers have 6 digits" in out, "Both rejected with clear messages")

# ---------------------------------------------------------------- deposit
out = run_program(login("100001", "1234") + ["2", "2000", "8", "5"])
check("TC09", "Deposit valid amount", "Deposit 2000 into 100001 (balance 5000)",
      "Balance increases to 7000", "DEPOSIT RECEIPT" in out and "PKR 7,000.00" in out
      and read_accounts()["100001"]["balance"] == 7000,
      "Receipt shown; balance 5,000 -> 7,000")

out = run_program(login("100001", "1234") + ["2", "-100", "0", "X", "8", "5"])
check("TC10", "Deposit negative / zero amount", "-100 and 0",
      "Rejected", "Amount cannot be negative." in out and "greater than zero" in out
      and read_accounts()["100001"]["balance"] == 7000, "Both rejected; balance still 7,000")

out = run_program(login("100001", "1234") + ["2", "abc", "nan", "inf", "10.555", "X", "8", "5"])
check("TC11", "Deposit letters / invalid numbers", "'abc', 'nan', 'inf', '10.555'",
      "Rejected", "'abc' is not a number" in out and out.count("normal number") == 2
      and "at most 2 decimal places" in out and read_accounts()["100001"]["balance"] == 7000,
      "All four rejected with messages; balance unchanged")

# ---------------------------------------------------------------- withdraw
out = run_program(login("100001", "1234") + ["3", "1000", "8", "5"])
check("TC12", "Withdraw valid amount", "Withdraw 1000 (balance 7000)",
      "Balance decreases to 6000", "WITHDRAWAL RECEIPT" in out
      and read_accounts()["100001"]["balance"] == 6000, "Receipt shown; balance 7,000 -> 6,000")

out = run_program(login("100001", "1234") + ["3", "6500", "8", "5"])
check("TC13", "Withdraw more than balance", "Withdraw 6500 (balance 6000)",
      "Rejected", "Insufficient balance" in out and read_accounts()["100001"]["balance"] == 6000,
      "'Insufficient balance' shown; balance unchanged")

run_program(login("100001", "1234") + ["2", "50000", "8", "5"])   # balance now 56000
out = run_program(login("100001", "1234") + ["3", "24500", "3", "24000", "3", "8", "5"])
check("TC14", "Exceed daily withdrawal limit", "1000 already withdrawn today; try 24500, then 24000, then again",
      "24500 rejected, 24000 accepted, then limit reached",
      "exceeds your daily limit" in out and "PKR 24,000.00 more today" in out
      and "reached today's withdrawal limit" in out
      and read_accounts()["100001"]["balance"] == 32000,
      "24,500 rejected; 24,000 accepted; third attempt blocked; balance 32,000")

# ---------------------------------------------------------------- transfer
before_tx = len(read_transactions())
out = run_program(login("100001", "1234") + ["4", "100002", "2000", "maybe", "Y", "8", "5"])
acc = read_accounts()
new_records = read_transactions()[before_tx:]
types = [r["type"] for r in new_records]
check("TC15", "Transfer to valid account", "100001 -> 100002, PKR 2000, confirm Y",
      "Sender -2020, recipient +2000, linked records",
      "TRANSFER RECEIPT" in out and acc["100001"]["balance"] == 29980
      and acc["100002"]["balance"] == 5000
      and types == ["TRANSFER_SENT", "TRANSFER_FEE", "TRANSFER_RECEIVED"]
      and "Please type Y for yes or N" in out,
      "Sender 32,000 -> 29,980; recipient 3,000 -> 5,000; 3 records; 'maybe' re-asked")

out = run_program(login("100001", "1234") + ["4", "999999", "8", "5"])
check("TC16", "Transfer to nonexistent account", "Recipient 999999",
      "Rejected", "No account found with number 999999" in out, "Rejected with message")

out = run_program(login("100001", "1234") + ["4", "100001", "8", "5"])
check("TC17", "Transfer to own account", "Recipient 100001 (self)",
      "Rejected", "cannot transfer money to your own account" in out, "Rejected with message")

before_tx = len(read_transactions())
out = run_program(login("100001", "1234") + ["4", "100002", "1000", "N", "8", "5"])
acc = read_accounts()
check("TC18", "Cancel transfer confirmation", "PKR 1000 to 100002, answer N",
      "No balance changes", "Transfer cancelled" in out and acc["100001"]["balance"] == 29980
      and acc["100002"]["balance"] == 5000 and len(read_transactions()) == before_tx,
      "Balances unchanged (29,980 / 5,000); no records added")

out = run_program(login("100002", "5678") + ["4", "100001", "4990", "8", "5"])
check("TC36", "Transfer more than balance incl. fee", "Balance 5000, transfer 4990 (+20 fee)",
      "Rejected", "Insufficient balance. Amount + fee = PKR 5,010.00" in out
      and read_accounts()["100002"]["balance"] == 5000, "Rejected; balance unchanged")

# ---------------------------------------------------------------- mini statement
out = run_program(login("100001", "1234") + ["5", "8", "5"])
statement = out.split("MINI STATEMENT")[1].split("Current Balance")[0]
check("TC21", "View mini statement", "Option 5 for 100001 (8 transactions)",
      "Last five transactions displayed, newest first",
      "  5. " in statement and "  6. " not in statement
      and statement.index("TRANSFER_FEE") < statement.index("TRANSFER_SENT"),
      "Exactly 5 entries shown, newest (TRANSFER_FEE) first")

# ---------------------------------------------------------------- change PIN
out = run_program(login("100001", "1234") + ["6", "0000", "8", "5"])
check("TC20", "Change PIN using incorrect current PIN", "Current PIN 0000 (wrong)",
      "Rejected", "Current PIN is incorrect" in out
      and pin_is(read_accounts()["100001"], "1234"), "Rejected; PIN unchanged")

out = run_program(login("100001", "1234") + ["6", "1234", "1234", "6", "1234", "12a4",
                                             "6", "1234", "4321", "4322", "8", "5"])
check("TC37", "Change PIN: same / invalid / mismatch", "new=old, '12a4', confirm mismatch",
      "All rejected", "must be different" in out and "must be exactly 4 digits" in out
      and "PINs do not match" in out and pin_is(read_accounts()["100001"], "1234"),
      "All three rejected; PIN unchanged")

out = run_program(login("100001", "1234") + ["6", "1234", "4321", "4321", "8", "5"])
out2 = run_program(login("100001", "4321") + ["8", "1", "100001", "1234", "4321", "8", "5"])
check("TC19", "Change PIN successfully", "1234 -> 4321, then log in again",
      "New PIN works, old PIN rejected", "PIN has been changed" in out
      and "Login successful" in out2 and "Incorrect PIN" in out2,
      "Changed; new PIN 4321 logs in; old PIN 1234 rejected")

# ---------------------------------------------------------------- admin
out = run_program(["3", "admin", "wrong", "admin", "admin123", "11", "5"])
check("TC22", "Administrator login", "admin/wrong, then admin/admin123",
      "Invalid rejected, then dashboard opens", out.count("Invalid username or password") == 1
      and "ADMIN DASHBOARD" in out, "1 invalid try rejected; dashboard opened")

out = run_program(["3", "x", "x", "y", "y", "z", "z", "5"])
check("TC38", "Admin login fails 3 times", "3 wrong username/password pairs",
      "Back to main menu", "Too many failed attempts" in out and "ADMIN DASHBOARD" not in out,
      "Returned to main menu after 3 failures")

out = run_program(["3", "admin", "admin123", "2", "555555", "2", "100002", "11", "5"])
check("TC23", "Search nonexistent account", "Search 555555, then 100002",
      "Appropriate message; valid search shows details",
      "No account found with number '555555'" in out and "Sara Khan" in out
      and "Transaction Count: 2" in out and "5678" not in out,
      "Not-found message; 100002 details shown without PIN")

out = run_program(["3", "admin", "admin123", "1", "11", "5"])
check("TC39", "Admin view all accounts", "Option 1",
      "Table of accounts, no PINs", "100003" in out and "LOCKED" in out
      and "4321" not in out and "5678" not in out, "3 accounts listed with status; no PINs")

acc = read_accounts()
locked = sum(1 for a in acc.values() if a["is_locked"])
out = run_program(["3", "admin", "admin123", "3", "11", "5"])
check("TC27", "Admin total accounts report", "Option 3",
      "Total 3, Active 2, Locked 1",
      "Total Accounts : 3" in out and "Active Accounts: 2" in out
      and "Locked Accounts: 1" in out and locked == 1, "Total 3 / Active 2 / Locked 1")

expected_total = round(sum(a["balance"] for a in acc.values()), 2)
out = run_program(["3", "admin", "admin123", "4", "11", "5"])
check("TC28", "Admin total bank balance", "Option 4",
      "Sum of balances = " + format(expected_total, ",.2f"),
      "Total Customer Deposits: PKR " + format(expected_total, ",.2f") in out,
      "Shown PKR " + format(expected_total, ",.2f") + " (29,980 + 5,000 + 1,000)")

tx = read_transactions()
fees = sum(r["amount"] for r in tx if r["type"] == "TRANSFER_FEE")
out = run_program(["3", "admin", "admin123", "5", "11", "5"])
out = " ".join(out.split())   # ignore column spacing when comparing
check("TC29", "Admin transaction report", "Option 5",
      "Correct counts and totals",
      "Total Transaction Records: " + str(len(tx)) in out
      and "Deposits 2 PKR 52,000.00" in out
      and "Withdrawals 2 PKR 25,000.00" in out
      and "Transfers 1 PKR 2,000.00" in out
      and "Total Transfer Fees Collected: PKR " + format(fees, ",.2f") in out,
      str(len(tx)) + " records; deposits 2/52,000; withdrawals 2/25,000; transfers 1/2,000; fees 20")

out = run_program(["3", "admin", "admin123", "6", "100001", "6", "100003", "11"]
                  + login("100003", "1111") + ["8", "5"])
check("TC24", "Unlock locked account", "Unlock 100001 (active) then 100003 (locked)",
      "Account unlocked; customer can log in",
      "already ACTIVE" in out and "has been unlocked" in out
      and "Login successful. Welcome, Bilal Raza!" in out
      and read_accounts()["100003"]["failed_attempts"] == 0, "Unlocked; login with 1111 OK")

# ---------------------------------------------------------------- general
out = run_program(["9", "abc", "", "1", "100002", "5678", "9", "8", "5"])
check("TC26", "Invalid menu input", "'9', 'abc', '' at main menu; '9' at dashboard",
      "Program continues safely", out.count("is not a valid option") == 3
      and "You did not enter anything" in out and "Goodbye" in out,
      "Error messages shown; program kept running and exited normally")

saved_balance = read_accounts()["100002"]["balance"]
out = run_program(login("100002", "5678") + ["1", "8", "5"])
check("TC25", "Restart program", "New run, log in 100002, check balance",
      "Previous data remains", "Available Balance: PKR " + format(saved_balance, ",.2f") in out,
      "Balance PKR " + format(saved_balance, ",.2f") + " still there after restart")

ids = [r["transaction_id"] for r in read_transactions()]
expected_ids = ["TXN-" + str(n).zfill(5) for n in range(1, len(ids) + 1)]
check("TC40", "Transaction IDs unique after restarts", "All records after ~35 program runs",
      "TXN-00001 ... sequential, no duplicates", ids == expected_ids,
      str(len(ids)) + " IDs, TXN-00001 to " + ids[-1] + ", no gaps or duplicates")

out = run_program(["1", "100002"])   # input ends suddenly
check("TC41", "Input ends unexpectedly (like Ctrl+C)", "Input stops at PIN prompt",
      "Closes politely, no crash", "Program closed" in out and "Traceback" not in out,
      "Polite message, no error traceback")

# Saving fails (file made read-only): the change must be undone
import stat
balance_before = read_accounts()["100002"]["balance"]
tx_before = len(read_transactions())
os.chmod(ACCOUNTS, stat.S_IREAD)
out = run_program(login("100002", "5678") + ["2", "1000", "1", "8", "5"])
os.chmod(ACCOUNTS, stat.S_IREAD | stat.S_IWRITE)
check("TC44", "Saving fails during deposit", "accounts.json read-only, deposit 1000",
      "Error shown, deposit cancelled, balance unchanged",
      "could not be saved, so it was cancelled" in out
      and "Available Balance: PKR " + format(balance_before, ",.2f") in out
      and read_accounts()["100002"]["balance"] == balance_before
      and len(read_transactions()) == tx_before,
      "Clear error; balance stayed PKR " + format(balance_before, ",.2f") + " on screen and in file")

# Empty / damaged files (use backups so the main data is not lost)
shutil.copy(ACCOUNTS, ACCOUNTS + ".bak")
shutil.copy(TRANSACTIONS, TRANSACTIONS + ".bak")
with open(ACCOUNTS, "w") as f:
    f.write('{"100001": {"name": "Broken"')
out = run_program(["5"])
with open(ACCOUNTS) as f:
    still_broken = f.read() == '{"100001": {"name": "Broken"'
check("TC42", "Malformed accounts.json", "File cut off in the middle",
      "Clear error, program stops, file NOT overwritten",
      "damaged (invalid JSON)" in out and "cannot start" in out and still_broken
      and "Traceback" not in out, "Error explained; program stopped; file left untouched")

with open(ACCOUNTS, "w") as f:
    f.write("")
with open(TRANSACTIONS, "w") as f:
    f.write("   ")
out = run_program(["5"])
check("TC43", "Empty data files", "Both files empty",
      "Starts with empty data", "Goodbye" in out and "Traceback" not in out,
      "Program started normally and exited")
shutil.move(ACCOUNTS + ".bak", ACCOUNTS)
shutil.move(TRANSACTIONS + ".bak", TRANSACTIONS)


# ---------------------------------------------------------------- professional-practice features
acc = read_accounts()
check("TC45", "PINs stored only as salted hashes", "Inspect accounts.json",
      "No plain-text 'pin' field; every account has a pbkdf2 hash",
      all("pin" not in a and a["pin_hash"].startswith("pbkdf2_sha256$") for a in acc.values())
      and pin_is(acc["100002"], "5678"),
      "No 'pin' field; " + str(len(acc)) + " salted PBKDF2 hashes; hash verifies correct PIN")

legacy = read_accounts()
legacy["100002"].pop("pin_hash")
legacy["100002"]["pin"] = "5678"                 # an account saved by the old version
with open(ACCOUNTS, "w", encoding="utf-8") as f:
    json.dump(legacy, f)
out = run_program(login("100002", "5678") + ["8", "5"])
acc = read_accounts()
check("TC46", "Old plain-text PIN upgraded automatically", "accounts.json with \"pin\": \"5678\"",
      "PIN converted to a hash on start-up; login still works",
      "Login successful" in out and "pin" not in acc["100002"] and pin_is(acc["100002"], "5678")
      and any(e["action"] == "PINS_HASHED" for e in read_audit()),
      "Converted to pin_hash, login OK, PINS_HASHED recorded in audit log")

before = len(read_accounts())
out = run_program(["2", "No Consent", "1000", "1357", "1357", "N", "5"])
check("TC47", "Refuse Terms & Privacy Notice", "Valid details, answer N to consent",
      "Account not created", "TERMS & PRIVACY NOTICE" in out and "Account was not created" in out
      and len(read_accounts()) == before, "Notice shown; no account created")

check("TC48", "Consent recorded with new accounts", "Inspect accounts created in TC01/TC03",
      "Terms version and acceptance time saved",
      read_accounts()["100001"]["consent"]["terms_version"] == "1.0"
      and read_accounts()["100002"]["consent"]["accepted_at"] != "",
      "consent = {terms_version: 1.0, accepted_at: <creation time>}")

out = run_program(login("100001", "4321") + ["2", "60000"]
                  + ["4", "100002", "100", "Y"] * 3 + ["8", "3", "admin", "admin123", "7", "11", "5"])
check("TC49", "Suspicious activity report", "Deposit 60,000 and 3 quick transfers, then admin 7",
      "Large transaction and rapid transfers flagged",
      "SUSPICIOUS ACTIVITY REPORT" in out and "[HIGH] Large transaction - account 100001" in out
      and "[HIGH] Rapid transfers - account 100001" in out,
      "Both HIGH alerts listed for account 100001")

out = run_program(["3", "admin", "admin123", "8", "11", "5"])
check("TC50", "Financial statements", "Admin option 8",
      "Balance sheet balances (assets = liabilities + equity)",
      "BALANCE SHEET" in out and "Check: BALANCED" in out and "INCOME STATEMENT" in out
      and "CASH FLOW STATEMENT" in out, "All three statements shown; balance sheet BALANCED")

out = run_program(login("100002", "5678") + ["7", "8", "5"])
files = glob.glob(os.path.join(work_folder, "exports", "my_data_100002_*.json"))
exported = {}
if files:
    with open(files[0], encoding="utf-8") as f:
        exported = json.load(f)
check("TC51", "Download my data", "Customer 100002, option 7",
      "File with own data and history, no PIN",
      "Your data was saved to" in out and exported.get("name") == "Sara Khan"
      and len(exported.get("transactions", [])) > 0 and "pin" not in exported and "pin_hash" not in json.dumps(exported),
      "exports/my_data_100002_*.json created; PIN not included")

out = run_program(["3", "admin", "admin123", "10", "admin123", "short", "short",
                   "10", "admin123", "newpass99", "newpass99", "11",
                   "3", "admin", "admin123", "admin", "newpass99", "11", "5"])
with open(os.path.join(work_folder, "admin_config.json"), encoding="utf-8") as f:
    config_text = f.read()
check("TC52", "Change admin password", "Weak 'short', then 'newpass99'; log in again",
      "Weak password refused; new one works; old one rejected; stored hashed",
      "at least 8 characters" in out and "Administrator password changed" in out
      and out.count("Invalid username or password") == 1 and "newpass99" not in config_text
      and "admin123" not in config_text,
      "Rules enforced; old password rejected; new password works; config holds only a hash")

actions = [e["action"] for e in read_audit()]
check("TC53", "Audit log records security events", "Inspect audit_log.json",
      "Admin logins, failures, searches, unlocks, locks, exports and password changes logged",
      all(a in actions for a in ("ADMIN_LOGIN", "ADMIN_LOGIN_FAILED", "ADMIN_LOGIN_BLOCKED",
                                 "SEARCH_ACCOUNT", "UNLOCK_ACCOUNT", "ACCOUNT_LOCKED",
                                 "DATA_EXPORT", "ADMIN_PASSWORD_CHANGED", "ADMIN_LOGOUT")),
      str(len(actions)) + " entries covering all 9 event types")

out = run_program(["4", "5"])
check("TC54", "About & Ethics screen", "Main menu option 4",
      "Codes of conduct, privacy notice, limitations and licence shown",
      "ABOUT & ETHICS" in out and "[ACM 1.6] Respect privacy" in out and "PRIVACY NOTICE" in out
      and "KNOWN LIMITATIONS" in out and "MIT License" in out, "All sections shown")

# ---------------------------------------------------------------- summary
passed = sum(1 for r in results if r[5])
print()
print("Passed " + str(passed) + " of " + str(len(results)) + " tests")
shutil.rmtree(work_folder, ignore_errors=True)
