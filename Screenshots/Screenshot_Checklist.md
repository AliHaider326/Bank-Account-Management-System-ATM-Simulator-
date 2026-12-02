# Screenshot Checklist

## About the included screenshots

The 21 PNG images in this folder were made from the **real output of `main.py`**. They are not hand-made mock-ups. Here is how they were produced:

1. The program was run once for each screen in a temporary folder, with the inputs shown in the table below.
2. The text it printed was saved and drawn as a console-style image with a dark background and a caption bar.
3. Each typed input is shown after its prompt, the way a terminal shows it. PINs and passwords show **nothing**, because the real program hides them with `getpass`.

They are **renders of captured console text**, not photos of a window. If your instructor wants real window screenshots, capture them yourselves using the steps below. Use the same file names so the report stays in order.

## How to capture a real screenshot (Windows)

1. Open a terminal in `Source_Code` and run `python main.py`. Making the window larger and the font bigger helps readability.
2. Get the program to the screen you need, using the steps in the table.
3. Press **Win + Shift + S**, drag a box around the terminal output, and paste it into Paint (Ctrl + V).
4. Save it as PNG in this `Screenshots` folder with the file name from the table.

On macOS, use **Cmd + Shift + 4** instead.

> Tip: copy `accounts.json` and `transactions.json` somewhere safe before you start, and copy them back when you finish.

## Checklist

| ✔ | File | Shows | How to reach it |
|---|---|---|---|
| ☐ | 01_welcome_screen.png | Welcome screen | Start the program |
| ☐ | 02_account_creation.png | Successful account creation | 2 → `Ali Ahmed` → `25000` → PIN `1234` twice |
| ☐ | 03_account_creation_validation.png | Invalid inputs rejected | 2 → blank name → `Ali123` → `Hamza Ali` → `-500` → `abc` → `100` → `X` |
| ☐ | 04_login_and_dashboard.png | Successful login + customer dashboard | 1 → `100001` → `1234` |
| ☐ | 05_check_balance.png | Balance | Dashboard option 1 |
| ☐ | 06_deposit.png | Deposit receipt | Option 2 → `5000` |
| ☐ | 07_withdrawal.png | Withdrawal receipt | Option 3 → `3000` |
| ☐ | 08_daily_limit.png | Daily limit rejection | Option 3 → `23000` (after 3,000 already withdrawn today) |
| ☐ | 09_transfer.png | Transfer confirmation + receipt | Option 4 → `100002` → `2000` → `Y` |
| ☐ | 10_transfer_errors_and_cancel.png | Transfer to self / unknown account / cancelled | Option 4 → `100001`; option 4 → `999999`; option 4 → `100002` → `500` → `N` |
| ☐ | 11_mini_statement.png | Mini statement | Option 5 |
| ☐ | 12_change_pin.png | PIN change | Option 6 → `1234` → `4321` → `4321` |
| ☐ | 13_account_lock.png | Account lock | Main menu 1 → `100002` → three wrong PINs |
| ☐ | 14_locked_login_denied.png | Locked account cannot log in | Main menu 1 → `100002` |
| ☐ | 15_admin_login_dashboard.png | Admin login + dashboard | Main menu 3 → `admin`/`wrong` → `admin`/`admin123` |
| ☐ | 16_admin_view_and_search.png | View all accounts + search | Admin 1, then 2 → `100002` |
| ☐ | 17_admin_account_reports.png | Total accounts + total money | Admin 3, then 4 |
| ☐ | 18_admin_transaction_report.png | Transaction report | Admin 5 |
| ☐ | 19_admin_unlock.png | Admin unlock, then customer logs in | Admin 6 → `100002` → 7 → customer login `100002`/`5678` |
| ☐ | 20_invalid_menu_input.png | Invalid menu input handled | Main menu: `9`, `abc`, blank, then `4` |
| ☐ | 21_persistence_after_restart.png | Data kept after restart | Exit (4), run `python main.py` again, log in `100001`/`4321`, option 1 |

These steps follow the same order the included images were made in, starting from empty data. Starting from the shipped demo data, balances and transaction IDs will differ slightly. That is expected.
