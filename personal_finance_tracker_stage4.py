import os
import sys
import json
import csv
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
from collections import defaultdict
from math import ceil

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
except ImportError:
    Figure = None
    FigureCanvasTkAgg = None

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
except ImportError:
    Workbook = None

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
except ImportError:
    SimpleDocTemplate = None


# ============================================================
# PERSONAL FINANCE & SAVINGS TRACKER - STAGE 4
# Backwards-compatible with Stage 3 savings_data.json
# ============================================================

BASE_DIR = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "savings_data.json")
DEFAULT_TARGET = 230000.0

NAVY = "#172554"
NAVY2 = "#243B6B"
GREEN = "#15803D"
GREEN_PALE = "#DCFCE7"
BG = "#F3F6FA"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"
BORDER = "#E2E8F0"
RED = "#DC2626"
ORANGE = "#EA580C"


def current_month():
    return date.today().strftime("%Y-%m")


def valid_month(value):
    datetime.strptime(value, "%Y-%m")
    return value


def money(value):
    return f"KSh {float(value):,.2f}"


def load_data():
    if not os.path.exists(DATA_FILE):
        data = {
            "starting_balance": 0.0,
            "deposits": [],
            "target": DEFAULT_TARGET,
            "target_date": "",
            "monthly_targets": {},
            "expenses": []
        }
        save_data(data)
        return data

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            raise ValueError("The JSON root must be an object.")

        # Preserve Stage 3 fields and add Stage 4 fields.
        data.setdefault("starting_balance", 0.0)
        data.setdefault("deposits", [])
        data.setdefault("target", DEFAULT_TARGET)
        data.setdefault("target_date", "")
        data.setdefault("monthly_targets", {})
        data.setdefault("expenses", [])

        data["starting_balance"] = float(data["starting_balance"])
        data["target"] = float(data["target"])

        if data["starting_balance"] < 0 or data["target"] <= 0:
            raise ValueError("Starting balance or target is invalid.")

        if not isinstance(data["deposits"], list):
            raise ValueError("Deposits must be a list.")
        if not isinstance(data["expenses"], list):
            raise ValueError("Expenses must be a list.")
        if not isinstance(data["monthly_targets"], dict):
            raise ValueError("Monthly targets must be an object.")

        for item in data["deposits"]:
            item["amount"] = float(item["amount"])
            valid_month(item["month"])
            item.setdefault("note", "")
            if item["amount"] <= 0:
                raise ValueError("A savings transaction has an invalid amount.")

        for item in data["expenses"]:
            item["amount"] = float(item["amount"])
            valid_month(item["month"])
            item.setdefault("category", "Other")
            item.setdefault("note", "")
            if item["amount"] <= 0:
                raise ValueError("An expense has an invalid amount.")

        for month, amount in data["monthly_targets"].items():
            valid_month(month)
            if float(amount) < 0:
                raise ValueError("A monthly target cannot be negative.")

        if data["target_date"]:
            datetime.strptime(data["target_date"], "%Y-%m-%d")

        return data

    except (OSError, ValueError, TypeError, KeyError) as exc:
        messagebox.showerror(
            "Database error",
            "Your savings database could not be safely loaded.\n\n"
            f"Details: {exc}\n\n"
            "The original file has not been overwritten. Restore a backup "
            "or correct the JSON file before continuing."
        )
        raise SystemExit(1)


def save_data(data):
    temp_file = DATA_FILE + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp_file, DATA_FILE)


def savings_total(data):
    return float(data["starting_balance"]) + sum(
        float(x["amount"]) for x in data["deposits"]
    )


def monthly_savings(data):
    result = defaultdict(float)
    for item in data["deposits"]:
        result[item["month"]] += float(item["amount"])
    return dict(sorted(result.items()))


def monthly_expenses(data):
    result = defaultdict(float)
    for item in data["expenses"]:
        result[item["month"]] += float(item["amount"])
    return dict(sorted(result.items()))


def monthly_target(data, month):
    return float(data["monthly_targets"].get(month, 0))


def average_monthly_savings(data):
    values = list(monthly_savings(data).values())
    return sum(values) / len(values) if values else 0.0


def projected_completion(data):
    total = savings_total(data)
    remaining = max(0, float(data["target"]) - total)
    average = average_monthly_savings(data)
    if remaining <= 0:
        return "Target already reached"
    if average <= 0:
        return "Not enough savings history"
    months_needed = ceil(remaining / average)
    from datetime import date
    year, month = date.today().year, date.today().month
    month += months_needed
    year += (month - 1) // 12
    month = ((month - 1) % 12) + 1
    return date(year, month, 1).strftime("%B %Y")


class FinanceTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance & Savings Tracker")
        self.root.geometry("1320x850")
        self.root.minsize(1050, 700)
        self.root.configure(bg=BG)
        self.data = load_data()
        self.setup_style()
        self.build_layout()
        self.show_dashboard()
        self.root.after(500, self.show_monthly_reminder)

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=WHITE, foreground=TEXT,
                        fieldbackground=WHITE, rowheight=30, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#E9EEF5",
                        foreground=NAVY, font=("Segoe UI", 9, "bold"), padding=8)
        style.map("Treeview", background=[("selected", "#DBEAFE")],
                  foreground=[("selected", NAVY)])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 9), font=("Segoe UI", 9, "bold"))
        style.configure("Horizontal.TProgressbar", troughcolor="#E2E8F0",
                        background=GREEN, thickness=15)

    def build_layout(self):
        self.sidebar = tk.Frame(self.root, bg=NAVY, width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="MY FINANCES", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(28, 3))
        tk.Label(self.sidebar, text="SAVINGS & BUDGET MANAGER", bg=NAVY,
                 fg="#93C5FD", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=21, pady=(0, 28))

        self.nav = {}
        pages = [
            ("Dashboard", self.show_dashboard),
            ("Savings", self.show_savings),
            ("Expenses & Budget", self.show_expenses),
            ("Planning & Projection", self.show_planning),
            ("Reports", self.show_reports),
            ("Settings & Backup", self.show_settings)
        ]
        for label, command in pages:
            b = tk.Button(self.sidebar, text="  " + label, command=command,
                          anchor="w", bg=NAVY, fg="#CBD5E1",
                          activebackground=NAVY2, activeforeground=WHITE,
                          relief="flat", bd=0, padx=13, pady=13,
                          font=("Segoe UI", 10, "bold"), cursor="hand2")
            b.pack(fill="x", padx=10, pady=2)
            self.nav[label] = b

        tk.Frame(self.sidebar, bg="#334155", height=1).pack(fill="x", padx=18, pady=22)
        tk.Label(self.sidebar, text="CURRENT SAVINGS GOAL", bg=NAVY,
                 fg="#93C5FD", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=20)
        self.sidebar_goal = tk.Label(self.sidebar, text=money(self.data["target"]),
                                      bg=NAVY, fg=WHITE, font=("Segoe UI", 13, "bold"))
        self.sidebar_goal.pack(anchor="w", padx=20, pady=8)
        tk.Label(self.sidebar, text="Plan consistently. Progress steadily.",
                 bg=NAVY, fg="#94A3B8", font=("Segoe UI", 8),
                 wraplength=180, justify="left").pack(anchor="w", padx=20, pady=4)
        tk.Label(self.sidebar, text="VERSION 4.0", bg=NAVY, fg="#94A3B8",
                 font=("Segoe UI", 8)).pack(side="bottom", anchor="w", padx=20, pady=22)

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="right", fill="both", expand=True)
        header = tk.Frame(self.main, bg=WHITE, height=68)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.page_title = tk.Label(header, text="Dashboard", bg=WHITE, fg=NAVY,
                                   font=("Segoe UI", 17, "bold"))
        self.page_title.pack(side="left", padx=25, pady=18)
        tk.Label(header, text=datetime.now().strftime("%d %B %Y"),
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(side="right", padx=25)
        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=23, pady=20)

    def activate(self, name, title):
        self.page_title.config(text=title)
        for label, button in self.nav.items():
            button.config(bg=NAVY2 if label == name else NAVY,
                          fg=WHITE if label == name else "#CBD5E1")

    def clear(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):
        tk.Label(self.content, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(self.content, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 16))

    def button(self, parent, text, command, color=GREEN):
        return tk.Button(parent, text=text, command=command, bg=color, fg=WHITE,
                         activebackground=color, activeforeground=WHITE,
                         relief="flat", bd=0, padx=13, pady=9,
                         font=("Segoe UI", 9, "bold"), cursor="hand2")

    def card(self, parent, label, value, color):
        box = tk.Frame(parent, bg=WHITE, padx=14, pady=13,
                       highlightbackground=BORDER, highlightthickness=1)
        box.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(box, text=label.upper(), bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(box, text=value, bg=WHITE, fg=color,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(10, 2))

    def show_dashboard(self):
        self.activate("Dashboard", "Financial Dashboard")
        self.clear()
        self.heading("Your Financial Overview",
                     "A clear picture of your savings, spending and financial goal.")
        total = savings_total(self.data)
        target = float(self.data["target"])
        remaining = max(0, target - total)
        pct = total / target * 100 if target else 0
        row = tk.Frame(self.content, bg=BG)
        row.pack(fill="x")
        self.card(row, "Total savings", money(total), GREEN)
        self.card(row, "Remaining to goal", money(remaining), "#2563EB")
        self.card(row, "Savings target", money(target), "#7C3AED")
        self.card(row, "Target completed", f"{pct:.1f}%", ORANGE)

        progress = tk.Frame(self.content, bg=WHITE, padx=18, pady=15,
                            highlightbackground=BORDER, highlightthickness=1)
        progress.pack(fill="x", pady=15)
        tk.Label(progress, text="Overall savings progress", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        bar = ttk.Progressbar(progress, maximum=100, value=min(pct, 100))
        bar.pack(fill="x", pady=12)
        tk.Label(progress, text=f"{pct:.2f}% completed", bg=WHITE, fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="e")

        lower = tk.Frame(self.content, bg=BG)
        lower.pack(fill="both", expand=True)
        left = tk.Frame(lower, bg=WHITE, padx=18, pady=15,
                        highlightbackground=BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(left, text="Financial snapshot", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))
        ms = monthly_savings(self.data)
        me = monthly_expenses(self.data)
        month = current_month()
        current_target = monthly_target(self.data, month)
        current_saved = ms.get(month, 0)
        current_spent = me.get(month, 0)
        snapshot = [
            ("Initial balance", money(self.data["starting_balance"])),
            ("Savings transactions", str(len(self.data["deposits"]))),
            ("Expenses recorded", str(len(self.data["expenses"]))),
            ("This month's savings", money(current_saved)),
            ("This month's expenses", money(current_spent)),
            ("This month's savings target", money(current_target) if current_target else "Not set"),
            ("Average monthly savings", money(average_monthly_savings(self.data))),
            ("Projected completion", projected_completion(self.data))
        ]
        for label, value in snapshot:
            line = tk.Frame(left, bg=WHITE)
            line.pack(fill="x", pady=4)
            tk.Label(line, text=label, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 9)).pack(side="left")
            tk.Label(line, text=value, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(side="right")

        right = tk.Frame(lower, bg=WHITE, padx=18, pady=15,
                         highlightbackground=BORDER, highlightthickness=1)
        right.pack(side="right", fill="y", padx=(8, 0))
        tk.Label(right, text="Quick actions", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))
        self.button(right, "+ Add savings", self.show_savings).pack(fill="x", pady=5)
        self.button(right, "+ Record expense", self.show_expenses, NAVY2).pack(fill="x", pady=5)
        self.button(right, "Set monthly target", self.show_planning, "#7C3AED").pack(fill="x", pady=5)
        self.button(right, "Create backup", self.backup_data, MUTED).pack(fill="x", pady=5)

        if current_target:
            gap = current_target - current_saved
            note = (f"You're {money(abs(gap))} below this month's target."
                    if gap > 0 else "You've met this month's savings target.")
            color = ORANGE if gap > 0 else GREEN
            tk.Label(self.content, text=note, bg=BG, fg=color,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=10)

    def form_entry(self, parent, label, default="", width=38):
        tk.Label(parent, text=label, bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(9, 3))
        entry = ttk.Entry(parent, width=width)
        entry.pack(anchor="w", fill="x")
        if default != "":
            entry.insert(0, str(default))
        return entry

    def show_savings(self):
        self.activate("Savings", "Savings Management")
        self.clear()
        self.heading("Savings Transactions",
                     "Add contributions, review records and correct entries when needed.")
        wrap = tk.Frame(self.content, bg=WHITE, padx=22, pady=18,
                        highlightbackground=BORDER, highlightthickness=1)
        wrap.pack(fill="x")
        month_default = current_month()
        amount = self.form_entry(wrap, "Amount saved (KSh)")
        month = self.form_entry(wrap, "Month (YYYY-MM)", month_default)
        note = self.form_entry(wrap, "Description / note")
        def add():
            try:
                value = float(amount.get().strip())
                valid_month(month.get().strip())
                if value <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid entry", "Enter a positive amount and a valid YYYY-MM month.")
                return
            self.data["deposits"].append({"amount": value, "month": month.get().strip(),
                                          "note": note.get().strip()})
            try:
                save_data(self.data)
            except OSError as exc:
                self.data["deposits"].pop()
                messagebox.showerror("Save error", str(exc))
                return
            messagebox.showinfo("Saved", f"{money(value)} savings contribution recorded.")
            self.show_savings()
        self.button(wrap, "SAVE CONTRIBUTION", add).pack(anchor="w", pady=15)

        tk.Label(self.content, text="Recent savings records", bg=BG, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(15, 7))
        self.savings_tree = self.make_tree(self.content, ("month", "amount", "note"),
                                           ("MONTH", "AMOUNT (KSh)", "DESCRIPTION"),
                                           (130, 160, 400))
        for i, item in reversed(list(enumerate(self.data["deposits"]))):
            self.savings_tree.insert("", "end", iid=str(i),
                values=(item["month"], f"{item['amount']:,.2f}", item.get("note", "")))
        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", pady=8)
        self.button(actions, "EDIT SELECTED", self.edit_saving, NAVY2).pack(side="left", padx=4)
        self.button(actions, "DELETE SELECTED", self.delete_saving, RED).pack(side="left", padx=4)

    def make_tree(self, parent, columns, headings, widths):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        for col, heading, width in zip(columns, headings, widths):
            tree.heading(col, text=heading)
            tree.column(col, width=width, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    def selected_index(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select a record", "Select a record first.")
            return None
        return int(selected[0])

    def edit_saving(self):
        idx = self.selected_index(self.savings_tree)
        if idx is None:
            return
        old = self.data["deposits"][idx]
        self.edit_record_window("Edit savings", old, "savings", idx)

    def delete_saving(self):
        idx = self.selected_index(self.savings_tree)
        if idx is None:
            return
        if not messagebox.askyesno("Confirm deletion", "Delete the selected savings transaction?"):
            return
        item = self.data["deposits"].pop(idx)
        try:
            save_data(self.data)
        except OSError as exc:
            self.data["deposits"].insert(idx, item)
            messagebox.showerror("Save error", str(exc))
            return
        self.show_savings()

    def edit_record_window(self, title, record, kind, idx):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry("420x330")
        win.configure(bg=WHITE)
        win.transient(self.root)
        win.grab_set()
        box = tk.Frame(win, bg=WHITE, padx=22, pady=18)
        box.pack(fill="both", expand=True)
        amount = self.form_entry(box, "Amount (KSh)", record["amount"])
        month = self.form_entry(box, "Month (YYYY-MM)", record["month"])
        note = self.form_entry(box, "Description", record.get("note", ""))
        def save():
            try:
                value = float(amount.get().strip())
                valid_month(month.get().strip())
                if value <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid entry", "Check the amount and YYYY-MM month.", parent=win)
                return
            previous = record.copy()
            record.update({"amount": value, "month": month.get().strip(), "note": note.get().strip()})
            try:
                save_data(self.data)
            except OSError as exc:
                record.clear()
                record.update(previous)
                messagebox.showerror("Save error", str(exc), parent=win)
                return
            win.destroy()
            self.show_savings() if kind == "savings" else self.show_expenses()
        self.button(box, "SAVE CHANGES", save).pack(anchor="w", pady=15)

    def show_expenses(self):
        self.activate("Expenses & Budget", "Expenses & Budget")
        self.clear()
        self.heading("Expenses & Monthly Budget",
                     "Track spending separately from savings. Expenses do not automatically reduce your savings balance.")
        form = tk.Frame(self.content, bg=WHITE, padx=20, pady=15,
                        highlightbackground=BORDER, highlightthickness=1)
        form.pack(fill="x")
        amount = self.form_entry(form, "Expense amount (KSh)")
        month = self.form_entry(form, "Month (YYYY-MM)", current_month())
        category = self.form_entry(form, "Category (e.g. Food, Transport, Bills)")
        note = self.form_entry(form, "Description / note")
        def add_expense():
            try:
                value = float(amount.get().strip())
                valid_month(month.get().strip())
                if value <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid entry", "Enter a positive amount and valid YYYY-MM month.")
                return
            self.data["expenses"].append({"amount": value, "month": month.get().strip(),
                                          "category": category.get().strip() or "Other",
                                          "note": note.get().strip()})
            try:
                save_data(self.data)
            except OSError as exc:
                self.data["expenses"].pop()
                messagebox.showerror("Save error", str(exc))
                return
            self.show_expenses()
        self.button(form, "RECORD EXPENSE", add_expense, NAVY2).pack(anchor="w", pady=13)

        month_now = current_month()
        spent = monthly_expenses(self.data).get(month_now, 0)
        budget = float(self.data.get("monthly_budget", 0))
        summary = tk.Frame(self.content, bg=WHITE, padx=15, pady=12)
        summary.pack(fill="x", pady=12)
        tk.Label(summary, text=f"{month_now} spending: {money(spent)}",
                 bg=WHITE, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(summary, text=f"Monthly expense budget: {money(budget) if budget else 'Not set'}",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(side="right")

        self.expense_tree = self.make_tree(self.content, ("month", "amount", "category", "note"),
                                           ("MONTH", "AMOUNT (KSh)", "CATEGORY", "DESCRIPTION"),
                                           (110, 140, 160, 350))
        for i, item in reversed(list(enumerate(self.data["expenses"]))):
            self.expense_tree.insert("", "end", iid=str(i),
                values=(item["month"], f"{item['amount']:,.2f}",
                        item.get("category", "Other"), item.get("note", "")))
        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", pady=8)
        self.button(actions, "EDIT SELECTED", self.edit_expense, NAVY2).pack(side="left", padx=4)
        self.button(actions, "DELETE SELECTED", self.delete_expense, RED).pack(side="left", padx=4)

    def edit_expense(self):
        idx = self.selected_index(self.expense_tree)
        if idx is None:
            return
        # Edit the common amount/month/note fields; category remains available in the record.
        self.edit_record_window("Edit expense", self.data["expenses"][idx], "expense", idx)

    def delete_expense(self):
        idx = self.selected_index(self.expense_tree)
        if idx is None:
            return
        if not messagebox.askyesno("Confirm deletion", "Delete the selected expense?"):
            return
        item = self.data["expenses"].pop(idx)
        try:
            save_data(self.data)
        except OSError as exc:
            self.data["expenses"].insert(idx, item)
            messagebox.showerror("Save error", str(exc))
            return
        self.show_expenses()

    def show_planning(self):
        self.activate("Planning & Projection", "Savings Planning")
        self.clear()
        self.heading("Planning & Projections",
                     "Set monthly goals and estimate when you could reach your overall savings target.")
        panel = tk.Frame(self.content, bg=WHITE, padx=22, pady=18,
                         highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="x")
        month = self.form_entry(panel, "Month for savings target (YYYY-MM)", current_month())
        target = self.form_entry(panel, "Savings target for that month (KSh)",
                                 self.data["monthly_targets"].get(current_month(), ""))
        def save_month_target():
            try:
                m = valid_month(month.get().strip())
                value = float(target.get().strip())
                if value < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid target", "Enter a valid month and a non-negative amount.")
                return
            previous = self.data["monthly_targets"].get(m)
            self.data["monthly_targets"][m] = value
            try:
                save_data(self.data)
            except OSError as exc:
                if previous is None:
                    self.data["monthly_targets"].pop(m, None)
                else:
                    self.data["monthly_targets"][m] = previous
                messagebox.showerror("Save error", str(exc))
                return
            messagebox.showinfo("Target saved", f"Monthly target for {m} is {money(value)}.")
            self.show_planning()
        self.button(panel, "SAVE MONTHLY TARGET", save_month_target).pack(anchor="w", pady=14)

        total = savings_total(self.data)
        remaining = max(0, self.data["target"] - total)
        avg = average_monthly_savings(self.data)
        projected = projected_completion(self.data)
        projection = tk.Frame(self.content, bg=WHITE, padx=22, pady=20,
                              highlightbackground=BORDER, highlightthickness=1)
        projection.pack(fill="x", pady=16)
        tk.Label(projection, text="Your savings projection", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 12))
        for label, value in [
            ("Current total savings", money(total)),
            ("Remaining to overall goal", money(remaining)),
            ("Average contribution per active month", money(avg)),
            ("Estimated completion", projected)
        ]:
            line = tk.Frame(projection, bg=WHITE)
            line.pack(fill="x", pady=5)
            tk.Label(line, text=label, bg=WHITE, fg=MUTED).pack(side="left")
            tk.Label(line, text=value, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(side="right")
        if avg > 0 and remaining > 0:
            tk.Label(projection,
                     text=f"At your historical average, you need approximately {ceil(remaining / avg)} more active-month contributions.",
                     bg=WHITE, fg=GREEN, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(12, 0))
        tk.Label(self.content, text="Monthly targets already set", bg=BG, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(4, 7))
        tree = self.make_tree(self.content, ("month", "target", "saved", "difference"),
                              ("MONTH", "TARGET (KSh)", "SAVED (KSh)", "REMAINING (KSh)"),
                              (140, 170, 170, 180))
        ms = monthly_savings(self.data)
        months = sorted(set(self.data["monthly_targets"]) | set(ms), reverse=True)
        for m in months:
            goal = monthly_target(self.data, m)
            saved = ms.get(m, 0)
            tree.insert("", "end", values=(m, f"{goal:,.2f}", f"{saved:,.2f}",
                                           f"{max(0, goal-saved):,.2f}" if goal else "—"))

    def show_reports(self):
        self.activate("Reports", "Financial Reports")
        self.clear()
        self.heading("Reports & Exports",
                     "Create portable reports of your savings, expenses and financial summary.")
        panel = tk.Frame(self.content, bg=WHITE, padx=22, pady=22,
                         highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="x")
        tk.Label(panel, text="Export your financial data", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 8))
        tk.Label(panel, text="Excel includes summary, savings, expenses and monthly targets sheets. PDF provides a printable summary.",
                 bg=WHITE, fg=MUTED, wraplength=750, justify="left").pack(anchor="w", pady=(0, 15))
        self.button(panel, "EXPORT EXCEL WORKBOOK", self.export_excel).pack(anchor="w", pady=5)
        self.button(panel, "EXPORT PDF REPORT", self.export_pdf, NAVY2).pack(anchor="w", pady=5)
        self.button(panel, "EXPORT SAVINGS CSV", self.export_savings_csv, MUTED).pack(anchor="w", pady=5)
        self.button(panel, "EXPORT EXPENSES CSV", self.export_expenses_csv, MUTED).pack(anchor="w", pady=5)

        summary = tk.Frame(self.content, bg=WHITE, padx=20, pady=18)
        summary.pack(fill="x", pady=18)
        tk.Label(summary, text="Report summary", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))
        for label, value in [
            ("Total savings", money(savings_total(self.data))),
            ("Total expenses recorded", money(sum(x["amount"] for x in self.data["expenses"]))),
            ("Overall savings target", money(self.data["target"])),
            ("Savings transactions", str(len(self.data["deposits"]))),
            ("Expense transactions", str(len(self.data["expenses"])))
        ]:
            tk.Label(summary, text=f"{label}:  {value}", bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 9)).pack(anchor="w", pady=3)

    def export_savings_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv")], initialfile="savings_report.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["Month", "Amount (KSh)", "Description"])
                for x in sorted(self.data["deposits"], key=lambda z: z["month"]):
                    w.writerow([x["month"], x["amount"], x.get("note", "")])
            messagebox.showinfo("Export complete", f"Saved to:\n{path}")
        except OSError as exc:
            messagebox.showerror("Export error", str(exc))

    def export_expenses_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv")], initialfile="expenses_report.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["Month", "Amount (KSh)", "Category", "Description"])
                for x in sorted(self.data["expenses"], key=lambda z: z["month"]):
                    w.writerow([x["month"], x["amount"], x.get("category", "Other"), x.get("note", "")])
            messagebox.showinfo("Export complete", f"Saved to:\n{path}")
        except OSError as exc:
            messagebox.showerror("Export error", str(exc))

    def export_excel(self):
        if Workbook is None:
            messagebox.showerror("Missing library", "Install openpyxl using:\npython -m pip install openpyxl")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                    filetypes=[("Excel workbook", "*.xlsx")], initialfile="personal_finance_report.xlsx")
        if not path:
            return
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Summary"
            rows = [
                ["PERSONAL FINANCE REPORT", ""],
                ["Generated", datetime.now().strftime("%Y-%m-%d %H:%M")],
                ["Starting balance (KSh)", self.data["starting_balance"]],
                ["Total savings (KSh)", savings_total(self.data)],
                ["Savings target (KSh)", self.data["target"]],
                ["Remaining (KSh)", max(0, self.data["target"] - savings_total(self.data))],
                ["Total expenses (KSh)", sum(x["amount"] for x in self.data["expenses"])],
                ["Projected completion", projected_completion(self.data)]
            ]
            for row in rows:
                ws.append(row)
            ws["A1"].font = Font(bold=True, size=15, color="FFFFFF")
            ws["A1"].fill = PatternFill("solid", fgColor="172554")
            ws.column_dimensions["A"].width = 30
            ws.column_dimensions["B"].width = 28

            savings = wb.create_sheet("Savings")
            savings.append(["Month", "Amount (KSh)", "Description"])
            for x in self.data["deposits"]:
                savings.append([x["month"], x["amount"], x.get("note", "")])

            expenses = wb.create_sheet("Expenses")
            expenses.append(["Month", "Amount (KSh)", "Category", "Description"])
            for x in self.data["expenses"]:
                expenses.append([x["month"], x["amount"], x.get("category", "Other"), x.get("note", "")])

            targets = wb.create_sheet("Monthly Targets")
            targets.append(["Month", "Target (KSh)", "Saved (KSh)", "Difference (KSh)"])
            ms = monthly_savings(self.data)
            for m, goal in sorted(self.data["monthly_targets"].items()):
                saved = ms.get(m, 0)
                targets.append([m, float(goal), saved, max(0, float(goal)-saved)])

            for sheet in wb.worksheets[1:]:
                for cell in sheet[1]:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="172554")
                for col in range(1, sheet.max_column + 1):
                    sheet.column_dimensions[get_column_letter(col)].width = 23
            wb.save(path)
            messagebox.showinfo("Export complete", f"Excel report saved to:\n{path}")
        except Exception as exc:
            messagebox.showerror("Excel export error", str(exc))

    def export_pdf(self):
        if SimpleDocTemplate is None:
            messagebox.showerror("Missing library", "Install reportlab using:\npython -m pip install reportlab")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf",
                    filetypes=[("PDF files", "*.pdf")], initialfile="personal_finance_report.pdf")
        if not path:
            return
        try:
            doc = SimpleDocTemplate(path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = [
                Paragraph("Personal Finance & Savings Report", styles["Title"]),
                Spacer(1, 10),
                Paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}", styles["Normal"]),
                Spacer(1, 14)
            ]
            summary = [
                ["Metric", "Value"],
                ["Starting balance", money(self.data["starting_balance"])],
                ["Total savings", money(savings_total(self.data))],
                ["Savings target", money(self.data["target"])],
                ["Remaining", money(max(0, self.data["target"] - savings_total(self.data)))],
                ["Total expenses", money(sum(x["amount"] for x in self.data["expenses"]))],
                ["Projected completion", projected_completion(self.data)]
            ]
            table = Table(summary, colWidths=[230, 230])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172554")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
            ]))
            story.extend([table, Spacer(1, 20),
                          Paragraph("Savings Transactions", styles["Heading2"])])
            data = [["Month", "Amount (KSh)", "Description"]]
            data += [[x["month"], f'{x["amount"]:,.2f}', x.get("note", "")[:45]]
                     for x in self.data["deposits"]]
            if len(data) == 1:
                data.append(["No records", "", ""])
            t = Table(data, repeatRows=1, colWidths=[90, 110, 260])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6)
            ]))
            story.append(t)
            story.extend([Spacer(1, 18), Paragraph("Expenses", styles["Heading2"])])
            exp = [["Month", "Amount (KSh)", "Category", "Description"]]
            exp += [[x["month"], f'{x["amount"]:,.2f}', x.get("category", "Other"),
                     x.get("note", "")[:30]] for x in self.data["expenses"]]
            if len(exp) == 1:
                exp.append(["No records", "", "", ""])
            et = Table(exp, repeatRows=1, colWidths=[75, 95, 100, 190])
            et.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 5)
            ]))
            story.append(et)
            doc.build(story)
            messagebox.showinfo("Export complete", f"PDF report saved to:\n{path}")
        except Exception as exc:
            messagebox.showerror("PDF export error", str(exc))

    def show_settings(self):
        self.activate("Settings & Backup", "Settings & Data Protection")
        self.clear()
        self.heading("Settings & Backup",
                     "Change your savings goal, set a target date and protect your financial records.")
        panel = tk.Frame(self.content, bg=WHITE, padx=22, pady=18,
                         highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="x")
        goal = self.form_entry(panel, "Overall savings target (KSh)", self.data["target"])
        deadline = self.form_entry(panel, "Target completion date (YYYY-MM-DD)",
                                   self.data.get("target_date", ""))
        budget = self.form_entry(panel, "Monthly expense budget (KSh)",
                                 self.data.get("monthly_budget", 0))
        def save_settings():
            try:
                g = float(goal.get().strip())
                b = float(budget.get().strip() or 0)
                d = deadline.get().strip()
                if g <= 0 or b < 0:
                    raise ValueError
                if d:
                    datetime.strptime(d, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Invalid settings",
                    "Enter a positive goal, non-negative budget and optional date in YYYY-MM-DD format.")
                return
            old = (self.data["target"], self.data.get("target_date", ""),
                   self.data.get("monthly_budget", 0))
            self.data["target"], self.data["target_date"], self.data["monthly_budget"] = g, d, b
            try:
                save_data(self.data)
            except OSError as exc:
                self.data["target"], self.data["target_date"], self.data["monthly_budget"] = old
                messagebox.showerror("Save error", str(exc))
                return
            self.sidebar_goal.config(text=money(g))
            messagebox.showinfo("Settings saved", "Your settings have been updated.")
            self.show_settings()
        self.button(panel, "SAVE SETTINGS", save_settings).pack(anchor="w", pady=15)

        backup = tk.Frame(self.content, bg=WHITE, padx=22, pady=18,
                          highlightbackground=BORDER, highlightthickness=1)
        backup.pack(fill="x", pady=16)
        tk.Label(backup, text="Backup & restore", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(backup, text="Create a separate copy of all your savings, expenses and settings, or restore a previous JSON backup.",
                 bg=WHITE, fg=MUTED, wraplength=760, justify="left").pack(anchor="w", pady=8)
        self.button(backup, "CREATE BACKUP", self.backup_data).pack(anchor="w", pady=5)
        self.button(backup, "RESTORE FROM BACKUP", self.restore_data, NAVY2).pack(anchor="w", pady=5)

        location = tk.Frame(self.content, bg=WHITE, padx=22, pady=14)
        location.pack(fill="x")
        tk.Label(location, text="Active data file", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(location, text=DATA_FILE, bg=WHITE, fg=MUTED,
                 wraplength=850, justify="left").pack(anchor="w", pady=5)

    def backup_data(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                    filetypes=[("JSON backup", "*.json")],
                    initialfile=f"savings_backup_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
        if not path:
            return
        try:
            save_data(self.data)
            shutil.copy2(DATA_FILE, path)
            messagebox.showinfo("Backup complete", f"Backup created:\n{path}")
        except OSError as exc:
            messagebox.showerror("Backup error", str(exc))

    def restore_data(self):
        path = filedialog.askopenfilename(filetypes=[("JSON backup", "*.json")])
        if not path:
            return
        if os.path.abspath(path) == os.path.abspath(DATA_FILE):
            messagebox.showwarning("Choose backup", "Choose a backup file, not the active database.")
            return
        if not messagebox.askyesno("Confirm restore",
            "Restoring replaces the current records. Create a backup first if you may need the current data.\n\nContinue?"):
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                candidate = json.load(f)
            # Validate with same compatibility rules before replacing active data.
            candidate.setdefault("starting_balance", 0)
            candidate.setdefault("deposits", [])
            candidate.setdefault("target", DEFAULT_TARGET)
            candidate.setdefault("target_date", "")
            candidate.setdefault("monthly_targets", {})
            candidate.setdefault("expenses", [])
            candidate["starting_balance"] = float(candidate["starting_balance"])
            candidate["target"] = float(candidate["target"])
            if candidate["starting_balance"] < 0 or candidate["target"] <= 0:
                raise ValueError("Invalid balance or target.")
            if not isinstance(candidate["deposits"], list) or not isinstance(candidate["expenses"], list):
                raise ValueError("Invalid transaction lists.")
            for x in candidate["deposits"] + candidate["expenses"]:
                x["amount"] = float(x["amount"])
                valid_month(x["month"])
                if x["amount"] <= 0:
                    raise ValueError("Transaction amount must be positive.")
            for m, v in candidate["monthly_targets"].items():
                valid_month(m)
                if float(v) < 0:
                    raise ValueError("Monthly target cannot be negative.")
            if candidate["target_date"]:
                datetime.strptime(candidate["target_date"], "%Y-%m-%d")
            save_data(candidate)
            self.data = candidate
            self.sidebar_goal.config(text=money(self.data["target"]))
            messagebox.showinfo("Restore complete", "Backup restored successfully.")
            self.show_dashboard()
        except (OSError, ValueError, TypeError, KeyError) as exc:
            messagebox.showerror("Restore failed", f"The backup was not restored.\n\n{exc}")

    def show_monthly_reminder(self):
        m = current_month()
        goal = monthly_target(self.data, m)
        if goal <= 0:
            return
        saved = monthly_savings(self.data).get(m, 0)
        if saved < goal:
            gap = goal - saved
            messagebox.showinfo("Monthly savings reminder",
                f"Your savings target for {m} is {money(goal)}.\n"
                f"You have saved {money(saved)} so far.\n"
                f"You have {money(gap)} left to meet this month's target.")

if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceTracker(root)
    root.mainloop()
