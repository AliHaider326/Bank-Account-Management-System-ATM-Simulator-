BANK ACCOUNT MANAGEMENT SYSTEM (ATM SIMULATOR) - SOURCE CODE
=============================================================

Run (from this folder):
    python main.py              graphical version (GUI)
    python main.py --console    original text (console) version

Files in this folder:
    main.py            bank rules, file handling, console screens; starts the GUI
    gui.py             the GUI screens (tkinter, built into Python)
    accounts.json      saved customer accounts (PINs stored only as salted hashes)
    transactions.json  saved transaction records (created automatically)
    admin_config.json  admin username + hashed password (created on first run)
    audit_log.json     audit trail of admin actions and security events
    exports/           files saved by "Download My Data"

Demo logins:
    Customer 100001 / PIN 1234  (Ali Ahmed)
    Customer 100002 / PIN 5678  (Sara Khan)
    Admin    admin  / admin123  (first-run demo password - change it in
                                 Admin > Change Admin Password)

Note: the PIN is hidden while you type it. This is normal.
Both versions use the same rules and the same JSON files.

To reset: close the program, delete BOTH JSON files, and run again.

See ../README.txt for full instructions and troubleshooting.
This is an educational simulation, not a real banking system.
