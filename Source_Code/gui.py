"""
=====================================================================
  BANK ACCOUNT MANAGEMENT SYSTEM (ATM SIMULATOR) - GRAPHICAL VERSION
  Professional Practices In IT (PPIT) - Semester Project
=====================================================================

This file draws the windows, buttons and forms (the GUI) using tkinter,
which comes with Python. It does NOT contain any bank rules of its own:
every check and every change to the data is done by the functions in
main.py (for example bank.apply_deposit or bank.check_withdrawal).
That is why the GUI and the console version always behave the same way
and share the same accounts.json / transactions.json files.

How to run (from inside the Source_Code folder):
    python main.py        (or: python gui.py)

Screens
    Welcome           -> Customer Login, Create New Account, Administrator Login, Exit
    Welcome           -> Customer Login, Create New Account, Administrator Login,
                         About & Ethics, Exit
    Customer          -> Check Balance, Deposit, Withdraw, Transfer,
                         Mini Statement, Change PIN, Download My Data, Logout
    Administrator     -> View All Accounts, Search Account, Total Accounts Report,
                         Total Money in Bank, Transaction Report, Unlock Account,
                         Suspicious Activity, Financial Statements, Audit Log,
                         Change Admin Password, Exit
    Accessibility     -> "Larger text" and "High contrast" buttons in the status bar
"""

import os
import time
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont
from datetime import datetime

import main as bank


# =====================================================================
# SECTION 1: LOOK AND FEEL (colours, fonts, timings)
# =====================================================================

BG = "#eef2f7"             # window background
CARD = "#ffffff"           # cards and panels
FIELD_BG = "#f8fafc"
BORDER = "#d8e0ea"
TEXT = "#0f172a"
MUTED = "#64748b"
NAVY = "#0b2545"           # sidebars and the welcome panel
NAVY_LIGHT = "#173a66"
NAVY_TEXT = "#c3d0e3"
PRIMARY = "#1d4ed8"
PRIMARY_DARK = "#1e3a8a"
PRIMARY_SOFT = "#e8efff"
SUCCESS = "#15803d"
SUCCESS_SOFT = "#e6f6ec"
DANGER = "#b91c1c"
DANGER_SOFT = "#fdecec"
WARNING = "#a16207"
WARNING_SOFT = "#fff6dd"
GOLD = "#f5b700"

# The two colour schemes. "High contrast" uses black text on white with
# dark borders, for users with low vision (accessibility, PPIT Ch. 10).
NORMAL_COLOURS = {
    "BG": BG, "CARD": CARD, "FIELD_BG": FIELD_BG, "BORDER": BORDER, "TEXT": TEXT,
    "MUTED": MUTED, "NAVY": NAVY, "NAVY_LIGHT": NAVY_LIGHT, "NAVY_TEXT": NAVY_TEXT,
    "PRIMARY": PRIMARY, "PRIMARY_DARK": PRIMARY_DARK, "PRIMARY_SOFT": PRIMARY_SOFT,
    "SUCCESS": SUCCESS, "SUCCESS_SOFT": SUCCESS_SOFT, "DANGER": DANGER,
    "DANGER_SOFT": DANGER_SOFT, "WARNING": WARNING, "WARNING_SOFT": WARNING_SOFT, "GOLD": GOLD,
}
HIGH_CONTRAST_COLOURS = {
    "BG": "#ffffff", "CARD": "#ffffff", "FIELD_BG": "#ffffff", "BORDER": "#000000",
    "TEXT": "#000000", "MUTED": "#1a1a1a", "NAVY": "#000000", "NAVY_LIGHT": "#2e2e2e",
    "NAVY_TEXT": "#ffffff", "PRIMARY": "#0030b0", "PRIMARY_DARK": "#001a66",
    "PRIMARY_SOFT": "#dde6ff", "SUCCESS": "#005a1e", "SUCCESS_SOFT": "#dcf5e4",
    "DANGER": "#9b0000", "DANGER_SOFT": "#ffe1e1", "WARNING": "#663a00",
    "WARNING_SOFT": "#fff0c2", "GOLD": "#ffd400",
}

FONT = "Segoe UI"
# Named fonts: every widget refers to one of these names, so the
# "Larger text" option can resize the whole program at once.
FONT_SPECS = {
    "AppTitle": (22, "bold"), "AppH1": (16, "bold"), "AppH2": (12, "bold"),
    "AppBody": (10, "normal"), "AppBodyBold": (10, "bold"), "AppSmall": (9, "normal"),
    "AppSmallBold": (9, "bold"), "AppTiny": (8, "bold"), "AppEntry": (12, "normal"),
    "AppMoney": (28, "bold"), "AppHuge": (30, "bold"), "AppSubtitle": (11, "bold"),
    "AppArrow": (22, "normal"), "AppAvatar": (14, "bold"),
    "AppStatL": (20, "bold"), "AppStatM": (16, "bold"), "AppStatS": (13, "bold"),
}
F_TITLE, F_H1, F_H2 = "AppTitle", "AppH1", "AppH2"
F_BODY, F_BODY_BOLD, F_SMALL, F_SMALL_BOLD = "AppBody", "AppBodyBold", "AppSmall", "AppSmallBold"
F_TINY, F_ENTRY, F_MONEY, F_HUGE = "AppTiny", "AppEntry", "AppMoney", "AppHuge"
F_SUBTITLE, F_ARROW, F_AVATAR = "AppSubtitle", "AppArrow", "AppAvatar"
F_STAT_L, F_STAT_M, F_STAT_S = "AppStatL", "AppStatM", "AppStatS"
LARGE_TEXT_SCALE = 1.25

# kind -> (normal colour, hover colour, text colour). Rebuilt when the colour scheme changes.
BUTTON_STYLES = {}


def build_button_styles():
    BUTTON_STYLES.update({
        "primary": (PRIMARY, PRIMARY_DARK, "white"),
        "success": (SUCCESS, "#14532d", "white"),
        "danger": (DANGER, "#7f1d1d", "white"),
        "secondary": ("#e2e8f0", "#cbd5e1", TEXT),
        "ghost": (CARD, PRIMARY_SOFT, PRIMARY),
        "chip": (PRIMARY_SOFT, "#d3e0ff", PRIMARY),
        "nav": (NAVY, NAVY_LIGHT, "white"),
    })


build_button_styles()


def apply_colours(high_contrast):
    """Switches every colour name above to the normal or high-contrast scheme."""
    globals().update(HIGH_CONTRAST_COLOURS if high_contrast else NORMAL_COLOURS)
    build_button_styles()


FONT_OBJECTS = {}      # kept here: tkinter deletes a named font when its object is freed


def create_fonts(root, large_text):
    """Creates (or resizes) the named fonts. Widgets using them update at once."""
    for name, (size, weight) in FONT_SPECS.items():
        actual = int(round(size * LARGE_TEXT_SCALE)) if large_text else size
        if name in FONT_OBJECTS:
            FONT_OBJECTS[name].configure(family=FONT, size=actual, weight=weight)
        else:
            FONT_OBJECTS[name] = tkfont.Font(root=root, name=name, family=FONT, size=actual,
                                             weight=weight)


SETTINGS_FILE = os.path.join(bank.PROGRAM_FOLDER, "display_settings.json")


def load_display_settings():
    """Accessibility choices are remembered between runs in display_settings.json."""
    saved = bank.load_json_file(SETTINGS_FILE, {})
    if not isinstance(saved, dict):
        saved = {}
    return {"large_text": bool(saved.get("large_text", False)),
            "high_contrast": bool(saved.get("high_contrast", False))}

IDLE_TIMEOUT_SECONDS = 180      # automatic logout after 3 minutes without activity
MESSAGE_SECONDS = 6             # how long a status-bar message stays visible
PIN_DOT = "•"              # the dot shown instead of PIN digits
TICK = "✓ "
CROSS = "✗ "


def friendly_type(transaction_type):
    """'TRANSFER_SENT' -> 'Transfer Sent'."""
    return transaction_type.replace("_", " ").title()


def signed_money(record):
    sign = "+" if bank.is_money_in(record["type"]) else "-"
    return sign + bank.format_money(record["amount"])


def receipt_text(title, lines):
    """The same layout as the console receipt, used for 'Copy Receipt'."""
    text = [bank.LINE, title.center(50), bank.LINE]
    for label, value in lines:
        text.append("  " + label.ljust(20) + ": " + value)
    text.append(bank.LINE)
    return "\n".join(text)


# =====================================================================
# SECTION 2: REUSABLE WIDGETS
# =====================================================================

class FlatButton(tk.Label):
    """
    A coloured button that changes colour when the mouse is over it.
    (A Label is used because normal tk Buttons ignore colours on some systems.)
    """

    def __init__(self, parent, text, command, kind="primary", font=F_BODY_BOLD,
                 padx=18, pady=8, **options):
        self.normal_bg, self.hover_bg, self.normal_fg = BUTTON_STYLES[kind]
        super().__init__(parent, text=text, bg=self.normal_bg, fg=self.normal_fg, font=font,
                         padx=padx, pady=pady, cursor="hand2", **options)
        self.command = command
        self.enabled = True
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, event):
        if self.enabled:
            self.config(bg=self.hover_bg)

    def _on_leave(self, event):
        if self.enabled:
            self.config(bg=self.normal_bg)

    def _on_click(self, event):
        if self.enabled and self.command is not None:
            self.command()

    def set_enabled(self, enabled):
        self.enabled = enabled
        if enabled:
            self.config(bg=self.normal_bg, fg=self.normal_fg, cursor="hand2")
        else:
            self.config(bg="#e5e7eb", fg="#9ca3af", cursor="arrow")

    def set_kind(self, kind):
        self.normal_bg, self.hover_bg, self.normal_fg = BUTTON_STYLES[kind]
        self.set_enabled(self.enabled)


class Field(tk.Frame):
    """
    A labelled text box with a message line underneath that shows a hint,
    a red error or a green confirmation while the user types.

    allowed = "digits"  -> only 0-9 can be typed (account numbers, PINs)
    allowed = "amount"  -> only digits, "." and "," can be typed
    """

    def __init__(self, parent, label, hint="", secret=False, allowed=None, max_length=None,
                 on_change=None, on_submit=None, width=30, bg=None, wrap=380):
        bg = CARD if bg is None else bg
        super().__init__(parent, bg=bg)
        self.hint = hint
        self.secret = secret
        self.allowed = allowed
        self.max_length = max_length

        tk.Label(self, text=label, font=F_BODY_BOLD, fg=TEXT, bg=bg, anchor="w").pack(fill="x")
        self.var = tk.StringVar()
        check_keys = (self.register(self._is_allowed), "%P")
        self.entry = tk.Entry(self, textvariable=self.var, font=F_ENTRY, width=width,
                              relief="flat", bg=FIELD_BG, fg=TEXT, insertbackground=TEXT,
                              disabledbackground="#f1f5f9", highlightthickness=2,
                              highlightbackground=BORDER, highlightcolor=PRIMARY,
                              show=PIN_DOT if secret else "",
                              validate="key", validatecommand=check_keys)
        self.entry.pack(fill="x", pady=(4, 2), ipady=6)
        self.message = tk.Label(self, text=hint, font=F_SMALL, fg=MUTED, bg=bg, anchor="w",
                                justify="left", wraplength=wrap)
        self.message.pack(fill="x")

        if on_change is not None:
            self.var.trace_add("write", lambda *ignored: on_change())
        if on_submit is not None:
            self.entry.bind("<Return>", lambda event: on_submit())
            self.entry.bind("<KP_Enter>", lambda event: on_submit())

    def _is_allowed(self, proposed):
        """Called on every key press: returning False blocks the key."""
        if self.max_length is not None and len(proposed) > self.max_length:
            return False
        if self.allowed == "digits":
            return proposed == "" or proposed.isdigit()
        if self.allowed == "amount":
            return all(character in "0123456789.," for character in proposed)
        return True

    def get(self):
        return self.var.get().strip()

    def set(self, text):
        self.var.set(text)
        self.entry.icursor("end")

    def clear(self):
        self.var.set("")
        self.reset()

    def focus(self):
        self.entry.focus_set()

    def reset(self):
        self.message.config(text=self.hint, fg=MUTED)
        self.entry.config(highlightbackground=BORDER, highlightcolor=PRIMARY)

    def error(self, text):
        self.message.config(text=CROSS + text, fg=DANGER)
        self.entry.config(highlightbackground=DANGER, highlightcolor=DANGER)

    def ok(self, text):
        self.message.config(text=TICK + text, fg=SUCCESS)
        self.entry.config(highlightbackground=SUCCESS, highlightcolor=SUCCESS)

    def set_secret_visible(self, visible):
        if self.secret:
            self.entry.config(show="" if visible else PIN_DOT)

    def set_enabled(self, enabled):
        self.entry.config(state="normal" if enabled else "disabled")


class Banner(tk.Frame):
    """A coloured message box inside a page. Takes no space while hidden."""

    def __init__(self, parent, bg=None, wrap=520):
        super().__init__(parent, bg=CARD if bg is None else bg)
        self.label = tk.Label(self, font=F_BODY_BOLD, anchor="w", justify="left",
                              padx=14, pady=10, wraplength=wrap)

    def show(self, kind, text):
        colours = {"error": (DANGER_SOFT, DANGER), "success": (SUCCESS_SOFT, SUCCESS),
                   "warning": (WARNING_SOFT, WARNING), "info": (PRIMARY_SOFT, PRIMARY)}
        background, foreground = colours[kind]
        self.label.config(text=text, bg=background, fg=foreground)
        self.label.pack(fill="x")

    def hide(self):
        self.label.pack_forget()


class ClockLabel(tk.Label):
    """A label that shows the current date and time, updated every second."""

    def __init__(self, parent, **options):
        super().__init__(parent, **options)
        self.job = None
        self._tick()

    def _tick(self):
        self.config(text=datetime.now().strftime("%a %d %b %Y   %H:%M:%S"))
        self.job = self.after(1000, self._tick)

    def destroy(self):
        if self.job is not None:
            self.after_cancel(self.job)
        super().destroy()


def make_card(parent, padx=24, pady=20, bg=None):
    """A white panel with a thin border. Returns (outer frame, inner frame)."""
    bg = CARD if bg is None else bg
    outer = tk.Frame(parent, bg=bg, highlightthickness=1, highlightbackground=BORDER)
    inner = tk.Frame(outer, bg=bg)
    inner.pack(fill="both", expand=True, padx=padx, pady=pady)
    return outer, inner


def card_title(parent, text, subtitle="", bg=None):
    bg = CARD if bg is None else bg
    tk.Label(parent, text=text, font=F_H2, fg=TEXT, bg=bg, anchor="w").pack(fill="x")
    if subtitle:
        tk.Label(parent, text=subtitle, font=F_SMALL, fg=MUTED, bg=bg, anchor="w",
                 justify="left", wraplength=460).pack(fill="x", pady=(2, 0))
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", pady=(10, 12))


def info_rows(parent, rows, bg=None, value_colours=None):
    """Shows (label, value) pairs in two neat columns. Returns {label: value label}."""
    bg = CARD if bg is None else bg
    table = tk.Frame(parent, bg=bg)
    table.pack(fill="x")
    table.columnconfigure(1, weight=1)
    value_labels = {}
    for row, (label, value) in enumerate(rows):
        tk.Label(table, text=label, font=F_BODY, fg=MUTED, bg=bg, anchor="w").grid(
            row=row, column=0, sticky="w", pady=3)
        colour = TEXT
        if value_colours and label in value_colours:
            colour = value_colours[label]
        value_label = tk.Label(table, text=value, font=F_BODY_BOLD, fg=colour, bg=bg, anchor="e")
        value_label.grid(row=row, column=1, sticky="e", pady=3, padx=(16, 0))
        value_labels[label] = value_label
    return value_labels


def stat_card(parent, title, value, note="", colour=PRIMARY):
    """A small card with a coloured strip, a title and a big number."""
    outer = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    tk.Frame(outer, bg=colour, width=5).pack(side="left", fill="y")
    inner = tk.Frame(outer, bg=CARD)
    inner.pack(side="left", fill="both", expand=True, padx=16, pady=12)
    tk.Label(inner, text=title.upper(), font=F_TINY, fg=MUTED, bg=CARD,
             anchor="w").pack(fill="x")
    size = F_STAT_L if len(value) <= 9 else (F_STAT_M if len(value) <= 13 else F_STAT_S)
    tk.Label(inner, text=value, font=size, fg=colour, bg=CARD,
             anchor="w").pack(fill="x")
    if note:
        tk.Label(inner, text=note, font=F_SMALL, fg=MUTED, bg=CARD, anchor="w").pack(fill="x")
    return outer


def stat_row(parent, cards):
    """Places several stat cards side by side. cards = [(title, value, note, colour), ...]"""
    row = tk.Frame(parent, bg=BG)
    row.pack(fill="x", pady=(0, 14))
    for column, (title, value, note, colour) in enumerate(cards):
        row.columnconfigure(column, weight=1, uniform="stat")
        stat_card(row, title, value, note, colour).grid(
            row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 12, 0))
    return row


def sort_key(text):
    """Sort numbers (including 'PKR 1,000.00' and '+PKR 5.00') by value, other text A-Z."""
    cleaned = str(text).replace("PKR", "").replace(",", "").replace(" ", "")
    try:
        return (0, float(cleaned), "")
    except ValueError:
        return (1, 0.0, str(text).lower())


def make_table(parent, columns, height=8):
    """
    Creates a table (ttk.Treeview) with a scrollbar.
    columns = [(id, heading, width, anchor), ...]. Clicking a heading sorts by it.
    Returns (frame, tree).
    """
    frame = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    tree = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings",
                        height=height, selectmode="browse")
    sort_state = {}

    def sort_by(column_id):
        descending = not sort_state.get(column_id, True)
        sort_state[column_id] = descending
        rows = [(sort_key(tree.set(item, column_id)), item) for item in tree.get_children("")]
        rows.sort(reverse=descending)
        for position, (key, item) in enumerate(rows):
            tree.move(item, "", position)
        for cid, heading, width, anchor in columns:
            arrow = ""
            if cid == column_id:
                arrow = "  ▼" if descending else "  ▲"
            tree.heading(cid, text=heading + arrow)

    for column_id, heading, width, anchor in columns:
        tree.heading(column_id, text=heading, command=lambda c=column_id: sort_by(c))
        tree.column(column_id, width=width, minwidth=40, anchor=anchor, stretch=False)

    # Share the table's width between the columns (in proportion to the
    # widths above), so every column stays visible when the window is resized.
    total_width = sum(c[2] for c in columns)

    def fit_columns(event):
        if event.width < 100:
            return
        for cid, heading, width, anchor in columns:
            tree.column(cid, width=max(40, int(width * (event.width - 4) / total_width)))

    tree.bind("<Configure>", fit_columns, add="+")

    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    tree.pack(side="left", fill="both", expand=True)

    tree.tag_configure("in", foreground=SUCCESS)
    tree.tag_configure("out", foreground=DANGER)
    tree.tag_configure("locked", foreground=DANGER, background=DANGER_SOFT)
    return frame, tree


def show_table_message(tree, text):
    """Puts a single grey row into an empty table (e.g. 'No transactions found.')."""
    tree.tag_configure("empty", foreground=MUTED)
    values = [""] * len(tree["columns"])
    values[min(1, len(values) - 1)] = text
    tree.insert("", "end", values=values, tags=("empty",))


def account_table_row(account_number, account):
    return (account_number, account["name"], bank.format_money(account["balance"]),
            bank.get_status_text(account), account["failed_attempts"],
            account["created_at"], len(account["transactions"]))


def transaction_table_row(record):
    return (record["transaction_id"], record["account_number"], friendly_type(record["type"]),
            signed_money(record), record["date"] + " " + record["time"],
            record["description"], bank.format_money(record["balance_after"]), record["status"])


TRANSACTION_COLUMNS = [
    ("id", "Txn ID", 95, "w"),
    ("account", "Account", 70, "center"),
    ("type", "Type", 130, "w"),
    ("amount", "Amount", 125, "e"),
    ("when", "Date & Time", 150, "center"),
    ("description", "Description", 200, "w"),
    ("after", "Balance After", 125, "e"),
    ("status", "Status", 75, "center"),
]


def fill_transaction_table(tree, records, empty_text="No transactions found."):
    tree.delete(*tree.get_children())
    for record in records:
        tag = "in" if bank.is_money_in(record["type"]) else "out"
        tree.insert("", "end", iid=record["transaction_id"],
                    values=transaction_table_row(record), tags=(tag,))
    if len(records) == 0:
        show_table_message(tree, empty_text)


def build_receipt(parent, title, lines, note=""):
    """A receipt that looks like a printed ATM slip."""
    outer = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    tk.Frame(outer, bg=SUCCESS, height=6).pack(fill="x")
    inner = tk.Frame(outer, bg=CARD)
    inner.pack(fill="both", expand=True, padx=34, pady=(16, 18))

    badge = tk.Canvas(inner, width=46, height=46, bg=CARD, highlightthickness=0)
    badge.create_oval(2, 2, 44, 44, fill=SUCCESS_SOFT, outline=SUCCESS, width=2)
    badge.create_line(14, 24, 21, 31, 33, 16, fill=SUCCESS, width=4, capstyle="round")
    badge.pack()
    tk.Label(inner, text=title, font=F_H1, fg=TEXT, bg=CARD).pack(pady=(6, 0))
    tk.Label(inner, text=bank.BANK_NAME, font=F_TINY, fg=MUTED, bg=CARD).pack()

    dashes = tk.Canvas(inner, height=12, width=380, bg=CARD, highlightthickness=0)
    dashes.create_line(0, 6, 380, 6, fill=BORDER, dash=(5, 3), width=2)
    dashes.pack(fill="x", pady=6)

    colours = {"Status": SUCCESS, "New Balance": PRIMARY}
    info_rows(inner, lines, value_colours=colours)

    if note:
        tk.Label(inner, text=note, font=F_BODY_BOLD, fg=WARNING, bg=WARNING_SOFT,
                 padx=10, pady=6).pack(fill="x", pady=(12, 0))
    return outer


def secret_toggle(parent, fields, bg=None, text="Show PIN"):
    """A tick box that shows or hides the digits of the given PIN fields."""
    bg = CARD if bg is None else bg
    visible = tk.BooleanVar(value=False)

    def changed():
        for field in fields:
            field.set_secret_visible(visible.get())

    box = tk.Checkbutton(parent, text=text, variable=visible, command=changed, bg=bg,
                         activebackground=bg, fg=MUTED, font=F_SMALL, cursor="hand2",
                         anchor="w", highlightthickness=0)
    return box


# =====================================================================
# SECTION 3: DIALOG WINDOWS
# =====================================================================

class Dialog(tk.Toplevel):
    """
    A small window in front of the main window. While it is open, the
    rest of the program waits (it is 'modal').
    rows = [(label, value), ...] shown as a neat table.
    buttons = [(text, kind, result), ...]; the clicked button's result is returned.
    """

    def __init__(self, app, title, heading, message="", rows=None, buttons=None,
                 accent=None, long_text=None):
        super().__init__(app)
        accent = PRIMARY if accent is None else accent
        self.result = None
        self.title(title)
        self.configure(bg=CARD)
        self.resizable(False, False)
        self.transient(app)

        tk.Frame(self, bg=accent, height=5).pack(fill="x")
        body = tk.Frame(self, bg=CARD)
        body.pack(fill="both", expand=True, padx=28, pady=20)
        tk.Label(body, text=heading, font=F_H1, fg=TEXT, bg=CARD, anchor="w").pack(fill="x")
        if message:
            tk.Label(body, text=message, font=F_BODY, fg=MUTED, bg=CARD, anchor="w",
                     justify="left", wraplength=400).pack(fill="x", pady=(4, 0))
        if rows:
            tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=12)
            info_rows(body, rows)
        if long_text:
            box = tk.Frame(body, bg=CARD)
            box.pack(fill="both", expand=True, pady=(12, 0))
            text = tk.Text(box, wrap="word", width=66, height=16, font=F_BODY, fg=TEXT,
                           bg=FIELD_BG, relief="flat", highlightthickness=1,
                           highlightbackground=BORDER, padx=10, pady=8)
            bar = ttk.Scrollbar(box, orient="vertical", command=text.yview)
            text.configure(yscrollcommand=bar.set)
            bar.pack(side="right", fill="y")
            text.pack(side="left", fill="both", expand=True)
            text.insert("1.0", long_text)
            text.configure(state="disabled")

        if buttons is None:
            buttons = [("Close", "secondary", None)]
        button_row = tk.Frame(body, bg=CARD)
        button_row.pack(fill="x", pady=(20, 0))
        for text, kind, result in reversed(buttons):
            FlatButton(button_row, text, lambda r=result: self.close(r), kind=kind).pack(
                side="right", padx=(8, 0))

        # Enter = first button, Escape = last button (normally "Cancel"/"Close")
        self.bind("<Return>", lambda event: self.close(buttons[0][2]))
        self.bind("<Escape>", lambda event: self.close(buttons[-1][2]))
        self.protocol("WM_DELETE_WINDOW", lambda: self.close(buttons[-1][2]))

        self.update_idletasks()
        x = app.winfo_rootx() + (app.winfo_width() - self.winfo_reqwidth()) // 2
        y = app.winfo_rooty() + (app.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry("+" + str(max(x, 0)) + "+" + str(max(y, 0)))
        self.grab_set()
        self.focus_set()

    def close(self, result):
        self.result = result
        self.grab_release()
        self.destroy()


# =====================================================================
# SECTION 4: THE MAIN WINDOW
# =====================================================================

class BankApp(tk.Tk):
    """The main window. It shows one 'screen' at a time and owns the data."""

    def __init__(self, accounts, transactions):
        super().__init__()
        self.accounts = accounts
        self.transactions = transactions
        self.settings = load_display_settings()
        apply_colours(self.settings["high_contrast"])
        create_fonts(self, self.settings["large_text"])

        self.title("Bank Account Management System - ATM Simulator")
        self.configure(bg=BG)
        self.minsize(1040, 680)
        width, height = 1180, 740
        x = max((self.winfo_screenwidth() - width) // 2, 0)
        y = max((self.winfo_screenheight() - height) // 3, 0)
        self.geometry(str(width) + "x" + str(height) + "+" + str(x) + "+" + str(y))
        self.setup_styles()

        # Status bar at the bottom: short messages ("Deposit successful" ...)
        # and the two accessibility buttons, which are always available.
        self.status_bar = tk.Frame(self)
        self.status_bar.pack(side="bottom", fill="x")
        self.contrast_button = FlatButton(self.status_bar, "", self.toggle_contrast,
                                          kind="secondary", font=F_SMALL_BOLD, padx=10, pady=3)
        self.contrast_button.pack(side="right", padx=(4, 8), pady=3)
        self.text_button = FlatButton(self.status_bar, "", self.toggle_large_text,
                                      kind="secondary", font=F_SMALL_BOLD, padx=10, pady=3)
        self.text_button.pack(side="right", padx=4, pady=3)
        self.status = tk.Label(self.status_bar, font=F_SMALL, anchor="w", padx=14, pady=5)
        self.status.pack(side="left", fill="x", expand=True)
        self.status_job = None
        self.clear_status()
        self.update_access_buttons()

        self.holder = tk.Frame(self, bg=BG)
        self.holder.pack(fill="both", expand=True)
        self.screen = None
        self.key_bindings = []

        # Automatic logout when nobody uses the program for a while.
        self.idle_callback = None
        self.idle_paused = 0
        self.last_activity = time.monotonic()
        for sequence in ("<Any-KeyPress>", "<Any-ButtonPress>", "<Motion>", "<MouseWheel>"):
            self.bind_all(sequence, self.note_activity, add="+")
        self.bind_all("<MouseWheel>", self.scroll_under_mouse, add="+")
        self.check_idle()

        self.protocol("WM_DELETE_WINDOW", self.quit_app)
        self.show_screen(WelcomeScreen)

    def setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        row_height = 36 if self.settings["large_text"] else 28
        style.configure("Treeview", font=F_BODY, rowheight=row_height, background=CARD,
                        fieldbackground=CARD, foreground=TEXT, bordercolor=BORDER, borderwidth=0)
        style.configure("Treeview.Heading", font=F_BODY_BOLD, background="#f1f5f9",
                        foreground=TEXT, relief="flat", padding=(8, 6))
        style.map("Treeview.Heading", background=[("active", PRIMARY_SOFT)])
        style.map("Treeview", background=[("selected", PRIMARY)],
                  foreground=[("selected", "white")])
        style.configure("Limit.Horizontal.TProgressbar", troughcolor="#e2e8f0",
                        background=PRIMARY, bordercolor="#e2e8f0", lightcolor=PRIMARY,
                        darkcolor=PRIMARY, thickness=12)
        style.configure("Full.Horizontal.TProgressbar", troughcolor="#e2e8f0",
                        background=DANGER, bordercolor="#e2e8f0", lightcolor=DANGER,
                        darkcolor=DANGER, thickness=12)
        style.configure("Good.Horizontal.TProgressbar", troughcolor=DANGER_SOFT,
                        background=SUCCESS, bordercolor=DANGER_SOFT, lightcolor=SUCCESS,
                        darkcolor=SUCCESS, thickness=14)
        style.configure("TCombobox", padding=6)
        self.option_add("*TCombobox*Listbox.font", F_BODY)

    # ----- screens and keyboard shortcuts -----------------------------
    def show_screen(self, screen_class, *args):
        """Removes the current screen and shows a new one."""
        self.stop_idle_timer()
        for sequence in self.key_bindings:
            self.unbind(sequence)
        self.key_bindings = []
        if self.screen is not None:
            self.screen.destroy()
        self.screen_class = screen_class
        self.screen_args = args
        self.screen = screen_class(self.holder, self, *args)
        self.screen.pack(fill="both", expand=True)

    def rebuild_screen(self):
        """Draws the current screen again (after a colour or text-size change)."""
        page_index = getattr(self.screen, "page_index", 0)
        self.show_screen(self.screen_class, *self.screen_args)
        if page_index:
            self.screen.open_page(page_index)

    # ----- accessibility (PPIT Ch. 10: equality, diversity and inclusion) ----
    def update_access_buttons(self):
        large, high = self.settings["large_text"], self.settings["high_contrast"]
        self.text_button.config(text="A-  Normal text" if large else "A+  Larger text")
        self.contrast_button.config(text="\u25d0  Normal colours" if high else "\u25d0  High contrast")
        self.text_button.set_kind("primary" if large else "secondary")
        self.contrast_button.set_kind("primary" if high else "secondary")

    def save_settings(self):
        bank.save_json_file(SETTINGS_FILE, self.settings)

    def toggle_large_text(self):
        self.settings["large_text"] = not self.settings["large_text"]
        create_fonts(self, self.settings["large_text"])
        self.setup_styles()
        self.save_settings()
        self.update_access_buttons()
        self.rebuild_screen()
        self.notify("Larger text turned " + ("on." if self.settings["large_text"] else "off."))

    def toggle_contrast(self):
        self.settings["high_contrast"] = not self.settings["high_contrast"]
        apply_colours(self.settings["high_contrast"])
        self.setup_styles()
        self.configure(bg=BG)
        self.holder.configure(bg=BG)
        self.save_settings()
        self.update_access_buttons()
        self.rebuild_screen()
        self.notify("High contrast turned " + ("on." if self.settings["high_contrast"] else "off."))

    def scroll_under_mouse(self, event):
        """Mouse wheel scrolls the scrollable area under the pointer."""
        try:
            widget = self.winfo_containing(event.x_root, event.y_root)
        except (KeyError, tk.TclError):
            return
        while widget is not None:
            if isinstance(widget, (ttk.Treeview, tk.Text)):
                return                      # these scroll by themselves
            if isinstance(widget, ScrollFrame):
                widget.scroll(event.delta)
                return
            widget = widget.master

    def bind_key(self, sequence, function):
        """A keyboard shortcut that only works while the current screen is shown."""
        self.bind(sequence, lambda event: function())
        self.key_bindings.append(sequence)

    # ----- status bar -------------------------------------------------
    def notify(self, text, kind="info"):
        colours = {"info": (PRIMARY_SOFT, PRIMARY), "success": (SUCCESS_SOFT, SUCCESS),
                   "error": (DANGER_SOFT, DANGER), "warning": (WARNING_SOFT, WARNING)}
        background, foreground = colours[kind]
        self.status.config(text="  " + text, bg=background, fg=foreground, font=F_BODY_BOLD)
        self.status_bar.config(bg=background)
        if self.status_job is not None:
            self.after_cancel(self.status_job)
        self.status_job = self.after(MESSAGE_SECONDS * 1000, self.clear_status)

    def clear_status(self):
        self.status_job = None
        self.status.config(text="  Educational simulation only - not a real bank.   "
                                "Your data is saved automatically after every change.",
                           bg="#e2e8f0", fg=MUTED, font=F_SMALL)
        self.status_bar.config(bg="#e2e8f0")

    # ----- message boxes (the idle timer waits while they are open) ---
    def ask(self, title, heading, message="", rows=None, confirm_text="Confirm",
            kind="primary"):
        """Shows a Yes/No style dialog and returns True if the user confirmed."""
        accent = BUTTON_STYLES[kind][0]
        buttons = [(confirm_text, kind, True), ("Cancel", "secondary", False)]
        return self.show_dialog(title, heading, message, rows, buttons, accent) is True

    def show_dialog(self, title, heading, message="", rows=None, buttons=None, accent=None,
                    long_text=None):
        self.idle_paused = self.idle_paused + 1
        try:
            dialog = Dialog(self, title, heading, message, rows, buttons, accent, long_text)
            self.wait_window(dialog)
            return dialog.result
        finally:
            self.idle_paused = self.idle_paused - 1
            self.last_activity = time.monotonic()

    def show_error(self, title, message):
        details = ""
        if bank.last_file_error:
            details = "\n\nDetails: " + bank.last_file_error
        self.show_dialog(title, title, message + details, accent=DANGER)

    # ----- automatic logout -------------------------------------------
    def start_idle_timer(self, callback):
        self.idle_callback = callback
        self.last_activity = time.monotonic()

    def stop_idle_timer(self):
        self.idle_callback = None

    def note_activity(self, event=None):
        self.last_activity = time.monotonic()

    def check_idle(self):
        idle_for = time.monotonic() - self.last_activity
        if (self.idle_callback is not None and self.idle_paused == 0
                and idle_for >= IDLE_TIMEOUT_SECONDS):
            callback = self.idle_callback
            self.stop_idle_timer()
            callback()
        self.after(1000, self.check_idle)

    def quit_app(self):
        if self.ask("Exit", "Exit the ATM Simulator?",
                    "All completed transactions are already saved.", confirm_text="Exit",
                    kind="danger"):
            self.destroy()


# =====================================================================
# SECTION 5: WELCOME SCREEN (main menu)
# =====================================================================

def draw_logo(parent, bg, size=64):
    logo = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0)
    logo.create_oval(2, 2, size - 2, size - 2, fill=GOLD, outline="")
    s = size / 64.0
    logo.create_polygon(32 * s, 14 * s, 50 * s, 25 * s, 14 * s, 25 * s, fill=NAVY, outline="")
    for column in (19, 28.5, 38):
        logo.create_rectangle(column * s, 28 * s, (column + 6) * s, 42 * s, fill=NAVY, outline="")
    logo.create_rectangle(14 * s, 45 * s, 50 * s, 50 * s, fill=NAVY, outline="")
    return logo


class WelcomeScreen(tk.Frame):
    OPTIONS = [
        ("1", "Customer Login", "Sign in with your account number and 4-digit PIN"),
        ("2", "Create New Account", "Open an account with a minimum deposit of "
         + bank.format_money(bank.MINIMUM_INITIAL_DEPOSIT)),
        ("3", "Administrator Login", "Manage accounts, view reports and unlock accounts"),
        ("4", "About & Ethics", "Codes of conduct, privacy notice, terms and licence"),
        ("5", "Exit", "Close the ATM Simulator"),
    ]

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app

        # Left: dark panel with the bank name and a summary of the rules
        panel_width = 430
        if app.settings.get("large_text"):
            panel_width = int(panel_width * LARGE_TEXT_SCALE)     # room for the bigger title
        left = tk.Frame(self, bg=NAVY, width=panel_width)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        panel = tk.Frame(left, bg=NAVY)
        panel.pack(fill="both", expand=True, padx=38, pady=40)
        draw_logo(panel, NAVY).pack(anchor="w")
        tk.Label(panel, text="Bank Account\nManagement System", font=F_TITLE, fg="white",
                 bg=NAVY, justify="left", anchor="w").pack(fill="x", pady=(18, 4))
        tk.Label(panel, text="ATM SIMULATOR", font=F_SUBTITLE, fg=GOLD, bg=NAVY,
                 anchor="w").pack(fill="x")
        tk.Frame(panel, bg=NAVY_LIGHT, height=2).pack(fill="x", pady=22)

        facts = [
            "Minimum opening deposit: " + bank.format_money(bank.MINIMUM_INITIAL_DEPOSIT),
            "Daily withdrawal limit: " + bank.format_money(bank.DAILY_WITHDRAWAL_LIMIT),
            "Transfer fee: " + bank.format_money(bank.TRANSFER_FEE) + " per transfer",
            "Account locks after " + str(bank.MAX_PIN_ATTEMPTS) + " wrong PINs",
            "Auto logout after " + str(IDLE_TIMEOUT_SECONDS // 60) + " minutes of inactivity",
            "PINs stored only as salted hashes, never as text",
        ]
        for fact in facts:
            tk.Label(panel, text="◆  " + fact, font=F_BODY, fg=NAVY_TEXT, bg=NAVY,
                     anchor="w").pack(fill="x", pady=3)

        bottom = tk.Frame(panel, bg=NAVY)
        bottom.pack(side="bottom", fill="x")
        ClockLabel(bottom, font=F_BODY_BOLD, fg="white", bg=NAVY, anchor="w").pack(fill="x")
        tk.Label(bottom, text="Educational project - not connected to any real bank.",
                 font=F_SMALL, fg=NAVY_TEXT, bg=NAVY, anchor="w").pack(fill="x", pady=(4, 0))

        # Right: the four menu options as large clickable tiles
        right = tk.Frame(self, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        menu = tk.Frame(right, bg=BG)
        menu.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(menu, text="Welcome", font=F_TITLE, fg=TEXT, bg=BG, anchor="w").pack(fill="x")
        tk.Label(menu, text="Choose an option below, or press its number on the keyboard.",
                 font=F_BODY, fg=MUTED, bg=BG, anchor="w").pack(fill="x", pady=(2, 18))

        actions = [self.customer_login, self.create_account, self.admin_login, self.about,
                   app.quit_app]
        account_count = len(app.accounts)
        for (number, title, text), action in zip(self.OPTIONS, actions):
            self.make_tile(menu, number, title, text, action)
            app.bind_key("<KeyPress-" + number + ">", action)
        tk.Label(menu, text=str(account_count) + " account(s) registered",
                 font=F_SMALL, fg=MUTED, bg=BG, anchor="w").pack(fill="x", pady=(10, 0))

    def make_tile(self, parent, number, title, text, action):
        is_exit = title == "Exit"
        tile = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER,
                        cursor="hand2")
        tile.pack(fill="x", pady=5)
        badge = tk.Label(tile, text=number, font=F_H1, width=3,
                         fg=DANGER if is_exit else PRIMARY,
                         bg=DANGER_SOFT if is_exit else PRIMARY_SOFT)
        badge.pack(side="left", fill="y")
        words = tk.Frame(tile, bg=CARD)
        words.pack(side="left", fill="both", expand=True, padx=16)
        heading = tk.Label(words, text=title, font=F_H2, fg=TEXT, bg=CARD, anchor="w")
        heading.pack(fill="x", pady=(11, 0))
        detail = tk.Label(words, text=text, font=F_BODY, fg=MUTED, bg=CARD, anchor="w")
        detail.pack(fill="x", pady=(0, 11))
        arrow = tk.Label(tile, text="›", font=F_ARROW, fg=MUTED, bg=CARD, padx=16)
        arrow.pack(side="right")

        plain = [tile, words, heading, detail, arrow]
        hover_colour = DANGER_SOFT if is_exit else PRIMARY_SOFT
        edge_colour = DANGER if is_exit else PRIMARY

        def enter(event):
            for widget in plain:
                widget.config(bg=hover_colour)
            tile.config(highlightbackground=edge_colour)
            arrow.config(fg=edge_colour)

        def leave(event):
            for widget in plain:
                widget.config(bg=CARD)
            tile.config(highlightbackground=BORDER)
            arrow.config(fg=MUTED)

        for widget in plain + [badge]:
            widget.bind("<Enter>", enter)
            widget.bind("<Leave>", leave)
            widget.bind("<Button-1>", lambda event: action())

    def customer_login(self):
        self.app.show_screen(CustomerLoginScreen, "")

    def create_account(self):
        self.app.show_screen(CreateAccountScreen)

    def admin_login(self):
        self.app.show_screen(AdminLoginScreen)

    def about(self):
        self.app.show_screen(AboutScreen)


# =====================================================================
# SECTION 6: FORM SCREENS (create account, customer login, admin login)
# =====================================================================

class ScrollFrame(tk.Frame):
    """A frame whose content scrolls up and down when it does not fit the window."""

    def __init__(self, parent, bg=None):
        bg = BG if bg is None else bg
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, yscrollincrement=24)
        self.bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.window = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.bar_visible = False
        self.inner.bind("<Configure>", self.refresh)
        self.canvas.bind("<Configure>", self.refresh)

    def refresh(self, event=None):
        width = self.canvas.winfo_width()
        self.canvas.itemconfigure(self.window, width=width)
        height = self.inner.winfo_reqheight()
        self.canvas.configure(scrollregion=(0, 0, width, height))
        needed = height > self.canvas.winfo_height() + 1
        if needed and not self.bar_visible:
            self.bar.pack(side="right", fill="y", before=self.canvas)
            self.bar_visible = True
        elif not needed and self.bar_visible:
            self.bar.pack_forget()
            self.bar_visible = False
            self.canvas.yview_moveto(0)

    def scroll(self, delta):
        if self.bar_visible:
            self.canvas.yview_scroll(-1 if delta > 0 else 1, "units")


class FormScreen(tk.Frame):
    """A screen with a 'Back' bar at the top and a centred form card."""

    def __init__(self, parent, app, title, subtitle, side_title="", side_lines=None):
        super().__init__(parent, bg=BG)
        self.app = app

        top = tk.Frame(self, bg=NAVY)
        top.pack(fill="x")
        FlatButton(top, "←  Back to Home", self.go_back, kind="nav",
                   font=F_BODY_BOLD, padx=16, pady=12).pack(side="left")
        tk.Label(top, text=bank.BANK_NAME, font=F_SMALL_BOLD, fg=NAVY_TEXT,
                 bg=NAVY).pack(side="right", padx=18)
        app.bind_key("<Escape>", self.go_back)

        scroller = ScrollFrame(self)
        scroller.pack(fill="both", expand=True)
        middle = tk.Frame(scroller.inner, bg=BG)
        middle.pack(pady=26)

        card, self.body = make_card(middle, padx=34, pady=26)
        card.pack(side="left", anchor="n")
        tk.Label(self.body, text=title, font=F_H1, fg=TEXT, bg=CARD, anchor="w").pack(fill="x")
        tk.Label(self.body, text=subtitle, font=F_BODY, fg=MUTED, bg=CARD, anchor="w",
                 justify="left", wraplength=380).pack(fill="x", pady=(2, 14))
        self.banner = Banner(self.body, wrap=380)
        self.banner.pack(fill="x", pady=(0, 8))

        if side_lines:
            side, side_body = make_card(middle, padx=24, pady=22, bg=NAVY)
            side.config(highlightbackground=NAVY)
            side.pack(side="left", anchor="n", padx=(18, 0))
            tk.Label(side_body, text=side_title, font=F_H2, fg="white", bg=NAVY,
                     anchor="w").pack(fill="x", pady=(0, 10))
            for line in side_lines:
                tk.Label(side_body, text="◆  " + line, font=F_BODY, fg=NAVY_TEXT, bg=NAVY,
                         anchor="w", justify="left", wraplength=250).pack(fill="x", pady=4)

    def add_field(self, *args, **options):
        field = Field(self.body, *args, **options)
        field.pack(fill="x", pady=(0, 10))
        return field

    def add_buttons(self, submit_text, submit):
        row = tk.Frame(self.body, bg=CARD)
        row.pack(fill="x", pady=(10, 0))
        button = FlatButton(row, submit_text, submit, kind="primary", pady=10)
        button.pack(side="left", fill="x", expand=True)
        FlatButton(row, "Cancel", self.go_back, kind="secondary", pady=10).pack(
            side="left", padx=(10, 0))
        return button

    def go_back(self):
        self.app.show_screen(WelcomeScreen)


class CreateAccountScreen(FormScreen):
    """Feature 2: open a new account (with live checks while typing)."""

    def __init__(self, parent, app):
        rules = [
            "Name: letters and spaces only, 3 to 50 characters",
            "Opening deposit: at least " + bank.format_money(bank.MINIMUM_INITIAL_DEPOSIT),
            "PIN: exactly " + str(bank.PIN_LENGTH) + " digits, typed twice",
            "Your account number is created for you - write it down",
            "Keep your PIN secret; staff will never ask for it",
            "You must agree to the Terms & Privacy Notice",
        ]
        super().__init__(parent, app, "Create New Account",
                         "Fill in your details. Each box is checked as you type.",
                         "Account rules", rules)
        self.name = self.add_field("Full name", "e.g. Ali Ahmed", on_change=self.check_name,
                                   on_submit=self.submit)
        self.deposit = self.add_field(
            "Opening deposit (" + bank.CURRENCY + ")",
            "Minimum " + bank.format_money(bank.MINIMUM_INITIAL_DEPOSIT),
            allowed="amount", max_length=13, on_change=self.check_deposit, on_submit=self.submit)
        self.pin = self.add_field("Choose a 4-digit PIN", "Digits only", secret=True,
                                  allowed="digits", max_length=bank.PIN_LENGTH,
                                  on_change=self.check_pins, on_submit=self.submit)
        self.confirm = self.add_field("Re-enter PIN to confirm", "", secret=True,
                                      allowed="digits", max_length=bank.PIN_LENGTH,
                                      on_change=self.check_pins, on_submit=self.submit)
        secret_toggle(self.body, [self.pin, self.confirm]).pack(fill="x")

        consent = tk.Frame(self.body, bg=CARD)
        consent.pack(fill="x", pady=(8, 0))
        self.agreed = tk.BooleanVar(value=False)
        tk.Checkbutton(consent, text="I agree to the Terms & Privacy Notice", variable=self.agreed,
                       command=self.consent_changed, bg=CARD, activebackground=CARD, fg=TEXT,
                       font=F_SMALL_BOLD, cursor="hand2", highlightthickness=0).pack(side="left")
        read_link = tk.Label(consent, text="Read it", font=F_SMALL_BOLD, fg=PRIMARY, bg=CARD,
                             cursor="hand2")
        read_link.pack(side="left", padx=4)
        read_link.bind("<Button-1>", lambda event: self.show_notice())
        self.consent_message = tk.Label(self.body, text="", font=F_SMALL, fg=DANGER, bg=CARD,
                                        anchor="w")
        self.consent_message.pack(fill="x")
        self.add_buttons("Create Account", self.submit)
        self.name.focus()

    # Each check returns the clean value, or None (and shows the problem).
    def check_name(self, show_empty=False):
        text = self.name.get()
        if text == "" and not show_empty:
            self.name.reset()
            return None
        name, error = bank.check_name_text(text)
        if error is not None:
            self.name.error(error)
            return None
        self.name.ok("Will be saved as \"" + name + "\"")
        return name

    def check_deposit(self, show_empty=False):
        text = self.deposit.get()
        if text == "" and not show_empty:
            self.deposit.reset()
            return None
        amount, error = bank.check_amount_text(text)
        if error is None:
            error = bank.check_initial_deposit(amount)
        if error is not None:
            self.deposit.error(error)
            return None
        self.deposit.ok("Opening balance: " + bank.format_money(amount))
        return amount

    def check_pins(self, show_empty=False):
        pin, confirm = self.pin.get(), self.confirm.get()
        pin_ok = False
        if pin == "" and not show_empty:
            self.pin.reset()
        elif not bank.is_valid_pin_format(pin):
            self.pin.error("PIN must be exactly 4 digits (0-9) with no letters or spaces.")
        else:
            self.pin.ok("Valid PIN")
            pin_ok = True

        if confirm == "" and not show_empty:
            self.confirm.reset()
            return None
        if pin_ok and confirm == pin:
            self.confirm.ok("PINs match")
            return pin
        if pin_ok or show_empty:
            self.confirm.error("The two PINs do not match. Please try again.")
        return None

    def consent_changed(self):
        if self.agreed.get():
            self.consent_message.config(text=TICK + "Thank you", fg=SUCCESS)
        else:
            self.consent_message.config(text="")

    def show_notice(self):
        """Shows the full Terms & Privacy Notice; 'I Agree' ticks the box."""
        agreed = self.app.show_dialog(
            "Terms & Privacy Notice", "Terms & Privacy Notice",
            "Version " + bank.TERMS_VERSION + ". Please read this before opening an account.",
            buttons=[("I Agree", "success", True), ("Close", "secondary", False)],
            long_text=notice_text())
        if agreed:
            self.agreed.set(True)
            self.consent_changed()

    def submit(self):
        name = self.check_name(show_empty=True)
        amount = self.check_deposit(show_empty=True)
        pin = self.check_pins(show_empty=True)
        for value, field in ((name, self.name), (amount, self.deposit), (pin, self.pin)):
            if value is None:
                field.focus()
                self.banner.show("error", "Please correct the highlighted boxes.")
                return

        if not self.agreed.get():
            self.consent_message.config(text=CROSS + "Please read and tick the box to agree.",
                                        fg=DANGER)
            self.banner.show("error", "You must agree to the Terms & Privacy Notice "
                                      "to open an account.")
            return

        account_number, error = bank.open_account(self.app.accounts, self.app.transactions,
                                                  name, amount, pin, self.agreed.get())
        if error is not None:
            self.app.show_error("Account not created", error)
            return
        self.app.notify("Account " + account_number + " created successfully.", "success")
        self.app.show_screen(AccountCreatedScreen, account_number)


class AccountCreatedScreen(tk.Frame):
    """Shown after a new account is saved: the details the customer must remember."""

    def __init__(self, parent, app, account_number):
        super().__init__(parent, bg=BG)
        self.app = app
        account = app.accounts[account_number]

        holder = tk.Frame(self, bg=BG)
        holder.place(relx=0.5, rely=0.5, anchor="center")
        receipt = build_receipt(holder, "ACCOUNT CREATED SUCCESSFULLY", [
            ("Account Holder", account["name"]),
            ("Account Number", account_number),
            ("Opening Balance", bank.format_money(account["balance"])),
            ("Created On", account["created_at"]),
        ], note="IMPORTANT: Please remember your account number and PIN.\n"
                "You need both to log in.")
        receipt.pack()

        number = tk.Label(holder, text=account_number, font=F_HUGE, fg=PRIMARY,
                          bg=BG)
        number.pack(pady=(14, 0))
        tk.Label(holder, text="Your account number", font=F_SMALL, fg=MUTED, bg=BG).pack()

        row = tk.Frame(holder, bg=BG)
        row.pack(pady=(14, 0))
        FlatButton(row, "Log In Now", lambda: app.show_screen(CustomerLoginScreen,
                                                              account_number)).pack(side="left")
        FlatButton(row, "Copy Account Number", lambda: self.copy(account_number),
                   kind="secondary").pack(side="left", padx=8)
        FlatButton(row, "Back to Home", lambda: app.show_screen(WelcomeScreen),
                   kind="ghost").pack(side="left")
        app.bind_key("<Return>", lambda: app.show_screen(CustomerLoginScreen, account_number))
        app.bind_key("<Escape>", lambda: app.show_screen(WelcomeScreen))

    def copy(self, text):
        self.app.clipboard_clear()
        self.app.clipboard_append(text)
        self.app.notify("Account number " + text + " copied to the clipboard.", "success")


class CustomerLoginScreen(FormScreen):
    """Feature 3: customer login with account locking after 3 wrong PINs."""

    def __init__(self, parent, app, account_number=""):
        super().__init__(parent, app, "Customer Login",
                         "Enter your 6-digit account number and your 4-digit PIN.",
                         "Login help", [
                             "Demo accounts: 100001 / 1234 and 100002 / 5678",
                             "A badly typed PIN (not 4 digits) is not counted",
                             "After " + str(bank.MAX_PIN_ATTEMPTS)
                             + " wrong PINs the account is LOCKED",
                             "Only the administrator can unlock an account",
                         ])
        self.account = self.add_field("Account number", "6 digits, e.g. 100001",
                                      allowed="digits", max_length=6,
                                      on_change=self.check_account, on_submit=self.submit)
        self.pin = self.add_field("PIN", "4 digits", secret=True, allowed="digits",
                                  max_length=bank.PIN_LENGTH, on_submit=self.submit)
        secret_toggle(self.body, [self.pin]).pack(fill="x")
        self.attempts = tk.Label(self.body, text="", font=F_BODY_BOLD, bg=CARD, anchor="w")
        self.attempts.pack(fill="x", pady=(8, 0))
        self.login_button = self.add_buttons("Log In", self.submit)

        if account_number:
            self.account.set(account_number)
            self.pin.focus()
        else:
            self.account.focus()

    def show_attempts(self, account_number):
        """Shows filled / empty dots for the PIN attempts that are left."""
        if account_number not in self.app.accounts:
            self.attempts.config(text="")
            return
        left = bank.MAX_PIN_ATTEMPTS - self.app.accounts[account_number]["failed_attempts"]
        left = max(left, 0)
        dots = "● " * left + "○ " * (bank.MAX_PIN_ATTEMPTS - left)
        colour = SUCCESS if left == bank.MAX_PIN_ATTEMPTS else (WARNING if left > 1 else DANGER)
        self.attempts.config(text="PIN attempts left:  " + dots, fg=colour)

    def check_account(self):
        """Runs while typing: checks the number once all 6 digits are there."""
        number = self.account.get()
        self.banner.hide()
        self.login_button.set_enabled(True)
        if len(number) < 6:
            self.account.reset()
            self.attempts.config(text="")
            return
        error = bank.check_login_account(self.app.accounts, number)
        if error is None:
            self.account.ok("Account found")
            self.show_attempts(number)
            return
        self.account.error(error)
        self.attempts.config(text="")
        if number in self.app.accounts:          # it exists, so it must be locked
            self.show_locked()

    def show_locked(self):
        self.banner.show("error", "This account is LOCKED for security.\n"
                                  "Please contact the administrator to unlock it.")
        self.login_button.set_enabled(False)

    def submit(self):
        if not self.login_button.enabled:
            return
        number = self.account.get()
        error = bank.check_login_account(self.app.accounts, number)
        if error is not None:
            self.account.error(error)
            self.account.focus()
            if number in self.app.accounts:
                self.show_locked()
            return

        result, remaining = bank.try_customer_pin(self.app.accounts, self.app.transactions,
                                                  number, self.pin.get())
        if result == bank.PIN_BAD_FORMAT:
            self.pin.error("PIN must be exactly 4 digits. This try was not counted.")
            self.pin.focus()
        elif result == bank.PIN_OK:
            name = self.app.accounts[number]["name"]
            self.app.notify("Login successful. Welcome, " + name + "!", "success")
            self.app.show_screen(CustomerDashboard, number)
        elif result == bank.PIN_WRONG:
            self.pin.clear()
            self.pin.error("Incorrect PIN. Attempts remaining: " + str(remaining))
            self.pin.focus()
            self.show_attempts(number)
        else:   # PIN_LOCKED
            self.pin.clear()
            self.show_attempts(number)
            self.account.error("This account is LOCKED.")
            self.show_locked()
            self.app.show_dialog(
                "Account Locked", "Account locked",
                "Incorrect PIN entered " + str(bank.MAX_PIN_ATTEMPTS) + " times.\n"
                "Your account has been LOCKED for security.\n"
                "Please contact the administrator to unlock it.", accent=DANGER)


class AdminLoginScreen(FormScreen):
    """Administrator login: 3 tries, then back to the welcome screen."""

    def __init__(self, parent, app):
        super().__init__(parent, app, "Administrator Login",
                         "Sign in to manage accounts and view reports.",
                         "Administrator", [
                             "First-run demo login: admin / admin123",
                             "Change it under Change Admin Password - it is stored "
                             "only as a salted hash",
                             "Every login attempt is recorded in the audit log",
                             "After " + str(bank.MAX_ADMIN_ATTEMPTS)
                             + " failed tries you return to the main menu",
                         ])
        self.failed = 0
        self.username = self.add_field("Username", "", on_submit=self.submit)
        self.password = self.add_field("Password", "", secret=True, on_submit=self.submit)
        secret_toggle(self.body, [self.password], text="Show password").pack(fill="x")
        self.add_buttons("Log In", self.submit)
        self.username.focus()

    def submit(self):
        if bank.admin_login_attempt(self.username.get(), self.password.get()):
            self.app.notify("Administrator login successful.", "success")
            self.app.show_screen(AdminDashboard)
            return
        self.failed = self.failed + 1
        remaining = bank.MAX_ADMIN_ATTEMPTS - self.failed
        if remaining <= 0:
            bank.write_audit("SYSTEM", "ADMIN_LOGIN_BLOCKED",
                             str(bank.MAX_ADMIN_ATTEMPTS) + " failed administrator logins in a row")
            self.app.show_dialog("Login failed", "Too many failed attempts",
                                 "Returning to the main menu.", accent=DANGER)
            self.app.notify("Too many failed administrator login attempts.", "error")
            self.app.show_screen(WelcomeScreen)
            return
        self.password.clear()
        self.banner.show("error", "Invalid username or password. Attempts remaining: "
                         + str(remaining))
        self.password.focus()


# =====================================================================
# SECTION 7: DASHBOARD FRAME (shared by customer and administrator)
# =====================================================================

class NavButton(tk.Frame):
    """One menu item in the dark sidebar, with its shortcut number."""

    def __init__(self, parent, number, text, command):
        super().__init__(parent, bg=NAVY, cursor="hand2")
        self.active = False
        self.strip = tk.Frame(self, bg=NAVY, width=4)
        self.strip.pack(side="left", fill="y")
        self.number = tk.Label(self, text=number, font=F_SMALL, fg=NAVY_TEXT, bg=NAVY, width=3)
        self.number.pack(side="left", padx=(10, 0))
        self.text = tk.Label(self, text=text, font=F_BODY_BOLD, fg=NAVY_TEXT, bg=NAVY,
                             anchor="w", pady=8)
        self.text.pack(side="left", fill="x", expand=True)
        for widget in (self, self.number, self.text):
            widget.bind("<Enter>", lambda event: self.paint(hover=True))
            widget.bind("<Leave>", lambda event: self.paint())
            widget.bind("<Button-1>", lambda event: command())

    def paint(self, hover=False):
        background = NAVY_LIGHT if (self.active or hover) else NAVY
        for widget in (self, self.number, self.text):
            widget.config(bg=background)
        self.text.config(fg="white" if self.active else NAVY_TEXT)
        self.strip.config(bg=GOLD if self.active else background)

    def set_active(self, active):
        self.active = active
        self.paint()


class DashboardScreen(tk.Frame):
    """Sidebar menu on the left, the chosen page on the right."""

    PAGES = []                 # filled in by the customer / admin dashboards
    LOGOUT_TEXT = "Logout"

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.page = None
        self.page_index = 0

        sidebar = tk.Frame(self, bg=NAVY, width=250)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        header = tk.Frame(sidebar, bg=NAVY)
        header.pack(fill="x", padx=20, pady=(22, 10))
        self.build_profile(header)

        tk.Label(sidebar, text="MENU", font=F_TINY, fg=NAVY_TEXT, bg=NAVY,
                 anchor="w").pack(fill="x", padx=24, pady=(14, 4))
        self.nav_buttons = []
        for index, page_class in enumerate(self.PAGES):
            button = NavButton(sidebar, str(index + 1), page_class.MENU_TEXT,
                               lambda i=index: self.open_page(i))
            button.pack(fill="x")
            self.nav_buttons.append(button)
        logout_number = str(len(self.PAGES) + 1)
        NavButton(sidebar, logout_number, self.LOGOUT_TEXT, self.logout).pack(fill="x")
        tk.Label(sidebar, text="Tip: Ctrl + menu number (1-9)", font=F_SMALL, fg=NAVY_TEXT,
                 bg=NAVY).pack(side="bottom", pady=14)

        for index in range(min(len(self.PAGES), 9)):           # Ctrl+1 ... Ctrl+9
            app.bind_key("<Control-Key-" + str(index + 1) + ">",
                         lambda i=index: self.open_page(i))
        if int(logout_number) <= 9:
            app.bind_key("<Control-Key-" + logout_number + ">", self.logout)

        main_area = tk.Frame(self, bg=BG)
        main_area.pack(side="left", fill="both", expand=True)
        top = tk.Frame(main_area, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        top.pack(fill="x")
        titles = tk.Frame(top, bg=CARD)
        titles.pack(side="left", padx=24, pady=12)
        self.title_label = tk.Label(titles, font=F_H1, fg=TEXT, bg=CARD, anchor="w")
        self.title_label.pack(fill="x")
        self.subtitle_label = tk.Label(titles, font=F_SMALL, fg=MUTED, bg=CARD, anchor="w")
        self.subtitle_label.pack(fill="x")
        self.top_right = tk.Frame(top, bg=CARD)
        self.top_right.pack(side="right", padx=24)
        self.build_top_right(self.top_right)

        self.content = tk.Frame(main_area, bg=BG)
        self.content.pack(fill="both", expand=True, padx=26, pady=20)

        app.start_idle_timer(self.timed_out)
        self.open_page(0)

    def build_profile(self, parent):
        pass

    def build_top_right(self, parent):
        pass

    def open_page(self, index, **options):
        """Shows menu page number 'index' (0 = first)."""
        self.page_index = index
        for position, button in enumerate(self.nav_buttons):
            button.set_active(position == index)
        if self.page is not None:
            self.page.destroy()
        page_class = self.PAGES[index]
        self.title_label.config(text=page_class.TITLE)
        self.subtitle_label.config(text=page_class.SUBTITLE)
        self.page = page_class(self.content, self, **options)
        self.page.pack(fill="both", expand=True)
        self.page.focus_first()

    def logout(self):
        pass

    def timed_out(self):
        pass


def avatar(parent, letters, colour, bg=None, size=46):
    bg = NAVY if bg is None else bg
    picture = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0)
    picture.create_oval(1, 1, size - 1, size - 1, fill=colour, outline="")
    picture.create_text(size / 2, size / 2, text=letters, fill="white", font=F_AVATAR)
    return picture


class Page(tk.Frame):
    """Base class for one page of a dashboard."""

    MENU_TEXT = ""
    TITLE = ""
    SUBTITLE = ""

    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=BG)
        self.dashboard = dashboard
        self.app = dashboard.app
        self.accounts = self.app.accounts
        self.transactions = self.app.transactions

    def focus_first(self):
        pass

    def clear(self):
        for child in self.winfo_children():
            child.destroy()


# =====================================================================
# SECTION 8: CUSTOMER DASHBOARD AND PAGES
# =====================================================================

class CustomerPage(Page):
    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.account_number = dashboard.account_number
        self.account = self.accounts[self.account_number]

    def show_receipt(self, title, lines, again_text, note=""):
        """Replaces the page with a receipt and follow-up buttons."""
        self.clear()
        self.dashboard.refresh_balance()
        holder = tk.Frame(self, bg=BG)
        holder.place(relx=0.5, rely=0.5, anchor="center")
        build_receipt(holder, title, lines, note).pack()
        row = tk.Frame(holder, bg=BG)
        row.pack(pady=(14, 0))
        again = lambda: self.dashboard.open_page(self.dashboard.page_index)
        FlatButton(row, again_text, again).pack(side="left")
        FlatButton(row, "Copy Receipt", lambda: self.copy_receipt(title, lines),
                   kind="secondary").pack(side="left", padx=8)
        FlatButton(row, "Back to Balance", lambda: self.dashboard.open_page(0),
                   kind="ghost").pack(side="left")

    def copy_receipt(self, title, lines):
        self.app.clipboard_clear()
        self.app.clipboard_append(receipt_text(title, lines))
        self.app.notify("Receipt copied to the clipboard.", "success")


def amount_chips(parent, field, amounts, maximum=None, bg=None):
    """Quick-amount buttons that fill in the amount box when clicked."""
    bg = CARD if bg is None else bg
    row = tk.Frame(parent, bg=bg)
    row.pack(fill="x", pady=(0, 10))
    tk.Label(row, text="Quick amounts:", font=F_SMALL, fg=MUTED, bg=bg).pack(side="left")
    for amount in amounts:
        chip = FlatButton(row, format(amount, ","), None, kind="chip", font=F_SMALL,
                          padx=10, pady=4)
        chip.command = lambda a=amount: (field.set(str(a)), field.focus())
        chip.pack(side="left", padx=(6, 0))
        if maximum is not None and amount > maximum:
            chip.set_enabled(False)
    return row


class BalancePage(CustomerPage):
    """Feature 5: balance, today's limit, quick actions and recent activity."""

    MENU_TEXT = "Check Balance"
    TITLE = "Balance Enquiry"
    SUBTITLE = "Your account at a glance"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        account = self.account

        hero = tk.Frame(self, bg=PRIMARY)
        hero.pack(fill="x")
        hero_inner = tk.Frame(hero, bg=PRIMARY)
        hero_inner.pack(fill="x", padx=28, pady=20)
        tk.Label(hero_inner, text="AVAILABLE BALANCE", font=F_SMALL_BOLD, fg="#c7d7fe",
                 bg=PRIMARY, anchor="w").pack(fill="x")
        tk.Label(hero_inner, text=bank.format_money(account["balance"]), font=F_MONEY,
                 fg="white", bg=PRIMARY, anchor="w").pack(fill="x")
        tk.Label(hero_inner, text=account["name"] + "   •   Account " + self.account_number
                 + "   •   " + bank.get_status_text(account), font=F_BODY,
                 fg="#dbe4ff", bg=PRIMARY, anchor="w").pack(fill="x", pady=(2, 0))

        withdrawn = bank.get_withdrawn_today(self.transactions, self.account_number)
        remaining = max(bank.DAILY_WITHDRAWAL_LIMIT - withdrawn, 0)
        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", pady=14)
        for column in range(3):
            row.columnconfigure(column, weight=1, uniform="info")

        limit_card, limit = make_card(row, padx=18, pady=14)
        limit_card.grid(row=0, column=0, sticky="nsew")
        tk.Label(limit, text="TODAY'S WITHDRAWAL LIMIT", font=F_TINY, fg=MUTED,
                 bg=CARD, anchor="w").pack(fill="x")
        tk.Label(limit, text=bank.format_money(remaining) + " left", font=F_H2, fg=TEXT,
                 bg=CARD, anchor="w").pack(fill="x", pady=(4, 6))
        used = 100.0 * withdrawn / bank.DAILY_WITHDRAWAL_LIMIT
        style = "Full.Horizontal.TProgressbar" if remaining <= 0 else "Limit.Horizontal.TProgressbar"
        ttk.Progressbar(limit, style=style, maximum=100, value=min(used, 100)).pack(fill="x")
        tk.Label(limit, text=bank.format_money(withdrawn) + " of "
                 + bank.format_money(bank.DAILY_WITHDRAWAL_LIMIT) + " used",
                 font=F_SMALL, fg=MUTED, bg=CARD, anchor="w").pack(fill="x", pady=(4, 0))

        fee_card, fee = make_card(row, padx=18, pady=14)
        fee_card.grid(row=0, column=1, sticky="nsew", padx=12)
        tk.Label(fee, text="TRANSFER FEE", font=F_TINY, fg=MUTED, bg=CARD,
                 anchor="w").pack(fill="x")
        tk.Label(fee, text=bank.format_money(bank.TRANSFER_FEE), font=F_H2, fg=TEXT, bg=CARD,
                 anchor="w").pack(fill="x", pady=(4, 0))
        tk.Label(fee, text="charged per successful transfer", font=F_SMALL, fg=MUTED, bg=CARD,
                 anchor="w").pack(fill="x")

        since_card, since = make_card(row, padx=18, pady=14)
        since_card.grid(row=0, column=2, sticky="nsew")
        tk.Label(since, text="MEMBER SINCE", font=F_TINY, fg=MUTED, bg=CARD,
                 anchor="w").pack(fill="x")
        tk.Label(since, text=account["created_at"][:10], font=F_H2, fg=TEXT, bg=CARD,
                 anchor="w").pack(fill="x", pady=(4, 0))
        tk.Label(since, text=str(len(account["transactions"])) + " transaction(s) so far",
                 font=F_SMALL, fg=MUTED, bg=CARD, anchor="w").pack(fill="x")

        actions = tk.Frame(self, bg=BG)
        actions.pack(fill="x", pady=(0, 14))
        tk.Label(actions, text="Quick actions", font=F_H2, fg=TEXT, bg=BG).pack(side="left")
        for text, index in (("Deposit", 1), ("Withdraw", 2), ("Transfer", 3),
                            ("Mini Statement", 4)):
            FlatButton(actions, text, lambda i=index: dashboard.open_page(i), kind="ghost",
                       padx=14, pady=6).pack(side="left", padx=(10, 0))

        recent_card, recent = make_card(self, padx=18, pady=14)
        recent_card.pack(fill="both", expand=True)
        tk.Label(recent, text="Recent activity", font=F_H2, fg=TEXT, bg=CARD,
                 anchor="w").pack(fill="x", pady=(0, 6))
        records = bank.get_mini_statement(self.accounts, self.transactions, self.account_number)
        if len(records) == 0:
            tk.Label(recent, text="No transactions found.", font=F_BODY, fg=MUTED,
                     bg=CARD, anchor="w").pack(fill="x")
        for record in records[:3]:
            line = tk.Frame(recent, bg=CARD)
            line.pack(fill="x", pady=3)
            money_in = bank.is_money_in(record["type"])
            tk.Label(line, text="▲" if money_in else "▼", font=F_BODY,
                     fg=SUCCESS if money_in else DANGER, bg=CARD, width=2).pack(side="left")
            tk.Label(line, text=friendly_type(record["type"]), font=F_BODY_BOLD, fg=TEXT,
                     bg=CARD, width=18, anchor="w").pack(side="left")
            tk.Label(line, text=record["date"] + " " + record["time"] + "   "
                     + record["description"], font=F_SMALL, fg=MUTED, bg=CARD,
                     anchor="w").pack(side="left", fill="x", expand=True)
            tk.Label(line, text=signed_money(record), font=F_BODY_BOLD,
                     fg=SUCCESS if money_in else DANGER, bg=CARD).pack(side="right")


class AmountPage(CustomerPage):
    """
    Shared layout for Deposit and Withdraw: an amount form on the left,
    a live 'what will happen' summary on the right.
    """

    def build(self, form_title, form_subtitle, field_label, chips, chip_maximum,
              button_text, button_kind):
        self.columnconfigure(0, weight=3, uniform="col")
        self.columnconfigure(1, weight=2, uniform="col")

        form_card, form = make_card(self, padx=26, pady=22)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        card_title(form, form_title, form_subtitle)
        self.banner = Banner(form)
        self.banner.pack(fill="x", pady=(0, 6))
        self.field = Field(form, field_label,
                           "Up to " + bank.format_money(bank.MAX_TRANSACTION_AMOUNT)
                           + " per transaction. Commas are allowed (5,000).",
                           allowed="amount", max_length=13, on_change=self.update_preview,
                           on_submit=self.submit, wrap=460)
        self.field.pack(fill="x", pady=(0, 10))
        amount_chips(form, self.field, chips, chip_maximum)
        row = tk.Frame(form, bg=CARD)
        row.pack(fill="x", pady=(8, 0))
        self.button = FlatButton(row, button_text, self.submit, kind=button_kind, pady=10)
        self.button.pack(side="left")
        FlatButton(row, "Clear", self.field.clear, kind="secondary", pady=10).pack(
            side="left", padx=8)

        side_card, side = make_card(self, padx=22, pady=22)
        side_card.grid(row=0, column=1, sticky="nsew")
        return side

    def focus_first(self):
        self.field.focus()


class DepositPage(AmountPage):
    """Feature 6: deposit money and get a receipt."""

    MENU_TEXT = "Deposit Money"
    TITLE = "Deposit Money"
    SUBTITLE = "Add cash to your account"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        side = self.build("Amount to deposit", "Type an amount or pick a quick amount.",
                          "Amount (" + bank.CURRENCY + ")", [1000, 2000, 5000, 10000, 20000],
                          None, "Deposit", "success")
        card_title(side, "Summary", "Updates as you type")
        self.summary = info_rows(side, [
            ("Current Balance", bank.format_money(self.account["balance"])),
            ("Deposit", "-"),
            ("New Balance", "-"),
        ], value_colours={"Deposit": SUCCESS, "New Balance": PRIMARY})

    def update_preview(self):
        text = self.field.get()
        self.banner.hide()
        self.summary["Deposit"].config(text="-")
        self.summary["New Balance"].config(text="-")
        if text == "":
            self.field.reset()
            return
        amount, error = bank.check_amount_text(text)
        if error is not None:
            self.field.error(error)
            return
        self.field.ok("Valid amount")
        self.summary["Deposit"].config(text="+" + bank.format_money(amount))
        self.summary["New Balance"].config(
            text=bank.format_money(round(self.account["balance"] + amount, 2)))

    def submit(self):
        amount, error = bank.check_amount_text(self.field.get())
        if error is not None:
            self.field.error(error)
            self.field.focus()
            return
        record, error = bank.apply_deposit(self.accounts, self.transactions,
                                           self.account_number, amount)
        if error is not None:
            self.app.show_error("Deposit cancelled", error)
            return
        self.app.notify("Deposit of " + bank.format_money(amount) + " successful.", "success")
        self.show_receipt("DEPOSIT RECEIPT", bank.deposit_receipt_lines(record),
                          "Make Another Deposit")


class WithdrawPage(AmountPage):
    """Feature 7: withdraw money within the balance and the daily limit."""

    MENU_TEXT = "Withdraw Money"
    TITLE = "Withdraw Money"
    SUBTITLE = "Take cash out of your account"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.withdrawn = bank.get_withdrawn_today(self.transactions, self.account_number)
        self.remaining = bank.DAILY_WITHDRAWAL_LIMIT - self.withdrawn
        most = min(self.account["balance"], self.remaining)

        side = self.build("Amount to withdraw",
                          "You can withdraw up to " + bank.format_money(max(most, 0)) + " now.",
                          "Amount (" + bank.CURRENCY + ")", [500, 1000, 2000, 5000, 10000],
                          most, "Withdraw", "primary")
        card_title(side, "Today's limit")
        info_rows(side, [
            ("Available Balance", bank.format_money(self.account["balance"])),
            ("Daily Withdrawal Limit", bank.format_money(bank.DAILY_WITHDRAWAL_LIMIT)),
            ("Withdrawn Today", bank.format_money(self.withdrawn)),
            ("Remaining Limit Today", bank.format_money(max(self.remaining, 0))),
        ])
        used = min(100.0 * self.withdrawn / bank.DAILY_WITHDRAWAL_LIMIT, 100)
        style = "Full.Horizontal.TProgressbar" if self.remaining <= 0 else "Limit.Horizontal.TProgressbar"
        ttk.Progressbar(side, style=style, maximum=100, value=used).pack(fill="x", pady=(12, 4))
        tk.Label(side, text=str(int(used)) + "% of today's limit used", font=F_SMALL, fg=MUTED,
                 bg=CARD, anchor="w").pack(fill="x")
        tk.Frame(side, bg=BORDER, height=1).pack(fill="x", pady=12)
        self.summary = info_rows(side, [("New Balance", "-"), ("Limit Left After", "-")],
                                 value_colours={"New Balance": PRIMARY})

        if self.remaining <= 0:
            self.banner.show("error", "You have reached today's withdrawal limit. "
                                      "Please try again tomorrow.")
            self.field.set_enabled(False)
            self.button.set_enabled(False)

    def update_preview(self):
        text = self.field.get()
        self.summary["New Balance"].config(text="-")
        self.summary["Limit Left After"].config(text="-")
        if text == "":
            self.field.reset()
            return
        amount, error = bank.check_amount_text(text)
        if error is None:
            error = bank.check_withdrawal(self.accounts, self.transactions,
                                          self.account_number, amount)
        if error is not None:
            self.field.error(error)
            return
        self.field.ok("You can withdraw this amount")
        self.summary["New Balance"].config(
            text=bank.format_money(round(self.account["balance"] - amount, 2)))
        self.summary["Limit Left After"].config(text=bank.format_money(self.remaining - amount))

    def submit(self):
        if not self.button.enabled:
            return
        amount, error = bank.check_amount_text(self.field.get())
        if error is None:
            error = bank.check_withdrawal(self.accounts, self.transactions,
                                          self.account_number, amount)
        if error is not None:
            self.field.error(error)
            self.field.focus()
            return
        record, error = bank.apply_withdrawal(self.accounts, self.transactions,
                                              self.account_number, amount)
        if error is not None:
            self.app.show_error("Withdrawal cancelled", error)
            return
        self.app.notify("Withdrawal of " + bank.format_money(amount) + " successful. "
                        "Please collect your cash.", "success")
        self.show_receipt("WITHDRAWAL RECEIPT",
                          bank.withdrawal_receipt_lines(record, self.remaining - amount),
                          "Make Another Withdrawal", note="Please collect your cash.")


class TransferPage(CustomerPage):
    """Feature 8: transfer money to another account (with confirmation)."""

    MENU_TEXT = "Transfer Money"
    TITLE = "Transfer Money"
    SUBTITLE = "Send money to another account (fee " + bank.format_money(bank.TRANSFER_FEE) + ")"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.columnconfigure(0, weight=3, uniform="col")
        self.columnconfigure(1, weight=2, uniform="col")

        form_card, form = make_card(self, padx=26, pady=22)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        card_title(form, "Transfer details",
                   "The recipient's name appears once you type a valid account number.")
        self.recipient = Field(form, "Recipient account number", "6 digits, e.g. 100002",
                               allowed="digits", max_length=6, on_change=self.update_preview,
                               on_submit=self.review, wrap=460)
        self.recipient.pack(fill="x", pady=(0, 10))
        self.amount = Field(form, "Amount (" + bank.CURRENCY + ")",
                            "The fee of " + bank.format_money(bank.TRANSFER_FEE)
                            + " is added on top of this amount.",
                            allowed="amount", max_length=13, on_change=self.update_preview,
                            on_submit=self.review, wrap=460)
        self.amount.pack(fill="x", pady=(0, 10))
        amount_chips(form, self.amount, [500, 1000, 2000, 5000, 10000],
                     self.account["balance"] - bank.TRANSFER_FEE)
        row = tk.Frame(form, bg=CARD)
        row.pack(fill="x", pady=(8, 0))
        FlatButton(row, "Review Transfer", self.review, pady=10).pack(side="left")
        FlatButton(row, "Clear", self.reset_form, kind="secondary", pady=10).pack(
            side="left", padx=8)

        side_card, side = make_card(self, padx=22, pady=22)
        side_card.grid(row=0, column=1, sticky="nsew")
        card_title(side, "Summary", "Updates as you type")
        self.summary = info_rows(side, [
            ("Available Balance", bank.format_money(self.account["balance"])),
            ("Recipient", "-"),
            ("Transfer Amount", "-"),
            ("Transfer Fee", bank.format_money(bank.TRANSFER_FEE)),
            ("Total Deduction", "-"),
            ("Balance After", "-"),
        ], value_colours={"Total Deduction": DANGER, "Balance After": PRIMARY})

    def focus_first(self):
        self.recipient.focus()

    def reset_form(self):
        self.recipient.clear()
        self.amount.clear()
        self.recipient.focus()

    def check_recipient(self, show_empty=False):
        number = self.recipient.get()
        self.summary["Recipient"].config(text="-")
        if (number == "" or len(number) < 6) and not show_empty:
            self.recipient.reset()
            return None
        error = bank.check_transfer_recipient(self.accounts, self.account_number, number)
        if error is not None:
            self.recipient.error(error)
            return None
        name = self.accounts[number]["name"]
        self.recipient.ok("Recipient: " + name)
        self.summary["Recipient"].config(text=name)
        return number

    def check_amount(self, show_empty=False):
        text = self.amount.get()
        for label in ("Transfer Amount", "Total Deduction", "Balance After"):
            self.summary[label].config(text="-")
        if text == "" and not show_empty:
            self.amount.reset()
            return None
        amount, error = bank.check_amount_text(text)
        if error is None:
            error = bank.check_transfer_amount(self.accounts, self.account_number, amount)
        if error is not None:
            self.amount.error(error)
            return None
        total = amount + bank.TRANSFER_FEE
        self.amount.ok("Total to be deducted: " + bank.format_money(total))
        self.summary["Transfer Amount"].config(text=bank.format_money(amount))
        self.summary["Total Deduction"].config(text=bank.format_money(total))
        self.summary["Balance After"].config(
            text=bank.format_money(round(self.account["balance"] - total, 2)))
        return amount

    def update_preview(self):
        self.check_recipient()
        self.check_amount()

    def review(self):
        recipient_number = self.check_recipient(show_empty=True)
        if recipient_number is None:
            self.recipient.focus()
            return
        amount = self.check_amount(show_empty=True)
        if amount is None:
            self.amount.focus()
            return

        confirmed = self.app.ask("Confirm Transfer", "Confirm transfer",
                                 "Please check the details before sending.", rows=[
                                     ("Recipient Name", self.accounts[recipient_number]["name"]),
                                     ("Recipient Account", recipient_number),
                                     ("Transfer Amount", bank.format_money(amount)),
                                     ("Transfer Fee", bank.format_money(bank.TRANSFER_FEE)),
                                     ("Total Deduction",
                                      bank.format_money(amount + bank.TRANSFER_FEE)),
                                 ], confirm_text="Send Money")
        if not confirmed:
            self.app.notify("Transfer cancelled. No money was moved.", "warning")
            return

        sent, fee, error = bank.apply_transfer(self.accounts, self.transactions,
                                               self.account_number, recipient_number, amount)
        if error is not None:
            self.app.show_error("Transfer cancelled", error)
            return
        self.app.notify("Transfer of " + bank.format_money(amount) + " to "
                        + recipient_number + " successful.", "success")
        self.show_receipt("TRANSFER RECEIPT",
                          bank.transfer_receipt_lines(self.accounts, sent, fee, recipient_number),
                          "Make Another Transfer")


class StatementPage(CustomerPage):
    """Feature 9: mini statement (last 5) with an option to see the full history."""

    MENU_TEXT = "Mini Statement"
    TITLE = "Mini Statement"
    SUBTITLE = "Your latest transactions, newest first. Double-click a row for details."

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.full = False

        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", pady=(0, 12))
        tk.Label(top, text="Account " + self.account_number + "   •   "
                 + self.account["name"], font=F_H2, fg=TEXT, bg=BG).pack(side="left")
        self.all_button = FlatButton(top, "Full History", lambda: self.show(True),
                                     kind="ghost", padx=14, pady=6)
        self.all_button.pack(side="right")
        self.mini_button = FlatButton(top, "Last " + str(bank.MINI_STATEMENT_SIZE),
                                      lambda: self.show(False), padx=14, pady=6)
        self.mini_button.pack(side="right", padx=6)

        table_frame, self.tree = make_table(self, [
            ("no", "No.", 50, "center"),
            ("type", "Type", 150, "w"),
            ("amount", "Amount", 140, "e"),
            ("when", "Date & Time", 150, "center"),
            ("description", "Description", 240, "w"),
            ("after", "Balance After", 140, "e"),
            ("id", "Transaction ID", 110, "center"),
        ], height=10)
        table_frame.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self.open_details)

        bottom = tk.Frame(self, bg=BG)
        bottom.pack(fill="x", pady=(12, 0))
        self.count_label = tk.Label(bottom, font=F_SMALL, fg=MUTED, bg=BG)
        self.count_label.pack(side="left")
        tk.Label(bottom, text="Current Balance:  " + bank.format_money(self.account["balance"]),
                 font=F_H2, fg=PRIMARY, bg=BG).pack(side="right")
        self.show(False)

    def show(self, full):
        self.full = full
        self.all_button.set_kind("primary" if full else "ghost")
        self.mini_button.set_kind("ghost" if full else "primary")
        if full:
            records = bank.get_account_transactions(self.accounts, self.transactions,
                                                    self.account_number)
            records = list(reversed(records))
        else:
            records = bank.get_mini_statement(self.accounts, self.transactions,
                                              self.account_number)
        self.tree.delete(*self.tree.get_children())
        for number, record in enumerate(records, start=1):
            tag = "in" if bank.is_money_in(record["type"]) else "out"
            self.tree.insert("", "end", iid=record["transaction_id"], tags=(tag,), values=(
                number, friendly_type(record["type"]), signed_money(record),
                record["date"] + " " + record["time"], record["description"],
                bank.format_money(record["balance_after"]), record["transaction_id"]))
        if len(records) == 0:
            show_table_message(self.tree, "No transactions found.")
        total = len(self.account["transactions"])
        self.count_label.config(text="Showing " + str(len(records)) + " of " + str(total)
                                + " transaction(s)")

    def open_details(self, event):
        transaction_id = self.tree.focus()
        show_transaction_details(self.app, self.transactions, transaction_id)


def show_transaction_details(app, transactions, transaction_id):
    for record in transactions:
        if record["transaction_id"] == transaction_id:
            app.show_dialog("Transaction Details", friendly_type(record["type"]), rows=[
                ("Transaction ID", record["transaction_id"]),
                ("Account Number", record["account_number"]),
                ("Type", record["type"]),
                ("Amount", signed_money(record)),
                ("Date & Time", record["date"] + " " + record["time"]),
                ("Description", record["description"]),
                ("Balance Before", bank.format_money(record["balance_before"])),
                ("Balance After", bank.format_money(record["balance_after"])),
                ("Status", record["status"]),
            ])
            return


class ChangePinPage(CustomerPage):
    """Feature 10: change the PIN after confirming the current one."""

    MENU_TEXT = "Change PIN"
    TITLE = "Change PIN"
    SUBTITLE = "Choose a new 4-digit PIN for your account"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        holder = tk.Frame(self, bg=BG)
        holder.pack(anchor="n", fill="y")
        card, body = make_card(holder, padx=30, pady=24)
        card.pack(anchor="n")
        card_title(body, "Change your PIN",
                   "Your new PIN must be 4 digits and different from your current PIN.")
        self.banner = Banner(body, wrap=400)
        self.banner.pack(fill="x", pady=(0, 6))
        self.current = Field(body, "Current PIN", "", secret=True, allowed="digits",
                             max_length=bank.PIN_LENGTH, on_submit=self.submit, width=34)
        self.current.pack(fill="x", pady=(0, 10))
        self.new = Field(body, "New 4-digit PIN", "", secret=True, allowed="digits",
                         max_length=bank.PIN_LENGTH, on_change=self.check_live,
                         on_submit=self.submit, width=34)
        self.new.pack(fill="x", pady=(0, 10))
        self.confirm = Field(body, "Confirm new PIN", "", secret=True, allowed="digits",
                             max_length=bank.PIN_LENGTH, on_change=self.check_live,
                             on_submit=self.submit, width=34)
        self.confirm.pack(fill="x", pady=(0, 6))
        secret_toggle(body, [self.current, self.new, self.confirm]).pack(fill="x")
        row = tk.Frame(body, bg=CARD)
        row.pack(fill="x", pady=(14, 0))
        FlatButton(row, "Change PIN", self.submit, pady=10).pack(side="left", fill="x",
                                                                 expand=True)
        FlatButton(row, "Clear", self.reset_form, kind="secondary", pady=10).pack(
            side="left", padx=(10, 0))

    def focus_first(self):
        self.current.focus()

    def reset_form(self):
        for field in (self.current, self.new, self.confirm):
            field.clear()
        self.current.focus()

    def check_live(self):
        """Only the format and the match are checked while typing (never the real PIN)."""
        self.banner.hide()
        new, confirm = self.new.get(), self.confirm.get()
        if new == "":
            self.new.reset()
        elif bank.is_valid_pin_format(new):
            self.new.ok("4 digits")
        else:
            self.new.error("New PIN must be exactly 4 digits.")
        if confirm == "":
            self.confirm.reset()
        elif confirm == new:
            self.confirm.ok("PINs match")
        elif len(confirm) == bank.PIN_LENGTH:
            self.confirm.error("PINs do not match.")
        else:
            self.confirm.reset()

    def submit(self):
        # Same order of checks as the console version.
        if not bank.pin_matches(self.account, self.current.get()):
            self.current.clear()
            self.current.error("Current PIN is incorrect. PIN was not changed.")
            self.current.focus()
            return
        self.current.ok("Correct")
        new_pin = self.new.get()
        error = bank.check_new_pin_choice(self.account, new_pin)
        if error is not None:
            self.new.error(error)
            self.new.focus()
            return
        if self.confirm.get() != new_pin:
            self.confirm.error("PINs do not match. PIN was not changed.")
            self.confirm.focus()
            return
        error = bank.apply_pin_change(self.accounts, self.transactions,
                                      self.account_number, new_pin)
        if error is not None:
            self.app.show_error("PIN not changed", error)
            return
        for field in (self.current, self.new, self.confirm):
            field.clear()
        self.banner.show("success", "Your PIN has been changed. "
                                    "Use the new PIN next time you log in.")
        self.app.notify("Your PIN has been changed.", "success")


class DownloadDataPage(CustomerPage):
    """Customer's right of access: see and download all data held about them."""

    MENU_TEXT = "Download My Data"
    TITLE = "Download My Data"
    SUBTITLE = "Your right to see all the personal data the bank holds about you"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.columnconfigure(0, weight=3, uniform="col")
        self.columnconfigure(1, weight=2, uniform="col")
        account = self.account

        left_card, left = make_card(self, padx=26, pady=22)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        card_title(left, "Data we hold about you", "This is everything stored in your record.")
        consent = account.get("consent")
        if consent:
            consent_text = "Version " + consent["terms_version"] + " on " + consent["accepted_at"]
        else:
            consent_text = "Not recorded (opened before consent was added)"
        info_rows(left, [
            ("Full Name", account["name"]),
            ("Account Number", self.account_number),
            ("Balance", bank.format_money(account["balance"])),
            ("Account Status", bank.get_status_text(account)),
            ("Failed PIN Attempts", str(account["failed_attempts"])),
            ("Created On", account["created_at"]),
            ("Terms Accepted", consent_text),
            ("Transactions", str(len(account["transactions"])) + " record(s)"),
            ("PIN", "Stored only as a salted hash - never exported"),
        ], value_colours={"PIN": SUCCESS})
        self.banner = Banner(left)
        self.banner.pack(fill="x", pady=(14, 0))
        row = tk.Frame(left, bg=CARD)
        row.pack(fill="x", pady=(12, 0))
        FlatButton(row, "Download My Data", self.download, kind="success", pady=10).pack(
            side="left")
        self.open_button = FlatButton(row, "Open Folder", self.open_folder, kind="secondary",
                                      pady=10)

        right_card, right = make_card(self, padx=22, pady=22)
        right_card.grid(row=0, column=1, sticky="nsew")
        card_title(right, "Privacy notice", "How your data is used and protected")
        for line in bank.PRIVACY_NOTICE:
            tk.Label(right, text="\u2022 " + line, font=F_SMALL, fg=TEXT, bg=CARD, anchor="w",
                     justify="left", wraplength=290).pack(fill="x", pady=3)

    def download(self):
        path, error = bank.export_customer_data(self.accounts, self.transactions,
                                                self.account_number)
        if error is not None:
            self.banner.show("error", error)
            return
        self.banner.show("success", TICK + "Your data was saved to:\n" + path)
        self.open_button.pack(side="left", padx=8)
        self.app.notify("Your data was downloaded to the exports folder.", "success")

    def open_folder(self):
        try:
            os.startfile(bank.EXPORT_FOLDER)        # Windows: opens File Explorer
        except (AttributeError, OSError):
            self.app.notify("Your file is in: " + bank.EXPORT_FOLDER)


class CustomerDashboard(DashboardScreen):
    """Feature 4: the customer menu."""

    PAGES = [BalancePage, DepositPage, WithdrawPage, TransferPage, StatementPage, ChangePinPage,
             DownloadDataPage]
    LOGOUT_TEXT = "Logout"

    def __init__(self, parent, app, account_number):
        self.account_number = account_number
        super().__init__(parent, app)

    def build_profile(self, parent):
        account = self.app.accounts[self.account_number]
        initials = "".join(word[0] for word in account["name"].split()[:2]).upper()
        avatar(parent, initials, PRIMARY).pack(anchor="w")
        tk.Label(parent, text="Welcome,", font=F_SMALL, fg=NAVY_TEXT, bg=NAVY,
                 anchor="w").pack(fill="x", pady=(10, 0))
        tk.Label(parent, text=account["name"], font=F_H2, fg="white", bg=NAVY, anchor="w",
                 wraplength=210, justify="left").pack(fill="x")
        tk.Label(parent, text="Account " + self.account_number, font=F_SMALL, fg=GOLD,
                 bg=NAVY, anchor="w").pack(fill="x")

    def build_top_right(self, parent):
        tk.Label(parent, text="AVAILABLE BALANCE", font=F_TINY, fg=MUTED,
                 bg=CARD, anchor="e").pack(fill="x")
        self.balance_label = tk.Label(parent, font=F_H2, fg=PRIMARY, bg=CARD, anchor="e")
        self.balance_label.pack(fill="x")
        self.refresh_balance()

    def refresh_balance(self):
        balance = self.app.accounts[self.account_number]["balance"]
        self.balance_label.config(text=bank.format_money(balance))

    def logout(self):
        if self.app.ask("Logout", "Log out?", "You will return to the welcome screen.",
                        confirm_text="Logout"):
            self.app.notify("You have been logged out. Thank you for banking with us!",
                            "success")
            self.app.show_screen(WelcomeScreen)

    def timed_out(self):
        self.app.notify("You were logged out after " + str(IDLE_TIMEOUT_SECONDS // 60)
                        + " minutes without activity, to keep your account safe.", "warning")
        self.app.show_screen(WelcomeScreen)


# =====================================================================
# SECTION 9: ADMINISTRATOR DASHBOARD AND PAGES
# =====================================================================

def unlock_with_confirmation(app, account_number):
    """Asks the admin to confirm, then unlocks. Returns True if unlocked."""
    account = app.accounts.get(account_number)
    if account is not None and account["is_locked"]:
        if not app.ask("Unlock Account", "Unlock account " + account_number + "?",
                       "The customer will be able to log in again.", rows=[
                           ("Customer Name", account["name"]),
                           ("Failed PIN Tries", str(account["failed_attempts"])),
                           ("Balance", bank.format_money(account["balance"])),
                       ], confirm_text="Unlock", kind="success"):
            return False
    unlocked, message = bank.apply_unlock(app.accounts, app.transactions, account_number)
    if unlocked:
        app.notify(message, "success")
    elif account is not None and not account["is_locked"]:
        app.notify(message, "warning")             # already active
    elif account is None:
        app.notify(message, "error")               # not found
    else:
        app.show_error("Account still locked", message)   # saving failed
    return unlocked


class AllAccountsPage(Page):
    """Admin 1: every account in a searchable, sortable table (no PINs)."""

    MENU_TEXT = "View All Accounts"
    TITLE = "All Accounts"
    SUBTITLE = "Search, sort (click a column heading) and double-click for details"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        total, active, locked = bank.count_accounts(self.accounts)
        stat_row(self, [
            ("Total Accounts", str(total), "registered", PRIMARY),
            ("Active", str(active), "can log in", SUCCESS),
            ("Locked", str(locked), "need unlocking", DANGER),
            ("Total Deposits", bank.format_money(bank.get_total_money(self.accounts)),
             "all balances", WARNING),
        ])

        tools = tk.Frame(self, bg=BG)
        tools.pack(fill="x", pady=(0, 10))
        tk.Label(tools, text="Search:", font=F_BODY_BOLD, fg=TEXT, bg=BG).pack(side="left")
        self.search = tk.StringVar()
        entry = tk.Entry(tools, textvariable=self.search, font=F_BODY, width=28, relief="flat",
                         highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=PRIMARY)
        entry.pack(side="left", padx=8, ipady=5)
        self.search_entry = entry
        tk.Label(tools, text="Status:", font=F_BODY_BOLD, fg=TEXT, bg=BG).pack(
            side="left", padx=(10, 0))
        self.status = ttk.Combobox(tools, values=["All", "Active", "Locked"], width=10,
                                   state="readonly", font=F_BODY)
        self.status.set("All")
        self.status.pack(side="left", padx=8)
        self.search.trace_add("write", lambda *ignored: self.refresh())
        self.status.bind("<<ComboboxSelected>>", lambda event: self.refresh())

        self.unlock_button = FlatButton(tools, "Unlock Selected", self.unlock_selected,
                                        kind="success", padx=14, pady=6)
        self.unlock_button.pack(side="right")
        self.details_button = FlatButton(tools, "View Details", self.view_selected,
                                         kind="ghost", padx=14, pady=6)
        self.details_button.pack(side="right", padx=8)

        table_frame, self.tree = make_table(self, [
            ("number", "Account No", 95, "center"),
            ("name", "Name", 200, "w"),
            ("balance", "Balance", 140, "e"),
            ("status", "Status", 80, "center"),
            ("failed", "Failed PINs", 100, "center"),
            ("created", "Created On", 150, "center"),
            ("count", "Transactions", 100, "center"),
        ], height=8)
        table_frame.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", lambda event: self.update_buttons())
        self.tree.bind("<Double-1>", lambda event: self.view_selected())
        self.footer = tk.Label(self, font=F_SMALL, fg=MUTED, bg=BG, anchor="w")
        self.footer.pack(fill="x", pady=(8, 0))
        self.refresh()

    def focus_first(self):
        self.search_entry.focus_set()

    def refresh(self):
        text = self.search.get().strip().lower()
        status = self.status.get().upper()
        self.tree.delete(*self.tree.get_children())
        shown = 0
        for account_number, account in self.accounts.items():
            if text and text not in account_number and text not in account["name"].lower():
                continue
            if status != "ALL" and bank.get_status_text(account) != status:
                continue
            tags = ("locked",) if account["is_locked"] else ()
            self.tree.insert("", "end", iid=account_number, tags=tags,
                             values=account_table_row(account_number, account))
            shown = shown + 1
        if len(self.accounts) == 0:
            show_table_message(self.tree, "No accounts found.")
        elif shown == 0:
            show_table_message(self.tree, "No accounts match your search.")
        self.footer.config(text="Showing " + str(shown) + " of " + str(len(self.accounts))
                           + " account(s).  Total accounts: " + str(len(self.accounts)))
        self.update_buttons()

    def selected(self):
        selection = self.tree.selection()
        if selection and selection[0] in self.accounts:
            return selection[0]
        return None

    def update_buttons(self):
        number = self.selected()
        self.details_button.set_enabled(number is not None)
        self.unlock_button.set_enabled(number is not None and self.accounts[number]["is_locked"])

    def view_selected(self):
        number = self.selected()
        if number is not None:
            self.dashboard.open_page(1, account_number=number)

    def unlock_selected(self):
        number = self.selected()
        if number is not None and unlock_with_confirmation(self.app, number):
            self.dashboard.open_page(0)


class SearchAccountPage(Page):
    """Admin 2: full details of one account (never the PIN) and its history."""

    MENU_TEXT = "Search Account"
    TITLE = "Search Account"
    SUBTITLE = "Look up an account by its 6-digit number"

    def __init__(self, parent, dashboard, account_number=""):
        super().__init__(parent, dashboard)
        bar_card, bar = make_card(self, padx=20, pady=14)
        bar_card.pack(fill="x", pady=(0, 14))
        self.field = Field(bar, "Account number", "Press Enter or click Search",
                           allowed="digits", max_length=6, on_submit=self.search, width=20)
        self.field.pack(side="left")
        FlatButton(bar, "Search", self.search, padx=20, pady=8).pack(
            side="left", padx=12, anchor="s", pady=(0, 18))
        tk.Label(bar, text="Known accounts: " + (", ".join(list(self.accounts)[:8]) or "none")
                 + (" ..." if len(self.accounts) > 8 else ""), font=F_SMALL, fg=MUTED,
                 bg=CARD, wraplength=360, justify="left").pack(side="right", anchor="s",
                                                              pady=(0, 18))
        self.results = tk.Frame(self, bg=BG)
        self.results.pack(fill="both", expand=True)
        if account_number:
            self.field.set(account_number)
            self.search()
        else:
            self.empty_message("Enter an account number above to see its details.")

    def focus_first(self):
        self.field.focus()

    def empty_message(self, text, colour=MUTED):
        for child in self.results.winfo_children():
            child.destroy()
        tk.Label(self.results, text=text, font=F_H2, fg=colour, bg=BG).pack(pady=40)

    def search(self):
        number = self.field.get()
        if number not in self.accounts:
            self.field.error("No account found with number '" + number + "'.")
            self.empty_message("No account found with number '" + number + "'.", DANGER)
            return
        self.field.ok("Account found")
        bank.write_audit(bank.get_admin_username(), "SEARCH_ACCOUNT",
                         "Viewed details of account " + number)
        for child in self.results.winfo_children():
            child.destroy()
        account = self.accounts[number]
        status = bank.get_status_text(account)

        self.results.columnconfigure(1, weight=1)
        details_card, details = make_card(self.results, padx=22, pady=18)
        details_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self.results.rowconfigure(0, weight=1)
        head = tk.Frame(details, bg=CARD)
        head.pack(fill="x", pady=(0, 10))
        initials = "".join(word[0] for word in account["name"].split()[:2]).upper()
        avatar(head, initials, DANGER if account["is_locked"] else PRIMARY, bg=CARD).pack(
            side="left")
        tk.Label(head, text=account["name"], font=F_H2, fg=TEXT, bg=CARD).pack(
            side="left", padx=10)
        tk.Label(head, text=status, font=F_SMALL, padx=8, pady=2,
                 fg=DANGER if account["is_locked"] else SUCCESS,
                 bg=DANGER_SOFT if account["is_locked"] else SUCCESS_SOFT).pack(side="right")
        info_rows(details, [
            ("Account Number", number),
            ("Customer Name", account["name"]),
            ("Balance", bank.format_money(account["balance"])),
            ("Account Status", status),
            ("Failed PIN Tries", str(account["failed_attempts"])),
            ("Created On", account["created_at"]),
            ("Transaction Count", str(len(account["transactions"]))),
        ], value_colours={"Account Status": DANGER if account["is_locked"] else SUCCESS})
        if account["is_locked"]:
            FlatButton(details, "Unlock This Account", lambda: self.unlock(number),
                       kind="success").pack(fill="x", pady=(14, 0))

        history_card, history = make_card(self.results, padx=16, pady=14)
        history_card.grid(row=0, column=1, sticky="nsew")
        tk.Label(history, text="Transaction history (newest first)", font=F_H2, fg=TEXT,
                 bg=CARD, anchor="w").pack(fill="x", pady=(0, 8))
        table_frame, tree = make_table(history, [
            ("id", "ID", 90, "w"),
            ("type", "Type", 120, "w"),
            ("amount", "Amount", 120, "e"),
            ("when", "Date & Time", 135, "center"),
        ], height=7)
        table_frame.pack(fill="both", expand=True)
        records = list(reversed(bank.get_account_transactions(self.accounts, self.transactions,
                                                              number)))
        for record in records:
            tag = "in" if bank.is_money_in(record["type"]) else "out"
            tree.insert("", "end", iid=record["transaction_id"], tags=(tag,), values=(
                record["transaction_id"], friendly_type(record["type"]), signed_money(record),
                record["date"] + " " + record["time"]))
        if len(records) == 0:
            show_table_message(tree, "No transactions found.")
        tree.bind("<Double-1>", lambda event: show_transaction_details(
            self.app, self.transactions, tree.focus()))

    def unlock(self, number):
        if unlock_with_confirmation(self.app, number):
            self.dashboard.open_page(1, account_number=number)


class AccountsReportPage(Page):
    """Admin 3: total, active and locked accounts."""

    MENU_TEXT = "Total Accounts Report"
    TITLE = "Total Accounts Report"
    SUBTITLE = "How many accounts are active or locked"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        total, active, locked = bank.count_accounts(self.accounts)
        stat_row(self, [
            ("Total Accounts", str(total), "all customer accounts", PRIMARY),
            ("Active Accounts", str(active), "can log in", SUCCESS),
            ("Locked Accounts", str(locked), "blocked after wrong PINs", DANGER),
        ])

        share_card, share = make_card(self, padx=22, pady=18)
        share_card.pack(fill="x", pady=(0, 14))
        percent = 100.0 * active / total if total else 0
        tk.Label(share, text="Active accounts: " + format(percent, ".0f") + "%", font=F_H2,
                 fg=TEXT, bg=CARD, anchor="w").pack(fill="x")
        ttk.Progressbar(share, style="Good.Horizontal.TProgressbar", maximum=100,
                        value=percent).pack(fill="x", pady=(8, 4))
        tk.Label(share, text="Green = active, red = locked", font=F_SMALL, fg=MUTED, bg=CARD,
                 anchor="w").pack(fill="x")

        locked_card, body = make_card(self, padx=22, pady=18)
        locked_card.pack(fill="both", expand=True)
        card_title(body, "Locked accounts")
        locked_accounts = [n for n, a in self.accounts.items() if a["is_locked"]]
        if len(locked_accounts) == 0:
            tk.Label(body, text=TICK + "No locked accounts. All customers can log in.",
                     font=F_BODY_BOLD, fg=SUCCESS, bg=CARD, anchor="w").pack(fill="x")
        for number in locked_accounts:
            line = tk.Frame(body, bg=CARD)
            line.pack(fill="x", pady=3)
            tk.Label(line, text=number + "   " + self.accounts[number]["name"], font=F_BODY_BOLD,
                     fg=TEXT, bg=CARD).pack(side="left")
            FlatButton(line, "Unlock", lambda n=number: self.unlock(n), kind="success",
                       font=F_SMALL, padx=12, pady=3).pack(side="right")

    def unlock(self, number):
        if unlock_with_confirmation(self.app, number):
            self.dashboard.open_page(2)


class TotalMoneyPage(Page):
    """Admin 4: total of all customer balances."""

    MENU_TEXT = "Total Money in Bank"
    TITLE = "Total Money in Bank"
    SUBTITLE = "Sum of every customer's balance (educational report)"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        total_money = bank.get_total_money(self.accounts)
        count = len(self.accounts)
        average = total_money / count if count else 0

        hero = tk.Frame(self, bg=NAVY)
        hero.pack(fill="x", pady=(0, 14))
        inner = tk.Frame(hero, bg=NAVY)
        inner.pack(fill="x", padx=28, pady=22)
        tk.Label(inner, text="TOTAL CUSTOMER DEPOSITS", font=F_SMALL_BOLD, fg=GOLD,
                 bg=NAVY, anchor="w").pack(fill="x")
        tk.Label(inner, text=bank.format_money(total_money), font=F_MONEY, fg="white", bg=NAVY,
                 anchor="w").pack(fill="x")
        tk.Label(inner, text="Held in " + str(count) + " account(s)", font=F_BODY,
                 fg=NAVY_TEXT, bg=NAVY, anchor="w").pack(fill="x")

        stat_row(self, [
            ("Number of Accounts", str(count), "", PRIMARY),
            ("Average Balance", bank.format_money(round(average, 2)), "per account", SUCCESS),
        ])

        tk.Label(self, text="Accounts by balance (largest first)", font=F_H2, fg=TEXT, bg=BG,
                 anchor="w").pack(fill="x", pady=(0, 6))
        table_frame, tree = make_table(self, [
            ("rank", "#", 50, "center"),
            ("number", "Account No", 110, "center"),
            ("name", "Name", 240, "w"),
            ("balance", "Balance", 160, "e"),
            ("share", "Share of Total", 120, "e"),
        ], height=6)
        table_frame.pack(fill="both", expand=True)
        ranked = sorted(self.accounts.items(), key=lambda item: item[1]["balance"], reverse=True)
        for rank, (number, account) in enumerate(ranked, start=1):
            share = 100.0 * account["balance"] / total_money if total_money else 0
            tree.insert("", "end", values=(rank, number, account["name"],
                                           bank.format_money(account["balance"]),
                                           format(share, ".1f") + "%"))
        if count == 0:
            show_table_message(tree, "No accounts found.")


class TransactionReportPage(Page):
    """Admin 5: counts and totals of each transaction type, plus the full log."""

    MENU_TEXT = "Transaction Report"
    TITLE = "Transaction Report"
    SUBTITLE = "Summary by type and the complete transaction log"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        summary = bank.summarize_transactions(self.transactions)
        stat_row(self, [
            ("Total Transaction Records", str(len(self.transactions)), "", PRIMARY),
            ("Transfers", str(summary["TRANSFER_SENT"][0]),
             bank.format_money(summary["TRANSFER_SENT"][1]) + " moved", WARNING),
            ("Total Transfer Fees Collected", bank.format_money(summary["TRANSFER_FEE"][1]),
             str(summary["TRANSFER_FEE"][0]) + " fee(s)", SUCCESS),
        ])

        table_frame, tree = make_table(self, [
            ("type", "Type", 220, "w"),
            ("count", "Count", 100, "center"),
            ("total", "Total Amount", 200, "e"),
        ], height=5)
        table_frame.pack(fill="x", pady=(0, 14))
        for label, transaction_type in bank.REPORT_ROWS:
            count, total = summary[transaction_type]
            tree.insert("", "end", values=(label, count, bank.format_money(total)))

        tools = tk.Frame(self, bg=BG)
        tools.pack(fill="x", pady=(0, 8))
        tk.Label(tools, text="All transactions", font=F_H2, fg=TEXT, bg=BG).pack(side="left")
        self.account_filter = tk.StringVar()
        entry = tk.Entry(tools, textvariable=self.account_filter, font=F_BODY, width=14,
                         relief="flat", highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=PRIMARY)
        entry.pack(side="right", ipady=4)
        tk.Label(tools, text="Account:", font=F_BODY_BOLD, fg=TEXT, bg=BG).pack(
            side="right", padx=(12, 6))
        types = ["All types"] + sorted(set(record["type"] for record in self.transactions))
        self.type_filter = ttk.Combobox(tools, values=types, state="readonly", width=20,
                                        font=F_BODY)
        self.type_filter.set("All types")
        self.type_filter.pack(side="right")
        tk.Label(tools, text="Type:", font=F_BODY_BOLD, fg=TEXT, bg=BG).pack(
            side="right", padx=(0, 6))
        self.account_filter.trace_add("write", lambda *ignored: self.refresh())
        self.type_filter.bind("<<ComboboxSelected>>", lambda event: self.refresh())

        log_frame, self.log = make_table(self, TRANSACTION_COLUMNS, height=6)
        log_frame.pack(fill="both", expand=True)
        self.log.bind("<Double-1>", lambda event: show_transaction_details(
            self.app, self.transactions, self.log.focus()))
        self.refresh()

    def refresh(self):
        wanted_type = self.type_filter.get()
        wanted_account = self.account_filter.get().strip()
        records = []
        for record in reversed(self.transactions):        # newest first
            if wanted_type != "All types" and record["type"] != wanted_type:
                continue
            if wanted_account and wanted_account not in record["account_number"]:
                continue
            records.append(record)
        fill_transaction_table(self.log, records, "No transactions match the filters.")


class UnlockPage(Page):
    """Admin 6: unlock locked customer accounts."""

    MENU_TEXT = "Unlock Account"
    TITLE = "Unlock Customer Account"
    SUBTITLE = "Unlocking also resets the failed PIN attempts to 0"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.columnconfigure(0, weight=3, uniform="col")
        self.columnconfigure(1, weight=2, uniform="col")
        self.rowconfigure(0, weight=1)

        list_card, body = make_card(self, padx=20, pady=18)
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        card_title(body, "Locked accounts", "Select an account and click Unlock Selected.")
        table_frame, self.tree = make_table(body, [
            ("number", "Account No", 95, "center"),
            ("name", "Name", 180, "w"),
            ("failed", "Failed Tries", 90, "center"),
            ("balance", "Balance", 130, "e"),
        ], height=8)
        table_frame.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", lambda event: self.update_button())
        self.tree.bind("<Double-1>", lambda event: self.unlock_selected())
        self.unlock_button = FlatButton(body, "Unlock Selected", self.unlock_selected,
                                        kind="success", pady=9)
        self.unlock_button.pack(fill="x", pady=(12, 0))

        manual_card, manual = make_card(self, padx=22, pady=18)
        manual_card.grid(row=0, column=1, sticky="new")
        card_title(manual, "Unlock by number", "Type the account number the customer gives you.")
        self.field = Field(manual, "Account number", "6 digits", allowed="digits",
                           max_length=6, on_submit=self.unlock_typed, wrap=300)
        self.field.pack(fill="x", pady=(0, 12))
        FlatButton(manual, "Unlock", self.unlock_typed, kind="success", pady=9).pack(fill="x")
        self.refresh()

    def focus_first(self):
        self.field.focus()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for number, account in self.accounts.items():
            if account["is_locked"]:
                self.tree.insert("", "end", iid=number, tags=("locked",), values=(
                    number, account["name"], account["failed_attempts"],
                    bank.format_money(account["balance"])))
        if len(self.tree.get_children()) == 0:
            show_table_message(self.tree, "No locked accounts.")
        self.update_button()

    def update_button(self):
        selection = self.tree.selection()
        self.unlock_button.set_enabled(bool(selection) and selection[0] in self.accounts)

    def unlock_selected(self):
        selection = self.tree.selection()
        if selection and selection[0] in self.accounts:
            if unlock_with_confirmation(self.app, selection[0]):
                self.refresh()

    def unlock_typed(self):
        number = self.field.get()
        if number == "":
            self.field.error("Please enter an account number.")
            return
        if number not in self.accounts:
            self.field.error("No account found with number '" + number + "'.")
            return
        if not self.accounts[number]["is_locked"]:
            self.field.error("Account " + number + " is already ACTIVE. Nothing to unlock.")
            return
        if unlock_with_confirmation(self.app, number):
            self.field.clear()
            self.refresh()


class SuspiciousActivityPage(Page):
    """Admin 7: possible fraud or misuse found by simple automatic rules."""

    MENU_TEXT = "Suspicious Activity"
    TITLE = "Suspicious Activity Report"
    SUBTITLE = "Possible fraud or misuse found by automatic rules. Double-click to open the account."

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.alerts = bank.find_suspicious_activity(self.accounts, self.transactions)
        count = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for alert in self.alerts:
            count[alert["severity"]] = count[alert["severity"]] + 1
        stat_row(self, [
            ("High", str(count["HIGH"]), "act now", DANGER),
            ("Medium", str(count["MEDIUM"]), "review", WARNING),
            ("Low", str(count["LOW"]), "keep an eye on", PRIMARY),
            ("Checked", str(len(self.transactions)), "transactions, "
             + str(len(self.accounts)) + " accounts", SUCCESS),
        ])
        rules = ("Rules:  one transaction of " + bank.format_money(bank.LARGE_TRANSACTION_ALERT)
                 + " or more  \u2022  " + str(bank.RAPID_TRANSFER_COUNT) + "+ transfers within "
                 + str(bank.RAPID_TRANSFER_MINUTES) + " minutes  \u2022  a payment leaving under "
                 + str(bank.DRAIN_PERCENT_LEFT) + "% of the balance  \u2022  locked accounts  "
                 "\u2022  failed PIN attempts")
        tk.Label(self, text=rules, font=F_SMALL, fg=MUTED, bg=BG, anchor="w", justify="left",
                 wraplength=820).pack(fill="x", pady=(0, 8))

        table_frame, self.tree = make_table(self, [
            ("severity", "Level", 70, "center"),
            ("rule", "Rule", 170, "w"),
            ("account", "Account", 80, "center"),
            ("details", "Details", 380, "w"),
            ("when", "When", 140, "center"),
        ], height=9)
        table_frame.pack(fill="both", expand=True)
        self.tree.tag_configure("HIGH", foreground=DANGER, background=DANGER_SOFT)
        self.tree.tag_configure("MEDIUM", foreground=WARNING, background=WARNING_SOFT)
        self.tree.tag_configure("LOW", foreground=PRIMARY)
        for index, alert in enumerate(self.alerts):
            self.tree.insert("", "end", iid=str(index), tags=(alert["severity"],), values=(
                alert["severity"], alert["rule"], alert["account_number"], alert["details"],
                alert["when"] or "Now"))
        if len(self.alerts) == 0:
            show_table_message(self.tree, "No suspicious activity found.")
        self.tree.bind("<Double-1>", lambda event: self.open_account())

    def open_account(self):
        selection = self.tree.selection()
        if selection:
            number = self.tree.set(selection[0], "account")
            if number in self.accounts:
                self.dashboard.open_page(1, account_number=number)


class FinancialStatementsPage(Page):
    """Admin 8: balance sheet, income statement and cash flow (PPIT Ch. 6-7)."""

    MENU_TEXT = "Financial Statements"
    TITLE = "Bank Financial Statements"
    SUBTITLE = "Worked out from the transaction records (educational, simplified)"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        report = bank.build_financial_statements(self.accounts, self.transactions)
        money = bank.format_money
        self.balanced = abs(report["difference"]) < 0.005

        check = Banner(self, bg=BG, wrap=860)
        check.pack(fill="x", pady=(0, 12))
        if self.balanced:
            check.show("success", TICK + "The balance sheet balances:  Assets "
                       + money(report["cash_held"]) + "  =  Liabilities "
                       + money(report["customer_deposits"]) + "  +  Equity "
                       + money(report["retained_earnings"]))
        else:
            check.show("error", CROSS + "The balance sheet does NOT balance. Difference: "
                       + money(report["difference"]) + " (the data files may have been edited "
                       "by hand).")

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", pady=(0, 12))
        row.columnconfigure(0, weight=1, uniform="fin")
        row.columnconfigure(1, weight=1, uniform="fin")

        sheet_card, sheet = make_card(row, padx=22, pady=16)
        sheet_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        card_title(sheet, "Balance Sheet", "As at " + report["as_at"])
        for heading, rows in (
                ("ASSETS", [("Cash held by the bank", money(report["cash_held"]))]),
                ("LIABILITIES", [("Customer deposits (owed to customers)",
                                  money(report["customer_deposits"]))]),
                ("EQUITY", [("Retained earnings (fee income)",
                             money(report["retained_earnings"]))])):
            tk.Label(sheet, text=heading, font=F_TINY, fg=MUTED, bg=CARD, anchor="w").pack(
                fill="x", pady=(4, 0))
            info_rows(sheet, rows)
        tk.Frame(sheet, bg=BORDER, height=1).pack(fill="x", pady=8)
        info_rows(sheet, [("Liabilities + Equity", money(report["liabilities_and_equity"]))],
                  value_colours={"Liabilities + Equity": PRIMARY})

        income_card, income = make_card(row, padx=22, pady=16)
        income_card.grid(row=0, column=1, sticky="nsew")
        card_title(income, "Income Statement", "All time")
        info_rows(income, [("Transfer fee income", money(report["fee_income"])),
                           ("Expenses (none in this simulation)", money(report["expenses"]))])
        tk.Frame(income, bg=BORDER, height=1).pack(fill="x", pady=8)
        info_rows(income, [("Net Profit", money(report["net_profit"]))],
                  value_colours={"Net Profit": SUCCESS})
        tk.Label(income, text="CASH FLOW STATEMENT", font=F_TINY, fg=MUTED, bg=CARD,
                 anchor="w").pack(fill="x", pady=(12, 0))
        info_rows(income, [("Cash in (opening deposits + deposits)", money(report["cash_in"])),
                           ("Cash out (withdrawals)", money(report["cash_out"])),
                           ("Net cash flow", money(report["net_cash_flow"]))],
                  value_colours={"Net cash flow": PRIMARY})

        tk.Label(self, text="Month by month", font=F_H2, fg=TEXT, bg=BG, anchor="w").pack(
            fill="x", pady=(0, 6))
        table_frame, tree = make_table(self, [
            ("month", "Month", 90, "center"),
            ("in", "Cash In", 150, "e"),
            ("out", "Cash Out", 150, "e"),
            ("net", "Net Cash Flow", 150, "e"),
            ("fees", "Fee Income", 120, "e"),
            ("count", "Transactions", 100, "center"),
        ], height=4)
        table_frame.pack(fill="both", expand=True)
        for month, values in report["monthly"]:
            tree.insert("", "end", values=(month, money(values["cash_in"]),
                                           money(values["cash_out"]),
                                           money(round(values["cash_in"] - values["cash_out"], 2)),
                                           money(values["fees"]), values["count"]))
        if len(report["monthly"]) == 0:
            show_table_message(tree, "No transactions yet.")


class AuditLogPage(Page):
    """Admin 9: who did what, and when (accountability)."""

    MENU_TEXT = "Audit Log"
    TITLE = "Audit Log"
    SUBTITLE = "Entries are only ever added - the program cannot edit or delete them"

    PROBLEM_ACTIONS = ("ADMIN_LOGIN_FAILED", "ADMIN_LOGIN_BLOCKED", "ACCOUNT_LOCKED",
                       "ADMIN_PASSWORD_CHANGE_FAILED")

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        self.entries = bank.read_audit_log()
        actions = [entry["action"] for entry in self.entries]
        failed = sum(1 for action in actions if action in self.PROBLEM_ACTIONS)
        stat_row(self, [
            ("Entries", str(len(self.entries)), "in audit_log.json", PRIMARY),
            ("Admin Logins", str(actions.count("ADMIN_LOGIN")), "successful", SUCCESS),
            ("Security Warnings", str(failed), "failed logins and locks", DANGER),
            ("Record Views", str(actions.count("SEARCH_ACCOUNT")), "customer records opened",
             WARNING),
        ])

        tools = tk.Frame(self, bg=BG)
        tools.pack(fill="x", pady=(0, 10))
        tk.Label(tools, text="Action:", font=F_BODY_BOLD, fg=TEXT, bg=BG).pack(side="left")
        self.action = ttk.Combobox(tools, values=["All actions"] + sorted(set(actions)),
                                   state="readonly", width=28, font=F_BODY)
        self.action.set("All actions")
        self.action.pack(side="left", padx=8)
        tk.Label(tools, text="Search:", font=F_BODY_BOLD, fg=TEXT, bg=BG).pack(
            side="left", padx=(12, 0))
        self.search = tk.StringVar()
        tk.Entry(tools, textvariable=self.search, font=F_BODY, width=24, relief="flat",
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=PRIMARY).pack(side="left", padx=8, ipady=4)
        self.action.bind("<<ComboboxSelected>>", lambda event: self.refresh())
        self.search.trace_add("write", lambda *ignored: self.refresh())

        table_frame, self.tree = make_table(self, [
            ("time", "Date & Time", 145, "center"),
            ("actor", "Who", 130, "w"),
            ("action", "Action", 200, "w"),
            ("details", "Details", 360, "w"),
        ], height=10)
        table_frame.pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        wanted = self.action.get()
        text = self.search.get().strip().lower()
        self.tree.delete(*self.tree.get_children())
        for entry in self.entries:
            if wanted != "All actions" and entry["action"] != wanted:
                continue
            if text and text not in (entry["actor"] + " " + entry["details"]).lower():
                continue
            tags = ("out",) if entry["action"] in self.PROBLEM_ACTIONS else ()
            self.tree.insert("", "end", tags=tags, values=(entry["time"], entry["actor"],
                                                           entry["action"], entry["details"]))
        if len(self.tree.get_children()) == 0:
            show_table_message(self.tree, "No audit entries match.")


class ChangeAdminPasswordPage(Page):
    """Admin 10: change the admin password (kept out of the source code, stored hashed)."""

    MENU_TEXT = "Change Admin Password"
    TITLE = "Change Admin Password"
    SUBTITLE = "The password is stored only as a salted hash in admin_config.json"

    def __init__(self, parent, dashboard):
        super().__init__(parent, dashboard)
        holder = tk.Frame(self, bg=BG)
        holder.pack(anchor="n")
        card, body = make_card(holder, padx=30, pady=24)
        card.pack(anchor="n")
        card_title(body, "New administrator password",
                   "At least " + str(bank.MIN_ADMIN_PASSWORD_LENGTH) + " characters, with at "
                   "least one letter and one digit. It must not be the username.")
        self.banner = Banner(body, wrap=400)
        self.banner.pack(fill="x", pady=(0, 6))
        self.current = Field(body, "Current password", "", secret=True, on_submit=self.submit,
                             width=34)
        self.current.pack(fill="x", pady=(0, 10))
        self.new = Field(body, "New password", "", secret=True, on_change=self.check_live,
                         on_submit=self.submit, width=34)
        self.new.pack(fill="x", pady=(0, 10))
        self.confirm = Field(body, "Confirm new password", "", secret=True,
                             on_change=self.check_live, on_submit=self.submit, width=34)
        self.confirm.pack(fill="x", pady=(0, 6))
        secret_toggle(body, [self.current, self.new, self.confirm],
                      text="Show passwords").pack(fill="x")
        row = tk.Frame(body, bg=CARD)
        row.pack(fill="x", pady=(14, 0))
        FlatButton(row, "Change Password", self.submit, pady=10).pack(side="left", fill="x",
                                                                      expand=True)
        FlatButton(row, "Clear", self.reset_form, kind="secondary", pady=10).pack(
            side="left", padx=(10, 0))

    def focus_first(self):
        self.current.focus()

    def reset_form(self):
        for field in (self.current, self.new, self.confirm):
            field.clear()
        self.banner.hide()
        self.current.focus()

    def check_live(self):
        self.banner.hide()
        new, confirm = self.new.get(), self.confirm.get()
        if new == "":
            self.new.reset()
        else:
            error = bank.check_new_admin_password(new, new)     # rules only
            if error is None:
                self.new.ok("Meets the password rules")
            else:
                self.new.error(error)
        if confirm == "":
            self.confirm.reset()
        elif confirm == new:
            self.confirm.ok("Passwords match")
        else:
            self.confirm.error("The new passwords do not match.")

    def submit(self):
        error = bank.change_admin_password(self.current.get(), self.new.get(), self.confirm.get())
        if error is not None:
            if error.startswith("Current password"):
                self.current.clear()
                self.current.error(error)
                self.current.focus()
            else:
                self.banner.show("error", error)
            return
        for field in (self.current, self.new, self.confirm):
            field.clear()
        self.banner.show("success", "Administrator password changed. "
                                    "It is stored only as a salted hash.")
        self.app.notify("Administrator password changed.", "success")


class AdminDashboard(DashboardScreen):
    """The administrator menu (same order as the console version)."""

    PAGES = [AllAccountsPage, SearchAccountPage, AccountsReportPage, TotalMoneyPage,
             TransactionReportPage, UnlockPage, SuspiciousActivityPage, FinancialStatementsPage,
             AuditLogPage, ChangeAdminPasswordPage]
    LOGOUT_TEXT = "Exit Admin Dashboard"

    def build_profile(self, parent):
        avatar(parent, "A", GOLD).pack(anchor="w")
        tk.Label(parent, text="Administrator", font=F_H2, fg="white", bg=NAVY,
                 anchor="w").pack(fill="x", pady=(10, 0))
        tk.Label(parent, text="Signed in as " + bank.get_admin_username(), font=F_SMALL, fg=GOLD,
                 bg=NAVY, anchor="w").pack(fill="x")

    def build_top_right(self, parent):
        ClockLabel(parent, font=F_BODY_BOLD, fg=MUTED, bg=CARD).pack()

    def logout(self):
        if self.app.ask("Exit Admin Dashboard", "Leave the admin dashboard?",
                        "You will return to the welcome screen.", confirm_text="Exit"):
            bank.write_audit(bank.get_admin_username(), "ADMIN_LOGOUT", "Administrator signed out")
            self.app.notify("Logged out of the admin dashboard.", "success")
            self.app.show_screen(WelcomeScreen)

    def timed_out(self):
        bank.write_audit(bank.get_admin_username(), "ADMIN_LOGOUT",
                         "Automatic logout after inactivity")
        self.app.notify("Administrator logged out after " + str(IDLE_TIMEOUT_SECONDS // 60)
                        + " minutes without activity.", "warning")
        self.app.show_screen(WelcomeScreen)


# =====================================================================
# SECTION 9B: ABOUT & ETHICS SCREEN
# =====================================================================

def notice_text():
    """The Terms of Use and Privacy Notice as one block of text."""
    lines = ["TERMS OF USE (version " + bank.TERMS_VERSION + ")", ""]
    lines = lines + ["\u2022 " + line for line in bank.TERMS_OF_USE]
    lines = lines + ["", "PRIVACY NOTICE", ""]
    lines = lines + ["\u2022 " + line for line in bank.PRIVACY_NOTICE]
    lines = lines + ["", bank.DISCLAIMER]
    return "\n".join(lines)


class AboutScreen(tk.Frame):
    """How the project applies professional codes of conduct, plus notices and licence."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        top = tk.Frame(self, bg=NAVY)
        top.pack(fill="x")
        FlatButton(top, "\u2190  Back to Home", lambda: app.show_screen(WelcomeScreen), kind="nav",
                   padx=16, pady=12).pack(side="left")
        tk.Label(top, text="ABOUT & ETHICS", font=F_SMALL_BOLD, fg=NAVY_TEXT, bg=NAVY).pack(
            side="right", padx=18)
        app.bind_key("<Escape>", lambda: app.show_screen(WelcomeScreen))

        scroller = ScrollFrame(self)
        scroller.pack(fill="both", expand=True)
        page = tk.Frame(scroller.inner, bg=BG)
        page.pack(fill="x", padx=60, pady=24)
        tk.Label(page, text="About & Ethics", font=F_TITLE, fg=TEXT, bg=BG, anchor="w").pack(
            fill="x")
        tk.Label(page, text="How this project applies the professional practices of computing "
                            "(CS-4001 Professional Practices in IT).", font=F_BODY, fg=MUTED,
                 bg=BG, anchor="w").pack(fill="x", pady=(2, 10))
        disclaimer = Banner(page, bg=BG, wrap=900)
        disclaimer.pack(fill="x", pady=(0, 14))
        disclaimer.show("warning", bank.DISCLAIMER)

        tk.Label(page, text="Professional codes of conduct in this project", font=F_H1, fg=TEXT,
                 bg=BG, anchor="w").pack(fill="x", pady=(0, 8))
        self.mapping_rows = 0
        for code, principle, how in bank.ETHICS_MAPPING:
            row = tk.Frame(page, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=code, font=F_SMALL_BOLD, fg=PRIMARY, bg=PRIMARY_SOFT, width=9).pack(
                side="left", fill="y")
            words = tk.Frame(row, bg=CARD)
            words.pack(side="left", fill="x", expand=True, padx=14, pady=8)
            tk.Label(words, text=principle, font=F_BODY_BOLD, fg=TEXT, bg=CARD, anchor="w",
                     justify="left", wraplength=780).pack(fill="x")
            tk.Label(words, text=how, font=F_SMALL, fg=MUTED, bg=CARD, anchor="w",
                     justify="left", wraplength=780).pack(fill="x")
            self.mapping_rows = self.mapping_rows + 1

        self.bullet_card(page, "Privacy notice", bank.PRIVACY_NOTICE)
        self.bullet_card(page, "Terms of use (version " + bank.TERMS_VERSION + ")",
                         bank.TERMS_OF_USE)
        self.bullet_card(page, "Known limitations (honest disclosure)", bank.KNOWN_LIMITATIONS)
        self.bullet_card(page, "Licence and intellectual property", [bank.LICENCE_SUMMARY])

    def bullet_card(self, parent, title, lines):
        card, body = make_card(parent, padx=22, pady=16)
        card.pack(fill="x", pady=(14, 0))
        tk.Label(body, text=title, font=F_H2, fg=TEXT, bg=CARD, anchor="w").pack(fill="x",
                                                                               pady=(0, 6))
        for line in lines:
            tk.Label(body, text="\u2022  " + line, font=F_BODY, fg=TEXT, bg=CARD, anchor="w",
                     justify="left", wraplength=860).pack(fill="x", pady=2)


# =====================================================================
# SECTION 10: START THE GUI
# =====================================================================

def run_app():
    """Loads the data files and opens the main window."""
    accounts, transactions = bank.load_data()
    if accounts is None:
        # Same safety rule as the console version: never start with empty
        # data, because saving would ERASE the damaged files.
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Cannot start",
            "The program cannot start because a data file could not be loaded.\n\n"
            + bank.last_file_error + "\n\n"
            "Fix or restore the file, or delete BOTH accounts.json and "
            "transactions.json to start again with empty demo data.")
        root.destroy()
        return

    bank.ensure_data_files(accounts, transactions)
    app = BankApp(accounts, transactions)
    app.mainloop()


if __name__ == "__main__":
    run_app()
