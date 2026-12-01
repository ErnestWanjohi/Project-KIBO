
import json
import os
from datetime import datetime
from collections import defaultdict

import matplotlib.pyplot as plt

# ==========================================
# PERSONAL SAVINGS TRACKER - STAGE 2
# ==========================================

TARGET = 230000
DATA_FILE = "savings_data.json"


# LOAD DATA
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)

    print("\nWELCOME TO YOUR SAVINGS TRACKER")

    while True:
        try:
            balance = float(input("Enter current savings (KSh): "))
            if balance < 0:
                print("Balance cannot be negative.")
                continue
            break
        except ValueError:
            print("Enter a valid amount.")

    data = {
        "starting_balance": balance,
        "deposits": []
    }

    save_data(data)
    return data


# SAVE DATA
def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


# TOTAL SAVINGS
def get_total(data):
    return data["starting_balance"] + sum(
        item["amount"] for item in data["deposits"]
    )


# MONTHLY TOTALS
def get_monthly_totals(data):
    monthly = defaultdict(float)

    for item in data["deposits"]:
        monthly[item["month"]] += item["amount"]

    return dict(sorted(monthly.items()))


# ADD SAVINGS
def add_savings(data):
    print("\n--- ADD SAVINGS ---")

    while True:
        try:
            amount = float(input("Amount saved (KSh): "))
            if amount <= 0:
                print("Enter an amount greater than zero.")
                continue
            break
        except ValueError:
            print("Invalid amount.")

    while True:
        month = input("Month (YYYY-MM): ").strip()

        try:
            datetime.strptime(month, "%Y-%m")
            break
        except ValueError:
            print("Use YYYY-MM format. Example: 2026-12")

    note = input("Description (optional): ").strip()

    data["deposits"].append({
        "amount": amount,
        "month": month,
        "note": note
    })

    save_data(data)

    print("\nSavings successfully recorded!")
    print(f"Total savings: KSh {get_total(data):,.2f}")


# DASHBOARD
def dashboard(data):
    total = get_total(data)
    remaining = max(0, TARGET - total)
    progress = total / TARGET * 100

    print("\n========== SAVINGS DASHBOARD ==========")
    print(f"Target:          KSh {TARGET:,.2f}")
    print(f"Starting balance: KSh {data['starting_balance']:,.2f}")
    print(f"Total savings:   KSh {total:,.2f}")
    print(f"Remaining:       KSh {remaining:,.2f}")
    print(f"Progress:        {progress:.2f}%")

    bar = "#" * int(min(progress, 100) / 2)
    print(f"\n[{bar:<50}] {progress:.2f}%")

    monthly = get_monthly_totals(data)

    if monthly:
        average = sum(monthly.values()) / len(monthly)

        print("\n--- KEY STATISTICS ---")
        print(f"Number of transactions: {len(data['deposits'])}")
        print(f"Active saving months: {len(monthly)}")
        print(f"Average monthly savings: KSh {average:,.2f}")

        best = max(monthly, key=monthly.get)

        print(f"Best saving month: {best}")
        print(f"Best month amount: KSh {monthly[best]:,.2f}")

        if remaining > 0 and average > 0:
            print(f"Estimated months remaining: {remaining / average:.1f}")

    else:
        print("\nNo monthly savings recorded yet.")

    if total >= TARGET:
        print("\nCONGRATULATIONS! YOU HAVE REACHED YOUR TARGET!")

    print("=======================================")


# MONTHLY ANALYSIS
def monthly_analysis(data):
    monthly = get_monthly_totals(data)

    print("\n========== MONTHLY ANALYSIS ==========")

    if not monthly:
        print("No monthly records available.")
        return

    previous = None

    for month, amount in monthly.items():
        print(f"\nMonth: {month}")
        print(f"Savings: KSh {amount:,.2f}")

        if previous is not None:
            difference = amount - previous

            if previous != 0:
                change = difference / previous * 100
                print(f"Change: {change:+.2f}%")
            else:
                print("Percentage change: Not available")

            if difference > 0:
                print("Performance: Savings increased")
            elif difference < 0:
                print("Performance: Savings decreased")
            else:
                print("Performance: No change")

        else:
            print("First recorded month.")

        previous = amount

    best = max(monthly, key=monthly.get)
    worst = min(monthly, key=monthly.get)

    print("\n--- MONTHLY PERFORMANCE SUMMARY ---")
    print(f"Highest: {best} - KSh {monthly[best]:,.2f}")
    print(f"Lowest: {worst} - KSh {monthly[worst]:,.2f}")


# ANNUAL ANALYSIS
def annual_analysis(data):
    yearly = defaultdict(float)

    for item in data["deposits"]:
        year = item["month"][:4]
        yearly[year] += item["amount"]

    print("\n========== ANNUAL ANALYSIS ==========")

    if not yearly:
        print("No annual records available.")
        return

    for year, amount in sorted(yearly.items()):
        print(f"{year}: KSh {amount:,.2f}")

    best_year = max(yearly, key=yearly.get)

    print("\nBest saving year:", best_year)
    print(f"Total saved that year: KSh {yearly[best_year]:,.2f}")


# SAVINGS TREND CHART
def savings_chart(data):
    monthly = get_monthly_totals(data)

    if not monthly:
        print("Record some savings before generating charts.")
        return

    months = list(monthly.keys())
    amounts = list(monthly.values())

    cumulative = []
    running_total = data["starting_balance"]

    for amount in amounts:
        running_total += amount
        cumulative.append(running_total)

    plt.figure(figsize=(12, 6))

    plt.plot(
        months,
        amounts,
        marker="o",
        label="Monthly Savings"
    )

    plt.title("Monthly Savings Trend")
    plt.xlabel("Month")
    plt.ylabel("Amount (KSh)")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(12, 6))

    plt.plot(
        months,
        cumulative,
        marker="o",
        label="Cumulative Savings"
    )

    plt.axhline(
        y=TARGET,
        linestyle="--",
        label="KSh 230,000 Target"
    )

    plt.title("Progress Towards Savings Target")
    plt.xlabel("Month")
    plt.ylabel("Total Savings (KSh)")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


# SAVINGS HISTORY
def savings_history(data):
    print("\n========== SAVINGS HISTORY ==========")

    if not data["deposits"]:
        print("No records available.")
        return

    for index, item in enumerate(data["deposits"], 1):
        print(
            f"{index}. {item['month']} | "
            f"KSh {item['amount']:,.2f} | "
            f"{item.get('note', '')}"
        )


# TARGET PLANNER
def target_planner(data):
    total = get_total(data)
    remaining = max(0, TARGET - total)

    print("\n========== TARGET PLANNER ==========")
    print(f"Current savings: KSh {total:,.2f}")
    print(f"Remaining: KSh {remaining:,.2f}")

    if remaining == 0:
        print("You have already achieved your target!")
        return

    try:
        months = int(input("In how many months do you want to reach your target? "))

        if months <= 0:
            print("Enter a positive number of months.")
            return

        required = remaining / months

        print(f"\nYou need to save KSh {required:,.2f} monthly.")
        print(f"Weekly equivalent: KSh {required * 12 / 52:,.2f}")

    except ValueError:
        print("Please enter a valid number of months.")


# MAIN MENU
def main():
    data = load_data()

    while True:
        print("\n=======================================")
        print("       PERSONAL SAVINGS TRACKER")
        print("=======================================")
        print("1. View Dashboard")
        print("2. Add Savings")
        print("3. Monthly Analysis")
        print("4. Annual Analysis")
        print("5. View Savings Charts")
        print("6. Savings History")
        print("7. Target Planner")
        print("8. Exit")
        print("=======================================")

        choice = input("Select an option: ").strip()

        if choice == "1":
            dashboard(data)

        elif choice == "2":
            add_savings(data)

        elif choice == "3":
            monthly_analysis(data)

        elif choice == "4":
            annual_analysis(data)

        elif choice == "5":
            savings_chart(data)

        elif choice == "6":
            savings_history(data)

        elif choice == "7":
            target_planner(data)

        elif choice == "8":
            print("\nYour records have been saved.")
            print("Keep pushing towards KSh 230,000!")
            break

        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
