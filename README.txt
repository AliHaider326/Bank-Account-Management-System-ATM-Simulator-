==========================================================================
   BANK ACCOUNT MANAGEMENT SYSTEM (ATM SIMULATOR)
   Professional Practices In IT (PPIT) - Semester Project
==========================================================================

Group Members : Syed Ali Haider Baqri (23K-0848), Syed Muhammad Rayyan (23K-0624),
                Muhammad Zohib (23K-0602)
Instructor    : Ali Fatmi

--------------------------------------------------------------------------
1. WHAT IS THIS PROJECT?
--------------------------------------------------------------------------
A Python program that works like a simple ATM. It has a graphical
interface (GUI - windows, buttons and forms) and the original console
(text-based) interface. Both use exactly the same bank rules and the
same data files.

Customers can open an account, log in with an account number and PIN,
deposit, withdraw, transfer money, view a mini statement and change
their PIN. An administrator can view accounts, see reports and unlock
locked accounts. All data is saved in JSON files, so nothing is lost
when the program closes.

--------------------------------------------------------------------------
2. FEATURES
--------------------------------------------------------------------------
Customer
  - Create an account (minimum opening deposit PKR 500, 4-digit PIN)
  - Login with account number + PIN (locked after 3 wrong PINs)
  - Check balance
  - Deposit money (with receipt)
  - Withdraw money (daily limit PKR 25,000, with receipt)
  - Transfer money to another account (fee PKR 20, needs confirmation)
  - Mini statement (last 5 transactions)
  - Change PIN

Administrator
  - View all accounts
  - Search an account
  - Total accounts report (total / active / locked)
  - Total money in bank
  - Transaction report (deposits, withdrawals, transfers, fees)
  - Unlock a locked customer account

GUI extras (graphical version)
  - Every box is checked while you type (red message = problem,
    green tick = OK), e.g. "Insufficient balance" before you press a button
  - Quick-amount buttons (1,000 / 5,000 ...) and a live summary showing
    the new balance, daily limit left, fee and total deduction
  - Recipient's name is shown as soon as a valid account number is typed
  - Confirmation window before a transfer, logout or unlock
  - Printable-style receipts with a "Copy Receipt" button
  - PIN attempts left shown as dots; locked accounts cannot press Log In
  - Mini statement table with "Full History" and double-click details
  - Admin tables: live search, status filter, click a column to sort,
    double-click for details, unlock directly from the list
  - Keyboard: Enter submits, Esc goes back, 1-4 on the welcome screen,
    Ctrl + menu number inside the dashboards
  - Automatic logout after 3 minutes without activity

Professional practice features (PPIT course topics)
  - PINs and the admin password stored only as SALTED HASHES (PBKDF2)
    - never as plain text. Old plain-text PINs are converted
    automatically the first time the program starts.        (Ch 13, 15)
  - Admin password kept out of the source code, in admin_config.json,
    and changeable from the admin dashboard.                  (Ch 13)
  - Audit log (audit_log.json): admin logins, failed logins, account
    views, unlocks, account locks, data exports, password changes.
    Entries are only ever added.                         (Codes, Ch 13)
  - Terms & Privacy Notice must be accepted to open an account; the
    terms version and time are saved with the account. (Ch 12, 14.8-9)
  - Suspicious Activity report: large transactions, rapid transfers,
    account-draining payments, locked accounts, failed PINs.  (Ch 15)
  - Financial Statements: balance sheet (checked to balance), income
    statement, cash flow statement, month by month.        (Ch 6, 7)
  - Download My Data: customers save everything held about them
    (without the PIN) to the exports folder.     (Data protection)
  - About & Ethics screen: ACM / IEEE / BCS code clauses mapped to
    features, privacy notice, terms, known limitations, licence.
                                                       (Ch 1, 2, 11)
  - Accessibility: "Larger text" and "High contrast" buttons in the
    status bar (remembered between runs).                     (Ch 10)
  - LICENSE file (MIT) and "as is / educational use" disclaimer.
                                                         (Ch 11, 12)

--------------------------------------------------------------------------
3. REQUIREMENTS
--------------------------------------------------------------------------
  - Python 3.8 or newer (tested with Python 3.13.7 on Windows 11)
  - No extra packages. Only Python's built-in modules are used
    (json, os, sys, math, getpass, hashlib, hmac, secrets, textwrap,
    datetime, time, tkinter).
    tkinter (for the GUI) is included with the normal Python installer
    for Windows and macOS. On some Linux systems install it with:
        sudo apt install python3-tk
    If tkinter is missing, the program starts the console version.
  - No internet connection and no database server needed.

--------------------------------------------------------------------------
4. HOW TO INSTALL PYTHON
--------------------------------------------------------------------------
  1. Go to https://www.python.org/downloads/ and download Python 3.
  2. Run the installer. On Windows, TICK the box
     "Add python.exe to PATH" before clicking Install.
  3. Open a new terminal (Command Prompt / PowerShell) and type:
         python --version
     You should see something like "Python 3.13.7".
     (On macOS/Linux use "python3" instead of "python".)

--------------------------------------------------------------------------
5. HOW TO RUN THE PROGRAM
--------------------------------------------------------------------------
  1. Open a terminal in the "Source_Code" folder.
     (In VS Code: right-click the Source_Code folder >
      "Open in Integrated Terminal".)
  2. Type:
         python main.py              (opens the GUI window)
         python main.py --console    (the original text version)

  You can also run it from the main project folder with:
         python Source_Code/main.py
  (the program always finds its data files next to main.py).

  Both versions read and write the same accounts.json and
  transactions.json, so an account created in one works in the other.

--------------------------------------------------------------------------
6. WHERE THE DATA IS STORED
--------------------------------------------------------------------------
  Source_Code/accounts.json      - all customer accounts (PINs only as hashes)
  Source_Code/transactions.json  - every transaction record
  Source_Code/admin_config.json  - admin username + HASHED password
                                   (created on the first run)
  Source_Code/audit_log.json     - audit trail of security events
  Source_Code/display_settings.json - Larger text / High contrast choice
  Source_Code/exports/           - files saved by "Download My Data"

  Both files are plain text and can be opened in any editor to see the
  data. They are updated immediately after every change.

--------------------------------------------------------------------------
7. DEFAULT ADMIN CREDENTIALS (DEMO ONLY)
--------------------------------------------------------------------------
  Username: admin
  Password: admin123

  These are the FIRST-RUN demo credentials. On the first run they are
  saved to admin_config.json as a salted hash (never as plain text).
  Change the password with "Change Admin Password" (admin menu 10):
  at least 8 characters with a letter and a digit. If you forget it,
  delete admin_config.json and the demo password works again.

--------------------------------------------------------------------------
8. DEMO ACCOUNTS (already included)
--------------------------------------------------------------------------
  Account 100001  Ali Ahmed   PIN 1234   Balance PKR 25,000.00
  Account 100002  Sara Khan   PIN 5678   Balance PKR 10,000.00

  These names are made up for the demo. The PINs are stored only as
  salted hashes, so they cannot be read from accounts.json.

--------------------------------------------------------------------------
9. HOW TO CREATE A CUSTOMER ACCOUNT
--------------------------------------------------------------------------
  1. At the welcome screen click "Create New Account" (or press 2).
  2. Enter your full name (letters and spaces only).
  3. Enter an opening deposit of at least 500.
  4. Choose a 4-digit PIN and type it again to confirm.
  5. Tick "I agree to the Terms & Privacy Notice" ("Read it" shows the
     full text). The console version asks Y/N.
  6. Click "Create Account".
  7. WRITE DOWN the account number that is shown (e.g. 100003), or
     click "Copy Account Number". "Log In Now" opens the login screen
     with the number already filled in.

--------------------------------------------------------------------------
10. HOW TO LOG IN AND USE THE APPLICATION
--------------------------------------------------------------------------
  GUI version
  1. At the welcome screen click "Customer Login" (or press 1).
  2. Enter your 6-digit account number and your 4-digit PIN, then
     click "Log In" or press Enter. Tick "Show PIN" to see the digits.
  3. Use the menu on the left (Check Balance, Deposit, Withdraw,
     Transfer, Mini Statement, Change PIN, Download My Data).
     Click "Logout" when done.
  4. Amounts can be typed like 1500, 1500.50 or 1,500, or picked with
     the quick-amount buttons. The summary box shows the result before
     you confirm. Click "Clear" to start again.
  5. Click "Exit" (or close the window) to quit.

  Console version (python main.py --console)
  1. At the welcome screen choose 1 (Customer Login).
  2. Enter your 6-digit account number, then your 4-digit PIN.
     NOTE: in a real terminal the PIN is HIDDEN while you type - this
     is normal. Just type the 4 digits and press Enter.
  3. Use the Customer Dashboard menu (1-8). Type 8 to log out.
  4. Amounts can be typed like 1500, 1500.50 or 1,500.
     Type X at an amount prompt to cancel.
  5. Choose 5 at the welcome screen to exit (4 = About & Ethics).

  Administrator: choose "Administrator Login" (3) at the welcome screen
  and use the demo credentials above. The admin menu has 1-10, and
  11 exits the admin dashboard.

  Accessibility (GUI): click "A+ Larger text" or "High contrast" at the
  bottom-right of the window at any time.

--------------------------------------------------------------------------
11. HOW TO RESET THE DEMO DATA SAFELY
--------------------------------------------------------------------------
  Option A (start completely empty):
    1. Close the program.
    2. Delete BOTH Source_Code/accounts.json and
       Source_Code/transactions.json. (You may also delete
       audit_log.json, admin_config.json and the exports folder.)
    3. Run the program again - it creates fresh empty files.

  Option B (keep a copy first):
    Copy the two JSON files to another folder before deleting them,
    so you can copy them back later.

  Always delete/replace BOTH files together, otherwise account and
  transaction data will not match.

  Option C (empty files by hand):
    Replace the contents of accounts.json with  {}
    and the contents of transactions.json with  []

--------------------------------------------------------------------------
12. TROUBLESHOOTING
--------------------------------------------------------------------------
  "python is not recognized..."
      Python is not on PATH. Re-install and tick "Add python.exe to
      PATH", or try "py main.py" on Windows.

  "can't open file 'main.py'"
      The terminal is in the wrong folder. Use "cd Source_Code" first,
      or run "python Source_Code/main.py".

  Nothing appears when I type my PIN
      This is on purpose - the PIN is hidden. Type it and press Enter.
      (In the GUI, dots are shown; tick "Show PIN" to see the digits.)

  "No module named tkinter" / the GUI window does not open
      tkinter is not installed (some Linux systems). Install it
      (sudo apt install python3-tk) or use: python main.py --console

  I forgot the admin password
      Close the program and delete Source_Code/admin_config.json.
      The first-run demo password (admin123) works again.

  I was sent back to the welcome screen
      The GUI logs you out after 3 minutes without activity, to keep
      the account safe. Log in again.

  "[ERROR] accounts.json is damaged (invalid JSON)"
      The file was edited by hand and is broken. The program stops on
      purpose so it does not overwrite your data. Fix the file, restore
      a copy, or reset the data (section 11).

  "This account is LOCKED"
      Three wrong PINs were entered. Log in as admin and use
      "Unlock Account" (option 6).

  "You have reached today's withdrawal limit"
      Each account may withdraw up to PKR 25,000 per day. Try tomorrow,
      or use another account for the demo.

--------------------------------------------------------------------------
13. PROJECT FOLDER CONTENTS
--------------------------------------------------------------------------
  Source_Code/       main.py  (bank rules + console version + starts the GUI)
                     gui.py   (the graphical screens)
                     accounts.json, transactions.json, README.txt
  Screenshots/       console screenshots + Screenshot_Checklist.md
  Testing/           Test_Cases.md, run_tests.py (console tests) and
                     run_gui_tests.py (GUI tests)
  Project_Report.pdf the project report
  README.txt         this file
  requirements.txt   (no external packages needed)
  LICENSE            MIT licence, educational-use notice, third-party note

  Optional - run the automated tests (does NOT touch your data):
      python Testing/run_tests.py        (console version, 54 tests)
      python Testing/run_gui_tests.py    (GUI version, 38 tests -
                                          a window opens for a moment)

 
