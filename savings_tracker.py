
import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from collections import defaultdict

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ============================================
# PERSONAL SAVINGS TRACKER - STAGE 3
# GUI DESKTOP APPLICATION
# ============================================

TARGET = 230000
DATA_FILE = "savings_data.json"


# --------------------------------------------
# DATA MANAGEMENT
# --------------------------------------------

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)

            if not isinstance(data.get("deposits"), list):
                raise ValueError("Invalid savings records.")

            if "starting_balance" not in data:
                raise ValueError("Starting balance is missing.")

            return data

        except (json.JSONDecodeError, ValueError, OSError) as error:
            messagebox.showerror(
                "Data Error",
                f"Could not read your savings data:\n{error}"
            )
            raise SystemExit

    balance = tk.simpledialog.askfloat(
        "Initial Savings",
        "How much do you currently have saved? (KSh)",
        minvalue=0
    )

    if balance is None:
        raise SystemExit

    data = {
        "starting_balance": balance,
        "deposits": []
    }

    save_data(data)
    return data


def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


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


# --------------------------------------------
# MAIN APPLICATION
# --------------------------------------------

class SavingsTracker:

    def __init__(self, root):

        self.root = root
        self.root.title("Personal Savings Tracker")
        self.root.geometry("1100x720")
        self.root.minsize(900, 600)

        self.data = load_data()

        self.setup_style()
        self.create_header()
        self.create_tabs()

        self.refresh_all()

    # ----------------------------------------
    # APPLICATION STYLE
    # ----------------------------------------

    def setup_style(self):

        self.root.configure(bg="#F3F6F9")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background="#F3F6F9",
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            padding=(20, 12),
            font=("Arial", 10, "bold")
        )

        style.configure(
            "Treeview",
            rowheight=30,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )

        style.configure(
            "Horizontal.TProgressbar",
            thickness=18,
            background="#16A34A",
            troughcolor="#DDE5E0"
        )

    # ----------------------------------------
    # HEADER
    # ----------------------------------------

    def create_header(self):

        header = tk.Frame(
            self.root,
            bg="#172554",
            height=90
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        title = tk.Label(
            header,
            text="MY SAVINGS TRACKER",
            font=("Arial", 22, "bold"),
            bg="#172554",
            fg="white"
        )

        title.pack(side="left", padx=30, pady=25)

        subtitle = tk.Label(
            header,
            text="YOUR JOURNEY TO KSH 230,000",
            font=("Arial", 10),
            bg="#172554",
            fg="#BFDBFE"
        )

        subtitle.pack(side="right", padx=30)

    # ----------------------------------------
    # TABS
    # ----------------------------------------

    def create_tabs(self):

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.dashboard_tab = ttk.Frame(self.tabs)
        self.add_tab = ttk.Frame(self.tabs)
        self.history_tab = ttk.Frame(self.tabs)
        self.analytics_tab = ttk.Frame(self.tabs)

        self.tabs.add(
            self.dashboard_tab,
            text="Dashboard"
        )

        self.tabs.add(
            self.add_tab,
            text="Add Savings"
        )

        self.tabs.add(
            self.history_tab,
            text="History"
        )

        self.tabs.add(
            self.analytics_tab,
            text="Analytics"
        )

        self.create_dashboard()
        self.create_add_form()
        self.create_history()
        self.create_analytics()

    # ----------------------------------------
    # DASHBOARD
    # ----------------------------------------

    def create_dashboard(self):

        frame = self.dashboard_tab

        tk.Label(
            frame,
            text="Financial Overview",
            font=("Arial", 19, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        cards = tk.Frame(frame)
        cards.pack(fill="x", padx=15)

        self.total_label = self.create_card(
            cards, "TOTAL SAVINGS", "#15803D"
        )

        self.remaining_label = self.create_card(
            cards, "REMAINING", "#1D4ED8"
        )

        self.target_label = self.create_card(
            cards, "SAVINGS TARGET", "#7C3AED"
        )

        self.progress_label = self.create_card(
            cards, "TARGET COMPLETED", "#EA580C"
        )

        tk.Label(
            frame,
            text="Overall Savings Progress",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=25, pady=(30, 10))

        self.progress_bar = ttk.Progressbar(
            frame,
            maximum=100,
            style="Horizontal.TProgressbar"
        )

        self.progress_bar.pack(
            fill="x",
            padx=25
        )

        self.progress_text = tk.Label(
            frame,
            text="0% completed",
            font=("Arial", 11, "bold")
        )

        self.progress_text.pack(
            anchor="e",
            padx=25,
            pady=8
        )

        self.stats_label = tk.Label(
            frame,
            text="",
            font=("Arial", 11),
            justify="left",
            anchor="w"
        )

        self.stats_label.pack(
            fill="x",
            padx=25,
            pady=25
        )

        tk.Button(
            frame,
            text="+ ADD NEW SAVINGS",
            bg="#15803D",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            command=lambda: self.tabs.select(
                self.add_tab
            )
        ).pack(anchor="w", padx=25)

    def create_card(self, parent, title, color):

        card = tk.Frame(
            parent,
            bg="white",
            padx=15,
            pady=15,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        value = tk.Label(
            card,
            text="KSh 0",
            font=("Arial", 16, "bold"),
            bg="white",
            fg=color
        )

        value.pack(anchor="w", pady=12)

        return value

    # ----------------------------------------
    # ADD SAVINGS FORM
    # ----------------------------------------

    def create_add_form(self):

        frame = self.add_tab

        tk.Label(
            frame,
            text="Record Your Savings",
            font=("Arial", 20, "bold")
        ).pack(pady=30)

        form = tk.Frame(frame, padx=40, pady=20)
        form.pack()

        tk.Label(
            form,
            text="Amount Saved (KSh)",
            font=("Arial", 11)
        ).grid(row=0, column=0, sticky="w", pady=12)

        self.amount_entry = ttk.Entry(
            form,
            width=35,
            font=("Arial", 12)
        )

        self.amount_entry.grid(
            row=0, column=1, pady=12, padx=15
        )

        tk.Label(
            form,
            text="Saving Month (YYYY-MM)",
            font=("Arial", 11)
        ).grid(row=1, column=0, sticky="w", pady=12)

        self.month_entry = ttk.Entry(
            form,
            width=35,
            font=("Arial", 12)
        )

        self.month_entry.grid(
            row=1, column=1, pady=12, padx=15
        )

        self.month_entry.insert(
            0, datetime.now().strftime("%Y-%m")
        )

        tk.Label(
            form,
            text="Description",
            font=("Arial", 11)
        ).grid(row=2, column=0, sticky="w", pady=12)

        self.note_entry = ttk.Entry(
            form,
            width=35,
            font=("Arial", 12)
        )

        self.note_entry.grid(
            row=2, column=1, pady=12, padx=15
        )

        tk.Button(
            form,
            text="SAVE DEPOSIT",
            bg="#15803D",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=25,
            pady=12,
            relief="flat",
            command=self.add_savings
        ).grid(
            row=3,
            column=1,
            sticky="w",
            pady=25,
            padx=15
        )

    def add_savings(self):

        amount_text = self.amount_entry.get().strip()
        month = self.month_entry.get().strip()
        note = self.note_entry.get().strip()

        try:
            amount = float(amount_text)

            if amount <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Amount",
                "Enter a valid amount greater than zero."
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
            f"KSh {amount:,.2f} successfully added!"
        )

        self.amount_entry.delete(0, tk.END)
        self.note_entry.delete(0, tk.END)

        self.refresh_all()

        self.tabs.select(self.dashboard_tab)

    # ----------------------------------------
    # SAVINGS HISTORY
    # ----------------------------------------

    def create_history(self):

        frame = self.history_tab

        tk.Label(
            frame,
            text="Transaction History",
            font=("Arial", 19, "bold")
        ).pack(anchor="w", padx=20, pady=20)

        columns = (
            "month",
            "amount",
            "description"
        )

        self.history_table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        self.history_table.heading(
            "month", text="MONTH"
        )

        self.history_table.heading(
            "amount", text="AMOUNT (KSh)"
        )

        self.history_table.heading(
            "description", text="DESCRIPTION"
        )

        self.history_table.column(
            "month", width=150
        )

        self.history_table.column(
            "amount", width=200
        )

        self.history_table.column(
            "description", width=350
        )

        self.history_table.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

    def refresh_history(self):

        for row in self.history_table.get_children():
            self.history_table.delete(row)

        for item in sorted(
            self.data["deposits"],
            key=lambda x: x["month"],
            reverse=True
        ):

            self.history_table.insert(
                "",
                "end",
                values=(
                    item["month"],
                    f"{item['amount']:,.2f}",
                    item.get("note", "")
                )
            )

    # ----------------------------------------
    # ANALYTICS
    # ----------------------------------------

    def create_analytics(self):

        frame = self.analytics_tab

        tk.Label(
            frame,
            text="Savings Analytics",
            font=("Arial", 19, "bold")
        ).pack(pady=15)

        self.figure = Figure(
            figsize=(9, 5),
            dpi=100
        )

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=frame
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        tk.Button(
            frame,
            text="REFRESH CHARTS",
            command=self.refresh_charts
        ).pack(pady=10)

    def refresh_charts(self):

        monthly = get_monthly_totals(self.data)

        self.figure.clear()

        if not monthly:
            ax = self.figure.add_subplot(111)
            ax.text(
                0.5, 0.5,
                "No savings records yet",
                ha="center",
                va="center"
            )

            ax.set_axis_off()
            self.canvas.draw()
            return

        months = list(monthly.keys())
        amounts = list(monthly.values())

        cumulative = []
        running = float(self.data["starting_balance"])

        for amount in amounts:
            running += amount
            cumulative.append(running)

        ax1 = self.figure.add_subplot(211)

        ax1.bar(
            months,
            amounts,
            label="Monthly Savings"
        )

        ax1.set_title("Monthly Savings")
        ax1.set_ylabel("KSh")
        ax1.tick_params(axis="x", rotation=30)
        ax1.grid(axis="y", alpha=0.3)
        ax1.legend()

        ax2 = self.figure.add_subplot(212)

        ax2.plot(
            months,
            cumulative,
            marker="o",
            label="Cumulative Savings"
        )

        ax2.axhline(
            TARGET,
            linestyle="--",
            label="KSh 230,000 Target"
        )

        ax2.set_title("Overall Savings Progress")
        ax2.set_ylabel("KSh")
        ax2.tick_params(axis="x", rotation=30)
        ax2.grid(alpha=0.3)
        ax2.legend()

        self.figure.tight_layout()
        self.canvas.draw()

    # ----------------------------------------
    # REFRESH DASHBOARD
    # ----------------------------------------

    def refresh_dashboard(self):

        total = get_total(self.data)

        remaining = max(0, TARGET - total)

        progress = total / TARGET * 100

        self.total_label.config(
            text=f"KSh {total:,.2f}"
        )

        self.remaining_label.config(
            text=f"KSh {remaining:,.2f}"
        )

        self.target_label.config(
            text=f"KSh {TARGET:,.2f}"
        )

        self.progress_label.config(
            text=f"{progress:.2f}%"
        )

        self.progress_bar["value"] = min(
            progress, 100
        )

        self.progress_text.config(
            text=f"{progress:.2f}% completed"
        )

        monthly = get_monthly_totals(self.data)

        if monthly:

            average = sum(monthly.values()) / len(monthly)

            best = max(monthly, key=monthly.get)

            stats = (
                f"ACTIVE SAVING MONTHS: {len(monthly)}\n"
                f"TOTAL TRANSACTIONS: {len(self.data['deposits'])}\n"
                f"AVERAGE MONTHLY SAVINGS: KSh {average:,.2f}\n"
                f"BEST SAVING MONTH: {best}\n"
                f"BEST MONTH CONTRIBUTION: KSh {monthly[best]:,.2f}\n"
            )

        else:
            stats = "No monthly savings recorded yet."

        self.stats_label.config(text=stats)

    def refresh_all(self):

        self.refresh_dashboard()
        self.refresh_history()
        self.refresh_charts()


# --------------------------------------------
# RUN APPLICATION
# --------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()

    app = SavingsTracker(root)

    root.mainloop()
