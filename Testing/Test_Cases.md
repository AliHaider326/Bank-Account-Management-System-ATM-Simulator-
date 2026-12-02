# Test Cases – Bank Account Management System (ATM Simulator)

## How the tests were run

| Item | Detail |
|---|---|
| Date executed | 2026-11-30 |
| Environment | Windows 11, Python 3.13.7 |
| Program tested | `Source_Code/main.py` (console: `main.py --console`) and `Source_Code/gui.py` (GUI) |
| Method | `python Testing/run_tests.py` (console) and `python Testing/run_gui_tests.py` (GUI) |
| Result | **54 of 54 console tests passed**, **38 of 38 GUI tests passed** (re-run 2026-12-03 after adding the professional-practice features) |

**Note on menu numbers:** the console menus gained new options, so the inputs below use the
new numbers: main menu `4` = About & Ethics and `5` = Exit; customer `7` = Download My Data and
`8` = Logout; admin `7`–`10` = new reports/settings and `11` = Exit. Opening an account now also
asks `Y` to the Terms & Privacy Notice. PIN checks compare against the stored salted hash.

**How the test script works:** `run_tests.py` copies `main.py` into a temporary folder. Your real `accounts.json` and `transactions.json` are never touched. The script then starts the program and types the inputs listed below for it, one line at a time, just as a person would at the keyboard. After each run it checks two things:

- the text the program printed
- the contents of the saved JSON files

Every program run is a fresh start, so the tests also confirm that data survives a restart.

The tests run in order and build on each other. For example, TC09 deposits into the account created in TC01. The balances in the "Actual Result" column follow from that order.

**Bugs found during testing and fixed:**

1. **TC44 – partial save.** When `accounts.json` could not be saved, `transactions.json` was still written. The file then held a deposit the program had just cancelled. Fix: `save_data()` now stops as soon as the first file fails to save. The test was re-run and passes.
2. **Test-script bugs in TC21, TC22 and TC29.** These were mistakes in the checks, not the program. The checks were corrected and re-run.

> To repeat the tests yourselves, open a terminal in the `Bank_Account_Management_System` folder and run `python Testing/run_tests.py`.
> It is also good practice to repeat the main cases **by hand** before the viva, using the "Manual check" column at the end.

---

## Required test cases (TC01 – TC29)

| Test ID | Feature | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC01 | Create valid account | Name `ali ahmed`, deposit `5000`, PIN `1234` twice | Account created successfully | Account 100001 "Ali Ahmed" created with PKR 5,000.00; name auto-capitalised | PASS |
| TC02 | Create account with empty name | Name `` (blank) and `   ` (spaces) | Rejected | "Name cannot be empty." shown both times; no account created | PASS |
| TC03 | Create account with invalid PIN | PINs `12a4`, `123`, `12345`, then `5678` | Invalid PINs rejected | "PIN must be exactly 4 digits" shown 3 times; account 100002 then created with 5678 | PASS |
| TC04 | Create account with negative deposit | Deposit `-500` | Rejected | "Amount cannot be negative." shown; no account created | PASS |
| TC05 | Login using correct PIN | `100001` / `1234` | Login successful | "Login successful. Welcome, Ali Ahmed!" and dashboard shown | PASS |
| TC06 | Login using incorrect PIN | `100001` / `9999`, then `1234` | Failed attempt recorded | "Incorrect PIN. Attempts remaining: 2" shown; correct PIN then logs in and resets counter to 0 | PASS |
| TC07 | Three incorrect PIN attempts | `100003` / `0000`, `0001`, `0002` | Account locked | Lock message shown; `is_locked: true` saved in accounts.json | PASS |
| TC08 | Login to locked account | `100003` (locked) / correct PIN | Login denied | "This account is LOCKED" shown before the PIN is even asked | PASS |
| TC09 | Deposit valid amount | Deposit `2000` (balance 5,000) | Balance increases | Receipt shown; balance 5,000 → 7,000 | PASS |
| TC10 | Deposit negative amount | `-100`, then `0` | Rejected | Both rejected with messages; balance still 7,000 | PASS |
| TC11 | Deposit letters instead of amount | `abc`, `nan`, `inf`, `10.555` | Rejected | All four rejected with clear messages; balance unchanged | PASS |
| TC12 | Withdraw valid amount | Withdraw `1000` (balance 7,000) | Balance decreases | Receipt shown; balance 7,000 → 6,000 | PASS |
| TC13 | Withdraw more than balance | Withdraw `6500` (balance 6,000) | Rejected | "Insufficient balance" shown; balance unchanged | PASS |
| TC14 | Exceed daily withdrawal limit | After 50,000 deposit and 1,000 already withdrawn today: `24500`, then `24000`, then try again | Rejected when over limit | 24,500 rejected ("at most PKR 24,000.00 more today"); 24,000 accepted; third attempt blocked ("reached today's withdrawal limit"); balance 32,000 | PASS |
| TC15 | Transfer to valid account | 100001 → `100002`, `2000`, confirm `maybe` then `Y` | Both balances update correctly | Sender 32,000 → 29,980 (2,000 + 20 fee); recipient 3,000 → 5,000; 3 linked records (SENT, FEE, RECEIVED); "maybe" re-asked | PASS |
| TC16 | Transfer to nonexistent account | Recipient `999999` | Rejected | "No account found with number 999999." | PASS |
| TC17 | Transfer to own account | Recipient `100001` (self) | Rejected | "You cannot transfer money to your own account." | PASS |
| TC18 | Cancel transfer confirmation | `100002`, `1000`, answer `N` | No balance changes | "Transfer cancelled"; balances still 29,980 / 5,000; no transaction records added | PASS |
| TC19 | Change PIN successfully | `1234` → `4321`, confirm `4321`; log in again | New PIN works | PIN changed; login with 4321 succeeds; old PIN 1234 rejected | PASS |
| TC20 | Change PIN with incorrect current PIN | Current PIN `0000` | Rejected | "Current PIN is incorrect. PIN was not changed." | PASS |
| TC21 | View mini statement | Option 5 for 100001 (8 transactions exist) | Last five transactions displayed | Exactly 5 entries shown, newest first (TRANSFER_FEE at top) | PASS |
| TC22 | Administrator login | `admin`/`wrong`, then `admin`/`admin123` | Admin dashboard opens | Wrong password rejected; correct credentials open ADMIN DASHBOARD | PASS |
| TC23 | Search nonexistent account | Search `555555`, then `100002` | Appropriate message displayed | "No account found…" for 555555; 100002 details shown (name, balance, status, created date, transaction count) with no PIN | PASS |
| TC24 | Unlock locked account | Unlock `100001` (active), then `100003` (locked); customer logs in | Account unlocked | "already ACTIVE" for 100001; 100003 unlocked, failed attempts reset to 0; customer login succeeds | PASS |
| TC25 | Restart program | New program run, log in 100002, check balance | Previous data remains | Balance PKR 5,000.00 still there (same as saved file) | PASS |
| TC26 | Invalid menu input | `9`, `abc`, `` at main menu; `8` at dashboard | Program continues safely | Error message each time; program kept running and exited normally | PASS |
| TC27 | Admin total accounts report | Option 3 | Correct totals | Total 3 / Active 2 / Locked 1 (matches file) | PASS |
| TC28 | Admin total bank balance | Option 4 | Correct total | PKR 35,980.00 (29,980 + 5,000 + 1,000) | PASS |
| TC29 | Admin transaction report | Option 5 | Correct transaction summary | 10 records; deposits 2 / PKR 52,000; withdrawals 2 / PKR 25,000; transfers 1 / PKR 2,000; fees PKR 20 | PASS |

## Additional test cases (TC30 – TC44)

| Test ID | Feature | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC30 | First run without data files | Start with no JSON files, choose 4 | Files created with empty data | `accounts.json = {}` and `transactions.json = []` created; exited normally | PASS |
| TC31 | Name with digits/symbols | `Ali123`, `Ali@Khan` | Rejected | "Name may only contain letters and spaces" shown for both | PASS |
| TC32 | Deposit below minimum on creation | `100`, then `abc` | Rejected (minimum PKR 500) | Minimum-deposit message and "not a number" message shown | PASS |
| TC33 | PIN confirmation mismatch on creation | `1111` / `2222`, then `1111` / `1111` | Mismatch rejected | "The two PINs do not match"; then account 100003 created | PASS |
| TC34 | Failed attempts are saved | Wrong PIN `9999`, badly formatted `abcd`, then quit | Counter = 1 saved; bad format not counted | `failed_attempts: 1` in accounts.json | PASS |
| TC35 | Bad / unknown account number at login | `999999`, `12ab` | Rejected | "No account found…" and "Account numbers have 6 digits" | PASS |
| TC36 | Transfer more than balance incl. fee | Balance 5,000; transfer `4990` | Rejected | "Insufficient balance. Amount + fee = PKR 5,010.00…"; balance unchanged | PASS |
| TC37 | Change PIN rule checks | new = old; `12a4`; confirm mismatch | All rejected | All three rejected with messages; PIN unchanged | PASS |
| TC38 | Admin login fails 3 times | 3 wrong username/password pairs | Back to main menu | "Too many failed attempts"; dashboard not opened | PASS |
| TC39 | Admin view all accounts | Option 1 | Table, no PINs | 3 accounts with balance and ACTIVE/LOCKED status; no PIN shown | PASS |
| TC40 | Transaction IDs unique after restarts | All records after ~35 separate runs | Sequential, no duplicates | TXN-00001 … TXN-00010 with no gaps or duplicates | PASS |
| TC41 | Input ends suddenly (like Ctrl+C) | Input stops at the PIN prompt | Polite exit, no crash | "Program closed. All completed transactions were already saved." No error traceback | PASS |
| TC42 | Malformed accounts.json | File cut off half-way | Clear error; file not overwritten | "damaged (invalid JSON)" and "cannot start" shown; file left exactly as it was | PASS |
| TC43 | Empty data files | Both files empty | Starts with empty data | Program started normally and exited | PASS |
| TC44 | Saving fails during deposit | accounts.json made read-only; deposit `1000` | Deposit cancelled, nothing changed | "Deposit could not be saved, so it was cancelled"; balance unchanged on screen and in both files | PASS |

---

## Professional-practice features (console, `run_tests.py`)

| Test ID | Feature | Input | Expected | Actual result | Pass/Fail |
|---|---|---|---|---|---|
| TC45 | PINs stored as salted hashes | Inspect accounts.json | No plain-text `pin`; PBKDF2 hash that verifies | No `pin` field; every account has a salted hash | PASS |
| TC46 | Old plain-text PIN upgraded | accounts.json with `"pin": "5678"` | Converted on start-up; login works | Converted; login OK; `PINS_HASHED` in audit log | PASS |
| TC47 | Refuse Terms & Privacy Notice | Valid details, answer `N` | Account not created | Notice shown; no account created | PASS |
| TC48 | Consent recorded | Accounts from TC01/TC03 | Terms version + time saved | `consent` stored with version 1.0 | PASS |
| TC49 | Suspicious activity report | Deposit 60,000 + 3 quick transfers, admin `7` | Large transaction and rapid transfers flagged | Both HIGH alerts listed | PASS |
| TC50 | Financial statements | Admin `8` | Balance sheet balances | BALANCED; income and cash flow shown | PASS |
| TC51 | Download my data | Customer `7` | JSON file with own data, no PIN | `exports/my_data_100002_*.json`, no PIN | PASS |
| TC52 | Change admin password | `short` then `newpass99`; log in again | Weak refused; new works; old rejected; hashed | As expected; config holds only a hash | PASS |
| TC53 | Audit log | Inspect audit_log.json | 9 event types recorded | All 9 types present | PASS |
| TC54 | About & Ethics | Main menu `4` | Codes, privacy notice, limitations, licence | All sections shown | PASS |

---

## GUI tests (`run_gui_tests.py`)

The GUI and the console version call the **same** rule functions in `main.py`
(for example `check_withdrawal`, `apply_transfer`, `try_customer_pin`), so every
console test above also describes how the GUI behaves. `run_gui_tests.py`
additionally opens the real window on a temporary copy of the data, fills in the
boxes and presses the buttons in code, answers confirmation windows
automatically, and checks both the screen and the saved JSON files.

| Test ID | What is checked | Expected | Pass/Fail |
|---|---|---|---|
| GUI01 | Typing an invalid name, deposit and PIN on Create Account | Red messages appear while typing | PASS |
| GUI02 | Create account `zara   malik`, deposit `1,500`, PIN 4321 | Account created as "Zara Malik" with PKR 1,500.00 | PASS |
| GUI03 | Wrong PIN on login | "Incorrect PIN. Attempts remaining: 2" | PASS |
| GUI04 | Badly typed PIN (`12`) | "This try was not counted"; counter unchanged | PASS |
| GUI05 | Correct PIN | Dashboard opens; failed attempts reset to 0 | PASS |
| GUI06 | Deposit preview for `2,000` | Summary shows the new balance before confirming | PASS |
| GUI07 | Deposit 2,000 | Balance saved; balance in the top bar updates | PASS |
| GUI08 | Withdraw more than the balance | "Insufficient balance" shown while typing | PASS |
| GUI09 | Withdraw 1,000 | Balance decreases and is saved | PASS |
| GUI10 | Transfer to own account | Refused | PASS |
| GUI11 | Type recipient 100002 | Recipient name "Sara Khan" appears | PASS |
| GUI12 | Transfer amount + fee above balance | Refused | PASS |
| GUI13 | Transfer, then click Cancel in the confirmation window | No balance changes | PASS |
| GUI14 | Transfer 500 and confirm | Sender −520, recipient +500 | PASS |
| GUI15 | Mini statement | Last 5 transactions listed | PASS |
| GUI16 | Change PIN with wrong current PIN | Refused | PASS |
| GUI17 | Change PIN 4321 → 2468 | PIN changed | PASS |
| GUI18 | Logout (confirm) | Back to the welcome screen | PASS |
| GUI19 | Three wrong PINs | Account locked; Log In button disabled | PASS |
| GUI20 | Admin login with wrong password | "Attempts remaining: 2" | PASS |
| GUI21 | Admin login admin / admin123 | Admin dashboard opens | PASS |
| GUI22 | Search "sara" on All Accounts | Table filtered to 100002 | PASS |
| GUI23 | Search Account page for 100002 | Details shown | PASS |
| GUI24 | Open Total Accounts, Total Money, Transaction Report pages | Open without errors | PASS |
| GUI25 | Unlock an active account | "already ACTIVE. Nothing to unlock." | PASS |
| GUI26 | Unlock locked account 100002 | Unlocked; failed attempts reset to 0 | PASS |
| GUI27 | No activity for the idle time | Logged out automatically | PASS |
| GUI28 | Saved files after all GUI actions | Balances, PIN and unlock saved; no duplicate IDs | PASS |
| GUI29 | Create account without ticking the consent box | Account not opened; message shown | PASS |
| GUI30 | Download My Data | File saved to exports; no PIN hash inside | PASS |
| GUI31 | Suspicious Activity page with a locked account | "Account locked" alert listed | PASS |
| GUI32 | Financial Statements page | Balance sheet balances | PASS |
| GUI33 | Audit Log page | Admin logins, failures, locks and record views listed | PASS |
| GUI34 | Change Admin Password | Weak password refused; strong one works; old one rejected | PASS |
| GUI35 | About & Ethics screen | Every code-of-conduct mapping shown | PASS |
| GUI36 | Larger text | All fonts enlarge; choice saved | PASS |
| GUI37 | High contrast | Black-on-white colours applied | PASS |
| GUI38 | Turn both settings off | Normal fonts and colours restored | PASS |

---

## Manual check (fill in by hand before submission / viva)

Repeat these by hand in a real terminal. Fill in "Actual result" only after you have done each one yourselves.

| Test ID | What to do | Expected | Actual result (by hand) | Pass/Fail |
|---|---|---|---|---|
| M01 | Log in as 100001 / 1234 | Dashboard opens; PIN is **not** visible while typing | | |
| M02 | Deposit 5000, then check balance | Balance increased by 5,000 | | |
| M03 | Transfer 1000 to 100002 | Sender −1,020, recipient +1,000 | | |
| M04 | Enter 3 wrong PINs for 100002 | Account locked | | |
| M05 | Admin (admin / admin123) → Unlock 100002 | Customer can log in again | | |
| M06 | Close the program, start it again, check balance | Same balance as before closing | | |
| M07 | GUI: on Transfer, type 100002 and 500 | Recipient name and total deduction appear before confirming | | |
| M08 | GUI: leave a dashboard open for 3 minutes | Logged out automatically | | |
| M09 | Create an account in the GUI, then log in with `python main.py --console` | Same account works in both versions | | |
| M10 | Open accounts.json in Notepad | No PIN can be read (only `pin_hash` values) | | |
| M11 | Admin: unlock an account, then open Audit Log | The unlock appears with date and time | | |
| M12 | Click "A+ Larger text" and "High contrast" | Whole program becomes larger / higher contrast | | |
