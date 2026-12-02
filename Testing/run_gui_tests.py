"""
Automated tests for the GUI version of the ATM Simulator (optional).

How it works:
  1. main.py, gui.py and the demo data are copied into a temporary folder,
     so the real accounts.json / transactions.json are NEVER touched.
  2. The GUI window is opened and each screen is "used" by the script:
     it types into the boxes and presses the buttons in code.
  3. Dialog windows (e.g. "Confirm transfer") are answered automatically.
  4. Every result is checked on screen AND in the saved JSON files.

A screen is needed (the window appears for a few seconds).
Run it from the project folder with:
    python Testing/run_gui_tests.py
"""

import json
import os
import shutil
import sys
import tempfile

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Source_Code")
work_folder = tempfile.mkdtemp(prefix="atm_gui_test_")
for file_name in ("main.py", "gui.py"):
    shutil.copy(os.path.join(SOURCE, file_name), work_folder)
sys.path.insert(0, work_folder)

import main as bank   # noqa: E402  (imported from the temporary copy)
import gui            # noqa: E402

# Start with two known demo accounts.
accounts, transactions = {}, []
bank.open_account(accounts, transactions, "Ali Ahmed", 25000.0, "1234", True)
bank.open_account(accounts, transactions, "Sara Khan", 10000.0, "5678", True)

app = gui.BankApp(accounts, transactions)
results = []
answers = []          # what to click in the next dialog windows (True = confirm)


def check(test_id, description, passed):
    results.append(passed)
    print(("PASS" if passed else "FAIL") + "  " + test_id + "  " + description)


def answer_dialogs(title, heading, message="", rows=None, buttons=None, accent=None,
                   long_text=None):
    """Replaces the real dialog: returns the next prepared answer instead of waiting."""
    return answers.pop(0) if answers else None


app.show_dialog = answer_dialogs
app.update()


def load_settings():
    with open(gui.SETTINGS_FILE, encoding="utf-8") as file:
        return json.load(file)


def message(field):
    return field.message.cget("text")


# ---------------------------------------------------------------- create account
app.show_screen(gui.CreateAccountScreen)
s = app.screen
s.name.set("Ali123")
s.deposit.set("100")
s.pin.set("12")
check("GUI01", "Live checks show errors while typing",
      "only contain letters" in message(s.name) and "minimum opening deposit" in message(s.deposit)
      and "exactly 4 digits" in message(s.pin))
s.name.set("zara   malik")
s.deposit.set("1,500")
s.pin.set("4321")
s.confirm.set("4321")
s.submit()
check("GUI29", "Account is not opened without agreeing to the Terms & Privacy Notice",
      isinstance(app.screen, gui.CreateAccountScreen) and "100003" not in accounts
      and "must agree" in s.banner.label.cget("text"))
answers.append(True)            # "I Agree" in the notice window ticks the box
s.show_notice()
s.submit()
check("GUI02", "Valid account is created and shown", isinstance(app.screen, gui.AccountCreatedScreen)
      and accounts["100003"]["name"] == "Zara Malik" and accounts["100003"]["balance"] == 1500)

# ---------------------------------------------------------------- login
app.show_screen(gui.CustomerLoginScreen, "100003")
s = app.screen
s.pin.set("1111")
s.submit()
check("GUI03", "Wrong PIN shows attempts remaining", "Attempts remaining: 2" in message(s.pin))
s.pin.set("12")
s.submit()
check("GUI04", "Badly typed PIN is not counted", "not counted" in message(s.pin)
      and accounts["100003"]["failed_attempts"] == 1)
s.pin.set("4321")
s.submit()
check("GUI05", "Correct PIN opens the dashboard and resets attempts",
      isinstance(app.screen, gui.CustomerDashboard) and accounts["100003"]["failed_attempts"] == 0)
dash = app.screen

# ---------------------------------------------------------------- deposit
dash.open_page(1)
p = dash.page
p.field.set("2,000")
check("GUI06", "Deposit preview shows the new balance",
      p.summary["New Balance"].cget("text") == "PKR 3,500.00")
p.submit()
check("GUI07", "Deposit is saved and the header balance updates",
      accounts["100003"]["balance"] == 3500 and dash.balance_label.cget("text") == "PKR 3,500.00")

# ---------------------------------------------------------------- withdraw
dash.open_page(2)
p = dash.page
p.field.set("5000")
check("GUI08", "Withdrawing more than the balance is refused", "Insufficient balance" in message(p.field))
p.field.set("1000")
p.submit()
check("GUI09", "Valid withdrawal is saved", accounts["100003"]["balance"] == 2500)

# ---------------------------------------------------------------- transfer
dash.open_page(3)
p = dash.page
p.recipient.set("100003")
check("GUI10", "Transfer to own account is refused", "own account" in message(p.recipient))
p.recipient.set("100002")
check("GUI11", "Recipient name appears", "Sara Khan" in message(p.recipient))
p.amount.set("2490")
check("GUI12", "Amount + fee above balance is refused", "Insufficient balance" in message(p.amount))
p.amount.set("500")
answers.append(False)
p.review()
check("GUI13", "Cancelled transfer moves no money", accounts["100003"]["balance"] == 2500
      and accounts["100002"]["balance"] == 10000)
answers.append(True)
p.review()
check("GUI14", "Confirmed transfer moves amount + fee", accounts["100003"]["balance"] == 1980
      and accounts["100002"]["balance"] == 10500)

# ---------------------------------------------------------------- statement and PIN
dash.open_page(4)
check("GUI15", "Mini statement lists the last 5", len(dash.page.tree.get_children()) == 5)
dash.open_page(5)
p = dash.page
p.current.set("0000")
p.submit()
check("GUI16", "Wrong current PIN is refused", "incorrect" in message(p.current))
p.current.set("4321")
p.new.set("2468")
p.confirm.set("2468")
p.submit()
check("GUI17", "PIN is changed (stored as a hash)", bank.pin_matches(accounts["100003"], "2468")
      and "pin" not in accounts["100003"])
dash.open_page(6)
dash.page.download()
exports = os.listdir(bank.EXPORT_FOLDER) if os.path.isdir(bank.EXPORT_FOLDER) else []
check("GUI30", "Download My Data saves the customer's data without the PIN",
      len(exports) == 1 and "pin_hash" not in open(os.path.join(bank.EXPORT_FOLDER, exports[0]),
                                                  encoding="utf-8").read())
answers.append(True)
dash.logout()
check("GUI18", "Logout returns to the welcome screen", isinstance(app.screen, gui.WelcomeScreen))

# ---------------------------------------------------------------- locking
app.show_screen(gui.CustomerLoginScreen, "100002")
s = app.screen
for pin in ("0000", "0001", "0002"):
    s.pin.set(pin)
    s.submit()
check("GUI19", "Three wrong PINs lock the account", accounts["100002"]["is_locked"]
      and not s.login_button.enabled)

# ---------------------------------------------------------------- administrator
app.show_screen(gui.AdminLoginScreen)
s = app.screen
s.username.set("admin")
s.password.set("wrong")
s.submit()
check("GUI20", "Wrong admin password is refused", "Attempts remaining: 2" in s.banner.label.cget("text"))
s.password.set("admin123")
s.submit()
check("GUI21", "Admin dashboard opens", isinstance(app.screen, gui.AdminDashboard))
dash = app.screen
dash.page.search.set("sara")
check("GUI22", "Account search filters the table", dash.page.tree.get_children() == ("100002",))
dash.open_page(1, account_number="100002")
check("GUI23", "Search page shows account details", "Account found" in message(dash.page.field))
for index in (2, 3, 4):
    dash.open_page(index)
check("GUI24", "Report pages open without errors", True)
dash.open_page(6)
rules = [dash.page.tree.set(item, "rule") for item in dash.page.tree.get_children()]
check("GUI31", "Suspicious activity report flags the locked account", "Account locked" in rules)
dash.open_page(7)
check("GUI32", "Financial statements: balance sheet balances", dash.page.balanced)
dash.open_page(8)
logged = [dash.page.tree.set(item, "action") for item in dash.page.tree.get_children()]
check("GUI33", "Audit log shows admin logins, failures and account locks",
      "ADMIN_LOGIN" in logged and "ADMIN_LOGIN_FAILED" in logged and "ACCOUNT_LOCKED" in logged
      and "SEARCH_ACCOUNT" in logged)
dash.open_page(9)
p = dash.page
p.current.set("admin123"); p.new.set("short"); p.confirm.set("short"); p.submit()
weak_refused = "at least 8" in p.banner.label.cget("text")
p.current.set("admin123"); p.new.set("newpass99"); p.confirm.set("newpass99"); p.submit()
check("GUI34", "Admin password: weak one refused, strong one saved as a hash",
      weak_refused and bank.check_admin_credentials("admin", "newpass99")
      and not bank.check_admin_credentials("admin", "admin123"))
dash.open_page(5)
dash.page.field.set("100001")
dash.page.unlock_typed()
check("GUI25", "Unlocking an active account is explained", "already ACTIVE" in message(dash.page.field))
dash.page.tree.selection_set("100002")
answers.append(True)
dash.page.unlock_selected()
check("GUI26", "Locked account is unlocked", not accounts["100002"]["is_locked"]
      and accounts["100002"]["failed_attempts"] == 0)

app.show_screen(gui.AboutScreen)
check("GUI35", "About & Ethics screen lists every code-of-conduct mapping",
      app.screen.mapping_rows == len(bank.ETHICS_MAPPING) and len(bank.ETHICS_MAPPING) >= 10)

app.show_screen(gui.WelcomeScreen)
app.toggle_large_text()
from tkinter import font as tkfont   # noqa: E402
check("GUI36", "Larger text enlarges every font and is remembered",
      tkfont.nametofont("AppBody").cget("size") > 10 and load_settings()["large_text"])
app.toggle_contrast()
check("GUI37", "High contrast switches to black-on-white colours",
      gui.TEXT == "#000000" and gui.BORDER == "#000000" and isinstance(app.screen, gui.WelcomeScreen))
app.toggle_contrast()
app.toggle_large_text()
check("GUI38", "Both settings can be turned off again",
      tkfont.nametofont("AppBody").cget("size") == 10 and gui.TEXT == gui.NORMAL_COLOURS["TEXT"])

gui.IDLE_TIMEOUT_SECONDS = 0
app.last_activity = app.last_activity - 5
app.check_idle()
check("GUI27", "Idle dashboard logs out automatically", isinstance(app.screen, gui.WelcomeScreen))

# ---------------------------------------------------------------- saved files
with open(bank.ACCOUNTS_FILE, encoding="utf-8") as file:
    saved = json.load(file)
with open(bank.TRANSACTIONS_FILE, encoding="utf-8") as file:
    ids = [record["transaction_id"] for record in json.load(file)]
check("GUI28", "All GUI changes are saved to the JSON files",
      saved["100003"]["balance"] == 1980 and bank.pin_matches(saved["100003"], "2468")
      and saved["100002"]["is_locked"] is False and len(ids) == len(set(ids)))

app.destroy()
shutil.rmtree(work_folder, ignore_errors=True)
print()
print("Passed " + str(sum(results)) + " of " + str(len(results)) + " tests")
