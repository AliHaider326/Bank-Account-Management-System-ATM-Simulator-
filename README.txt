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
A console (text-based) Python program that works like a simple ATM.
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

--------------------------------------------------------------------------
3. REQUIREMENTS
--------------------------------------------------------------------------
  - Python 3.8 or newer (tested with Python 3.13.7 on Windows 11)
  - No extra packages. Only Python's built-in modules are used
    (json, os, sys, math, getpass, datetime).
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
         python main.py

  You can also run it from the main project folder with:
         python Source_Code/main.py
  (the program always finds its data files next to main.py).

--------------------------------------------------------------------------
6. WHERE THE DATA IS STORED
--------------------------------------------------------------------------
  Source_Code/accounts.json      - all customer accounts
  Source_Code/transactions.json  - every transaction record

  Both files are plain text and can be opened in any editor to see the
  data. They are updated immediately after every change.

--------------------------------------------------------------------------
7. DEFAULT ADMIN CREDENTIALS (DEMO ONLY)
--------------------------------------------------------------------------
  Username: admin
  Password: admin123

  These are DEMONSTRATION credentials written directly in the code.
  They must NEVER be used for a real system.

--------------------------------------------------------------------------
8. DEMO ACCOUNTS (already included)
--------------------------------------------------------------------------
  Account 100001  Ali Ahmed   PIN 1234   Balance PKR 25,000.00
  Account 100002  Sara Khan   PIN 5678   Balance PKR 10,000.00

  These names are made up for the demo.

--------------------------------------------------------------------------
9. HOW TO CREATE A CUSTOMER ACCOUNT
--------------------------------------------------------------------------
  1. At the welcome screen choose 2 (Create New Account).
  2. Enter your full name (letters and spaces only).
  3. Enter an opening deposit of at least 500.
  4. Choose a 4-digit PIN and type it again to confirm.
  5. WRITE DOWN the account number that is shown (e.g. 100003).

--------------------------------------------------------------------------
10. HOW TO LOG IN AND USE THE APPLICATION
--------------------------------------------------------------------------
  1. At the welcome screen choose 1 (Customer Login).
  2. Enter your 6-digit account number, then your 4-digit PIN.
     NOTE: in a real terminal the PIN is HIDDEN while you type - this
     is normal. Just type the 4 digits and press Enter.
  3. Use the Customer Dashboard menu (1-7). Type 7 to log out.
  4. Amounts can be typed like 1500, 1500.50 or 1,500.
     Type X at an amount prompt to cancel.
  5. Choose 4 at the welcome screen to exit.

  Administrator: choose 3 at the welcome screen and use the demo
  credentials above.

--------------------------------------------------------------------------
11. HOW TO RESET THE DEMO DATA SAFELY
--------------------------------------------------------------------------
  Option A (start completely empty):
    1. Close the program.
    2. Delete BOTH Source_Code/accounts.json and
       Source_Code/transactions.json.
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

  "[ERROR] accounts.json is damaged (invalid JSON)"
      The file was edited by hand and is broken. The program stops on
      purpose so it does not overwrite your data. Fix the file, restore
      a copy, or reset the data (section 11).

  "This account is LOCKED"
      Three wrong PINs were entered. Log in as admin and use
      option 6 (Unlock Customer Account).

  "You have reached today's withdrawal limit"
      Each account may withdraw up to PKR 25,000 per day. Try tomorrow,
      or use another account for the demo.

--------------------------------------------------------------------------
13. PROJECT FOLDER CONTENTS
--------------------------------------------------------------------------
  Source_Code/       main.py, accounts.json, transactions.json, README.txt
  Screenshots/       console screenshots + Screenshot_Checklist.md
  Testing/           Test_Cases.md and run_tests.py (automated tests)
  Project_Report.pdf the project report
  README.txt         this file
  requirements.txt   (no external packages needed)

  Optional - run the automated tests (does NOT touch your data):
      python Testing/run_tests.py

 
