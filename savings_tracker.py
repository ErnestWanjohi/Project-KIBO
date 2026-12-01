
import os
import json
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from collections import defaultdict

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# =====================================================
# PERSONAL SAVINGS TRACKER - STAGE 3.1
# =====================================================

TARGET = 230000

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "savings_data.json")

# Application colors
NAVY = "#172554"
NAVY_LIGHT = "#243B6B"
GREEN = "#15803D"
GREEN_LIGHT = "#DCFCE7"
BACKGROUND = "#F4F6FA"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"
BORDER = "#E2E8F0"
RED = "#DC2626"


# =====================================================
# DATA MANAGEMENT
# =====================================================

def load_data():

    if os.path.exists(DATA_FILE):

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                raise ValueError("Invalid database structure.")

            if "starting_balance" not in data:
                raise ValueError("Starting balance is missing.")

            if not isinstance(data.get("deposits", []), list):
                raise ValueError("Invalid transaction records.")

            data["starting_balance"] = float(
                data["starting_balance"]
            )

            data.setdefault("deposits", [])
            data.setdefault("target", TARGET)

            data["target"] = float(data["target"])

            if data["starting_balance"] < 0 or data["target"] <= 0:
                raise ValueError("Invalid balance or savings target.")

            for item in data["deposits"]:
                amount = float(item["amount"])
                datetime.strptime(item["month"], "%Y-%m")

                if amount <= 0:
                    raise ValueError("Invalid deposit amount.")

                item["amount"] = amount
                item.setdefault("note", "")

            return data

        except (OSError, ValueError, TypeError, KeyError) as error:

            messagebox.showerror(
                "Database Error",
                f"Unable to read your savings database:\n\n{error}\n\n"
                "Your original file has not been overwritten."
            )

            raise SystemExit

    data = {
        "starting_balance": 0,
        "deposits": [],
        "target": TARGET
    }

    save_data(data)

    return data


def save_data(data):

    temporary_file = DATA_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    os.replace(temporary_file, DATA_FILE)


def get_total(data):

    deposits = sum(
        float(item["amount"])
        for item in data["deposits"]
    )

    return float(data["starting_balance"]) + deposits


def get_monthly_totals(data):

    monthly = defaultdict(float)

    for item in data["deposits"]:
        monthly[item["month"]] += float(item["amount"])

    return dict(sorted(monthly.items()))


# =====================================================
# MAIN APPLICATION
# =====================================================

class SavingsTracker:

    def __init__(self, root):

        self.root = root

        self.root.title("Personal Savings Tracker | Finance Manager")
        self.root.geometry("1250x800")
        self.root.minsize(1000, 650)
        self.root.configure(bg=BACKGROUND)

        self.data = load_data()

        self.setup_styles()
        self.create_sidebar()
        self.create_main_area()

        self.show_dashboard()

    # =================================================
    # STYLES
    # =================================================

    def setup_styles(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            rowheight=35,
            fieldbackground=WHITE,
            font=("Segoe UI", 10),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#E9EEF5",
            foreground=NAVY,
            font=("Segoe UI", 10, "bold"),
            padding=10
        )

        style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", NAVY)]
        )

        style.configure(
            "Horizontal.TProgressbar",
            troughcolor="#E2E8F0",
            background=GREEN,
            thickness=16
        )

        style.configure(
            "TCombobox",
            padding=7,
            font=("Segoe UI", 10)
        )

    # =================================================
    # SIDEBAR
    # =================================================

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg=NAVY,
            width=235
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="MY SAVINGS",
            font=("Segoe UI", 19, "bold"),
            bg=NAVY,
            fg=WHITE
        ).pack(anchor="w", padx=22, pady=(30, 3))

        tk.Label(
            self.sidebar,
            text="PERSONAL FINANCE MANAGER",
            font=("Segoe UI", 8, "bold"),
            bg=NAVY,
            fg="#93C5FD"
        ).pack(anchor="w", padx=23, pady=(0, 35))

        self.nav_buttons = {}

        navigation = [
            ("Dashboard", self.show_dashboard),
            ("Add Savings", self.show_add_savings),
            ("Transactions", self.show_transactions),
            ("Analytics", self.show_analytics),
            ("Settings", self.show_settings)
        ]

        for name, command in navigation:

            button = tk.Button(
                self.sidebar,
                text=f"   {name}",
                command=command,
                anchor="w",
                font=("Segoe UI", 11, "bold"),
                bg=NAVY,
                fg="#CBD5E1",
                activebackground=NAVY_LIGHT,
                activeforeground=WHITE,
                relief="flat",
                bd=0,
                padx=15,
                pady=15,
                cursor="hand2"
            )

            button.pack(fill="x", padx=12, pady=3)

            self.nav_buttons[name] = button

        tk.Frame(
            self.sidebar,
            bg="#334155",
            height=1
        ).pack(fill="x", padx=20, pady=25)

        tk.Label(
            self.sidebar,
            text="SAVINGS GOAL",
            bg=NAVY,
            fg="#93C5FD",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=23)

        self.sidebar_target = tk.Label(
            self.sidebar,
            text="KSh 230,000",
            bg=NAVY,
            fg=WHITE,
            font=("Segoe UI", 15, "bold")
        )

        self.sidebar_target.pack(anchor="w", padx=23, pady=8)

        tk.Label(
            self.sidebar,
            text="Keep building your future.",
            bg=NAVY,
            fg="#94A3B8",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=23, pady=5)

        tk.Label(
            self.sidebar,
            text="PERSONAL SAVINGS TRACKER\nVersion 3.1",
            bg=NAVY,
            fg="#94A3B8",
            font=("Segoe UI", 8),
            justify="left"
        ).pack(side="bottom", anchor="w", padx=22, pady=25)

    def activate_navigation(self, active):

        for name, button in self.nav_buttons.items():

            if name == active:
                button.configure(
                    bg=NAVY_LIGHT,
                    fg=WHITE
                )
            else:
                button.configure(
                    bg=NAVY,
                    fg="#CBD5E1"
                )

    # =================================================
    # MAIN CONTENT AREA
    # =================================================

    def create_main_area(self):

        self.main = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        self.main.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.header = tk.Frame(
            self.main,
            bg=WHITE,
            height=75
        )

        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.page_title = tk.Label(
            self.header,
            text="Dashboard",
            bg=WHITE,
            fg=NAVY,
            font=("Segoe UI", 18, "bold")
        )

        self.page_title.pack(
            side="left",
            padx=28,
            pady=20
        )

        self.date_label = tk.Label(
            self.header,
            text=datetime.now().strftime("%d %B %Y"),
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 10)
        )

        self.date_label.pack(
            side="right",
            padx=28
        )

        self.content = tk.Frame(
            self.main,
            bg=BACKGROUND
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=22
        )

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def page_heading(self, title, description):

        tk.Label(
            self.content,
            text=title,
            font=("Segoe UI", 20, "bold"),
            bg=BACKGROUND,
            fg=TEXT
        ).pack(anchor="w")

        tk.Label(
            self.content,
            text=description,
            font=("Segoe UI", 10),
            bg=BACKGROUND,
            fg=MUTED
        ).pack(anchor="w", pady=(3, 20))

    # =================================================
    # REUSABLE CARDS
    # =================================================

    def create_card(self, parent, title, value, color):

        card = tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=16,
            pady=15
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=6
        )

        tk.Label(
            card,
            text=title.upper(),
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        label = tk.Label(
            card,
            text=value,
            bg=WHITE,
            fg=color,
            font=("Segoe UI", 17, "bold")
        )

        label.pack(anchor="w", pady=(12, 5))

        return label

    def styled_button(self, parent, text, command, color=GREEN):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=WHITE,
            activebackground=color,
            activeforeground=WHITE,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=17,
            pady=10,
            cursor="hand2"
        )

    # =================================================
    # DASHBOARD
    # =================================================

    def show_dashboard(self):

        self.activate_navigation("Dashboard")
        self.page_title.config(text="Financial Dashboard")
        self.clear_content()

        self.page_heading(
            "Your Financial Overview",
            "Monitor your savings and track progress towards your financial goal."
        )

        total = get_total(self.data)
        target = self.data["target"]
        remaining = max(0, target - total)
        progress = total / target * 100

        cards = tk.Frame(
            self.content,
            bg=BACKGROUND
        )

        cards.pack(fill="x")

        self.create_card(
            cards,
            "Total Savings",
            f"KSh {total:,.2f}",
            GREEN
        )

        self.create_card(
            cards,
            "Remaining",
            f"KSh {remaining:,.2f}",
            "#2563EB"
        )

        self.create_card(
            cards,
            "Savings Target",
            f"KSh {target:,.2f}",
            "#7C3AED"
        )

        self.create_card(
            cards,
            "Completed",
            f"{progress:.2f}%",
            "#EA580C"
        )

        # Progress section

        progress_frame = tk.Frame(
            self.content,
            bg=WHITE,
            padx=20,
            pady=20,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        progress_frame.pack(
            fill="x",
            pady=20
        )

        tk.Label(
            progress_frame,
            text="Overall Savings Progress",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        bar = ttk.Progressbar(
            progress_frame,
            maximum=100,
            value=min(progress, 100)
        )

        bar.pack(fill="x", pady=15)

        tk.Label(
            progress_frame,
            text=f"{progress:.2f}% of your target achieved",
            bg=WHITE,
            fg=GREEN,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="e")

        # Lower dashboard sections

        lower = tk.Frame(
            self.content,
            bg=BACKGROUND
        )

        lower.pack(fill="both", expand=True)

        stats_frame = tk.Frame(
            lower,
            bg=WHITE,
            padx=20,
            pady=15,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        stats_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        tk.Label(
            stats_frame,
            text="Savings Statistics",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", pady=(0, 15))

        monthly = get_monthly_totals(self.data)

        if monthly:

            average = sum(monthly.values()) / len(monthly)

            best = max(monthly, key=monthly.get)

            stats = [
                ("Initial Balance",
                 f"KSh {self.data['starting_balance']:,.2f}"),

                ("Total Transactions",
                 str(len(self.data["deposits"]))),

                ("Active Saving Months",
                 str(len(monthly))),

                ("Average Monthly Savings",
                 f"KSh {average:,.2f}"),

                ("Best Saving Month",
                 best),

                ("Highest Monthly Contribution",
                 f"KSh {monthly[best]:,.2f}")
            ]

        else:
            stats = [
                ("Initial Balance",
                 f"KSh {self.data['starting_balance']:,.2f}"),

                ("Total Transactions", "0"),
                ("Active Saving Months", "0"),
                ("Average Monthly Savings", "KSh 0.00"),
                ("Best Saving Month", "Not available"),
                ("Highest Monthly Contribution", "KSh 0.00")
            ]

        for title, value in stats:

            row = tk.Frame(
                stats_frame,
                bg=WHITE
            )

            row.pack(fill="x", pady=5)

            tk.Label(
                row,
                text=title,
                bg=WHITE,
                fg=MUTED,
                font=("Segoe UI", 9)
            ).pack(side="left")

            tk.Label(
                row,
                text=value,
                bg=WHITE,
                fg=TEXT,
                font=("Segoe UI", 9, "bold")
            ).pack(side="right")

        # Quick actions

        actions = tk.Frame(
            lower,
            bg=WHITE,
            padx=20,
            pady=20,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        actions.pack(
            side="right",
            fill="y",
            padx=(10, 0)
        )

        tk.Label(
            actions,
            text="Quick Actions",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", pady=(0, 15))

        self.styled_button(
            actions,
            "+ Add Savings",
            self.show_add_savings
        ).pack(fill="x", pady=6)

        self.styled_button(
            actions,
            "View Transactions",
            self.show_transactions,
            NAVY_LIGHT
        ).pack(fill="x", pady=6)

        self.styled_button(
            actions,
            "View Analytics",
            self.show_analytics,
            "#7C3AED"
        ).pack(fill="x", pady=6)

        self.sidebar_target.config(
            text=f"KSh {target:,.0f}"
        )

        if total >= target:

            tk.Label(
                self.content,
                text="Congratulations! You have reached your savings target!",
                bg=GREEN_LIGHT,
                fg=GREEN,
                font=("Segoe UI", 10, "bold"),
                padx=10,
                pady=8
            ).pack(fill="x", pady=10)

    # =================================================
    # ADD SAVINGS
    # =================================================

    def show_add_savings(self):

        self.activate_navigation("Add Savings")
        self.page_title.config(text="Add Savings")
        self.clear_content()

        self.page_heading(
            "Record New Savings",
            "Enter your contribution details below."
        )

        form = tk.Frame(
            self.content,
            bg=WHITE,
            padx=30,
            pady=30,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        form.pack(anchor="nw", fill="x")

        self.amount_entry = self.form_field(
            form,
            "Amount Saved (KSh)",
            0
        )

        self.month_entry = self.form_field(
            form,
            "Saving Month (YYYY-MM)",
            1
        )

        self.month_entry.insert(
            0,
            datetime.now().strftime("%Y-%m")
        )

        self.note_entry = self.form_field(
            form,
            "Description / Note",
            2
        )

        self.styled_button(
            form,
            "SAVE TRANSACTION",
            self.add_savings
        ).grid(
            row=3,
            column=1,
            sticky="w",
            pady=25
        )

        tk.Label(
            self.content,
            text="Your contribution will automatically update your dashboard and analytics.",
            bg=BACKGROUND,
            fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=15)

    def form_field(self, parent, label, row):

        tk.Label(
            parent,
            text=label,
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).grid(
            row=row,
            column=0,
            sticky="w",
            pady=15,
            padx=(0, 30)
        )

        entry = ttk.Entry(
            parent,
            width=42,
            font=("Segoe UI", 11)
        )

        entry.grid(
            row=row,
            column=1,
            sticky="w",
            pady=15
        )

        return entry

    def add_savings(self):

        amount_text = self.amount_entry.get().strip()
        month = self.month_entry.get().strip()
        note = self.note_entry.get().strip()

        try:

            amount = float(amount_text)

            if not 0 < amount < float("inf"):
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Amount",
                "Enter a valid positive amount."
            )

            return

        try:

            datetime.strptime(month, "%Y-%m")

        except ValueError:

            messagebox.showerror(
                "Invalid Month",
                "Use YYYY-MM format. Example: 2026-12"
            )

            return

        self.data["deposits"].append({
            "amount": amount,
            "month": month,
            "note": note
        })

        try:
            save_data(self.data)

        except OSError as error:

            self.data["deposits"].pop()

            messagebox.showerror(
                "Save Error",
                str(error)
            )

            return

        messagebox.showinfo(
            "Success",
            f"KSh {amount:,.2f} has been recorded."
        )

        self.show_dashboard()

    # =================================================
    # TRANSACTION MANAGEMENT
    # =================================================

    def show_transactions(self):

        self.activate_navigation("Transactions")
        self.page_title.config(text="Transaction Management")
        self.clear_content()

        self.page_heading(
            "Savings Transactions",
            "Search, filter, edit, delete and export your savings records."
        )

        filters = tk.Frame(
            self.content,
            bg=BACKGROUND
        )

        filters.pack(fill="x", pady=(0, 15))

        tk.Label(
            filters,
            text="Year:",
            bg=BACKGROUND,
            fg=TEXT
        ).pack(side="left", padx=(0, 5))

        years = sorted({
            item["month"][:4]
            for item in self.data["deposits"]
        })

        self.year_filter = ttk.Combobox(
            filters,
            values=["All"] + years,
            state="readonly",
            width=12
        )

        self.year_filter.set("All")
        self.year_filter.pack(side="left", padx=5)

        tk.Label(
            filters,
            text="Month:",
            bg=BACKGROUND,
            fg=TEXT
        ).pack(side="left", padx=(15, 5))

        self.month_filter = ttk.Combobox(
            filters,
            values=[
                "All",
                "01", "02", "03", "04",
                "05", "06", "07", "08",
                "09", "10", "11", "12"
            ],
            state="readonly",
            width=10
        )

        self.month_filter.set("All")
        self.month_filter.pack(side="left", padx=5)

        self.search_entry = ttk.Entry(
            filters,
            width=22
        )

        self.search_entry.pack(
            side="left",
            padx=(15, 5)
        )

        self.search_entry.insert(0, "Search notes...")

        self.styled_button(
            filters,
            "FILTER",
            self.filter_transactions,
            NAVY_LIGHT
        ).pack(side="left", padx=5)

        self.styled_button(
            filters,
            "RESET",
            self.show_transactions,
            MUTED
        ).pack(side="left", padx=5)

        table_frame = tk.Frame(
            self.content,
            bg=WHITE
        )

        table_frame.pack(
            fill="both",
            expand=True
        )

        columns = (
            "month",
            "amount",
            "note"
        )

        self.transaction_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.transaction_table.heading(
            "month",
            text="SAVING MONTH"
        )

        self.transaction_table.heading(
            "amount",
            text="AMOUNT (KSh)"
        )

        self.transaction_table.heading(
            "note",
            text="DESCRIPTION"
        )

        self.transaction_table.column(
            "month",
            width=160
        )

        self.transaction_table.column(
            "amount",
            width=180,
            anchor="e"
        )

        self.transaction_table.column(
            "note",
            width=400
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.transaction_table.yview
        )

        self.transaction_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.transaction_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(side="right", fill="y")

        buttons = tk.Frame(
            self.content,
            bg=BACKGROUND
        )

        buttons.pack(fill="x", pady=15)

        self.styled_button(
            buttons,
            "EDIT SELECTED",
            self.edit_transaction,
            NAVY_LIGHT
        ).pack(side="left", padx=5)

        self.styled_button(
            buttons,
            "DELETE SELECTED",
            self.delete_transaction,
            RED
        ).pack(side="left", padx=5)

        self.styled_button(
            buttons,
            "EXPORT CSV",
            self.export_csv,
            GREEN
        ).pack(side="right", padx=5)

        self.populate_transactions()

    def populate_transactions(self, year="All", month="All", search=""):

        for row in self.transaction_table.get_children():
            self.transaction_table.delete(row)

        records = self.data["deposits"]

        indexed_records = list(enumerate(records))

        indexed_records.sort(
            key=lambda pair: pair[1]["month"],
            reverse=True
        )

        for index, item in indexed_records:

            item_year = item["month"][:4]
            item_month = item["month"][5:7]
            note = item.get("note", "")

            if year != "All" and item_year != year:
                continue

            if month != "All" and item_month != month:
                continue

            if search and search.lower() not in note.lower():
                continue

            self.transaction_table.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    item["month"],
                    f"{item['amount']:,.2f}",
                    note
                )
            )

    def filter_transactions(self):

        year = self.year_filter.get()
        month = self.month_filter.get()
        search = self.search_entry.get().strip()

        if search == "Search notes...":
            search = ""

        self.populate_transactions(
            year,
            month,
            search
        )

    def selected_transaction(self):

        selected = self.transaction_table.selection()

        if not selected:

            messagebox.showwarning(
                "No Selection",
                "Please select a transaction first."
            )

            return None

        return int(selected[0])

    # =================================================
    # EDIT TRANSACTION
    # =================================================

    def edit_transaction(self):

        index = self.selected_transaction()

        if index is None:
            return

        item = self.data["deposits"][index]

        window = tk.Toplevel(self.root)

        window.title("Edit Savings Transaction")
        window.geometry("440x350")
        window.configure(bg=WHITE)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="Edit Transaction",
            bg=WHITE,
            fg=NAVY,
            font=("Segoe UI", 17, "bold")
        ).pack(pady=20)

        form = tk.Frame(
            window,
            bg=WHITE,
            padx=25
        )

        form.pack(fill="x")

        tk.Label(
            form,
            text="Amount (KSh)",
            bg=WHITE
        ).pack(anchor="w")

        amount_entry = ttk.Entry(form)
        amount_entry.pack(fill="x", pady=6)
        amount_entry.insert(0, str(item["amount"]))

        tk.Label(
            form,
            text="Month (YYYY-MM)",
            bg=WHITE
        ).pack(anchor="w", pady=(8, 0))

        month_entry = ttk.Entry(form)
        month_entry.pack(fill="x", pady=6)
        month_entry.insert(0, item["month"])

        tk.Label(
            form,
            text="Description",
            bg=WHITE
        ).pack(anchor="w", pady=(8, 0))

        note_entry = ttk.Entry(form)
        note_entry.pack(fill="x", pady=6)
        note_entry.insert(0, item.get("note", ""))

        def save_changes():

            try:

                amount = float(amount_entry.get().strip())

                if not 0 < amount < float("inf"):
                    raise ValueError

                month = month_entry.get().strip()

                datetime.strptime(month, "%Y-%m")

            except ValueError:

                messagebox.showerror(
                    "Invalid Input",
                    "Enter a valid positive amount and YYYY-MM month.",
                    parent=window
                )

                return

            old_item = item.copy()

            item.update({
                "amount": amount,
                "month": month,
                "note": note_entry.get().strip()
            })

            try:
                save_data(self.data)

            except OSError as error:

                item.update(old_item)

                messagebox.showerror(
                    "Save Error",
                    str(error),
                    parent=window
                )

                return

            window.destroy()

            self.show_transactions()

            messagebox.showinfo(
                "Updated",
                "Transaction successfully updated."
            )

        self.styled_button(
            form,
            "SAVE CHANGES",
            save_changes
        ).pack(anchor="w", pady=18)

    # =================================================
    # DELETE TRANSACTION
    # =================================================

    def delete_transaction(self):

        index = self.selected_transaction()

        if index is None:
            return

        item = self.data["deposits"][index]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Delete this transaction?\n\n"
            f"Month: {item['month']}\n"
            f"Amount: KSh {item['amount']:,.2f}\n\n"
            "This action cannot be undone."
        )

        if not confirm:
            return

        removed = self.data["deposits"].pop(index)

        try:
            save_data(self.data)

        except OSError as error:

            self.data["deposits"].insert(index, removed)

            messagebox.showerror(
                "Delete Error",
                str(error)
            )

            return

        self.show_transactions()

        messagebox.showinfo(
            "Deleted",
            "Transaction successfully deleted."
        )

    # =================================================
    # EXPORT CSV
    # =================================================

    def export_csv(self):

        path = filedialog.asksaveasfilename(
            title="Export Savings Records",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="my_savings_report.csv"
        )

        if not path:
            return

        try:

            with open(
                path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Saving Month",
                    "Amount (KSh)",
                    "Description"
                ])

                for item in sorted(
                    self.data["deposits"],
                    key=lambda x: x["month"]
                ):

                    writer.writerow([
                        item["month"],
                        item["amount"],
                        item.get("note", "")
                    ])

                writer.writerow([])
                writer.writerow([
                    "Starting Balance",
                    self.data["starting_balance"]
                ])

                writer.writerow([
                    "Total Savings",
                    get_total(self.data)
                ])

                writer.writerow([
                    "Savings Target",
                    self.data["target"]
                ])

                writer.writerow([
                    "Remaining",
                    max(0, self.data["target"] - get_total(self.data))
                ])

            messagebox.showinfo(
                "Export Successful",
                f"Your report was exported to:\n{path}"
            )

        except OSError as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )

    # =================================================
    # ANALYTICS
    # =================================================

    def show_analytics(self):

        self.activate_navigation("Analytics")
        self.page_title.config(text="Financial Analytics")
        self.clear_content()

        self.page_heading(
            "Savings Analytics",
            "Understand your monthly contributions and overall savings trends."
        )

        monthly = get_monthly_totals(self.data)

        if not monthly:

            tk.Label(
                self.content,
                text="No savings records available yet.",
                bg=BACKGROUND,
                fg=MUTED,
                font=("Segoe UI", 12)
            ).pack(pady=60)

            return

        months = list(monthly.keys())
        amounts = list(monthly.values())

        figure = Figure(
            figsize=(9, 5.5),
            dpi=100,
            facecolor=BACKGROUND
        )

        ax1 = figure.add_subplot(211)

        ax1.bar(
            months,
            amounts,
            color="#16A34A"
        )

        ax1.set_title(
            "Monthly Savings Contributions",
            fontsize=11,
            fontweight="bold"
        )

        ax1.set_ylabel("KSh")
        ax1.tick_params(axis="x", rotation=30)
        ax1.grid(axis="y", alpha=0.2)

        cumulative = []
        running = float(self.data["starting_balance"])

        for amount in amounts:
            running += amount
            cumulative.append(running)

        ax2 = figure.add_subplot(212)

        ax2.plot(
            months,
            cumulative,
            marker="o",
            linewidth=2,
            color="#2563EB",
            label="Total Savings"
        )

        ax2.axhline(
            self.data["target"],
            linestyle="--",
            color="#DC2626",
            label="Savings Target"
        )

        ax2.set_title(
            "Cumulative Savings Progress",
            fontsize=11,
            fontweight="bold"
        )

        ax2.set_ylabel("KSh")
        ax2.tick_params(axis="x", rotation=30)
        ax2.grid(alpha=0.2)
        ax2.legend()

        figure.tight_layout(pad=2)

        canvas = FigureCanvasTkAgg(
            figure,
            master=self.content
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        summary = tk.Frame(
            self.content,
            bg=WHITE,
            padx=15,
            pady=12
        )

        summary.pack(fill="x", pady=12)

        best = max(monthly, key=monthly.get)
        average = sum(amounts) / len(amounts)

        tk.Label(
            summary,
            text=(
                f"Best Month: {best}    |    "
                f"Highest Contribution: KSh {monthly[best]:,.2f}    |    "
                f"Average: KSh {average:,.2f}"
            ),
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

    # =================================================
    # SETTINGS
    # =================================================

    def show_settings(self):

        self.activate_navigation("Settings")
        self.page_title.config(text="Application Settings")
        self.clear_content()

        self.page_heading(
            "Savings Settings",
            "Manage your financial goal and initial savings balance."
        )

        form = tk.Frame(
            self.content,
            bg=WHITE,
            padx=30,
            pady=25,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        form.pack(anchor="nw", fill="x")

        tk.Label(
            form,
            text="Savings Target (KSh)",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        target_entry = ttk.Entry(
            form,
            width=35,
            font=("Segoe UI", 12)
        )

        target_entry.pack(anchor="w", pady=10)

        target_entry.insert(
            0,
            str(self.data["target"])
        )

        tk.Label(
            form,
            text="Initial Savings Balance (KSh)",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(20, 0))

        balance_entry = ttk.Entry(
            form,
            width=35,
            font=("Segoe UI", 12)
        )

        balance_entry.pack(anchor="w", pady=10)

        balance_entry.insert(
            0,
            str(self.data["starting_balance"])
        )

        tk.Label(
            form,
            text=(
                "Your initial balance represents savings you had "
                "before recording individual deposits."
            ),
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 9),
            wraplength=500,
            justify="left"
        ).pack(anchor="w", pady=8)

        def save_settings():

            try:

                target = float(target_entry.get())
                balance = float(balance_entry.get())

                if (
                    not 0 < target < float("inf")
                    or not 0 <= balance < float("inf")
                ):
                    raise ValueError

            except ValueError:

                messagebox.showerror(
                    "Invalid Settings",
                    "Enter a valid positive target and a non-negative balance."
                )

                return

            old_target = self.data["target"]
            old_balance = self.data["starting_balance"]

            self.data["target"] = target
            self.data["starting_balance"] = balance

            try:
                save_data(self.data)

            except OSError as error:

                self.data["target"] = old_target
                self.data["starting_balance"] = old_balance

                messagebox.showerror(
                    "Save Error",
                    str(error)
                )

                return

            self.sidebar_target.config(
                text=f"KSh {target:,.0f}"
            )

            messagebox.showinfo(
                "Settings Saved",
                "Your savings settings have been updated."
            )

            self.show_dashboard()

        self.styled_button(
            form,
            "SAVE SETTINGS",
            save_settings
        ).pack(anchor="w", pady=20)

        # Data information

        info = tk.Frame(
            self.content,
            bg=WHITE,
            padx=25,
            pady=20
        )

        info.pack(fill="x", pady=20)

        tk.Label(
            info,
            text="DATA STORAGE",
            bg=WHITE,
            fg=NAVY,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        tk.Label(
            info,
            text=f"Your savings records are stored in:\n{DATA_FILE}",
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 9),
            justify="left"
        ).pack(anchor="w", pady=10)

        self.styled_button(
            info,
            "EXPORT SAVINGS TO CSV",
            self.export_csv,
            NAVY_LIGHT
        ).pack(anchor="w", pady=5)


# =====================================================
# APPLICATION ENTRY POINT
# =====================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = SavingsTracker(root)

    root.mainloop()
