import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "customer_churn_data.csv"
SUMMARY_FILE = BASE_DIR / "churn_analysis_report.txt"
CHART_FILE = BASE_DIR / "churn_analysis_chart.png"


def main():
    data = pd.read_csv(INPUT_FILE)

    # Basic data validation
    required_columns = [
        "Customer_ID", "Tenure_Months", "Logins_Last_30_Days",
        "Active_Days_Last_30_Days", "Support_Contacts",
        "Feature_Usage_Count", "Churn"
    ]
    missing_columns = [col for col in required_columns if col not in data.columns]
    if missing_columns:
        print("Missing required columns:", missing_columns)
        return

    data = data.drop_duplicates(subset="Customer_ID")
    numeric_columns = [
        "Tenure_Months", "Logins_Last_30_Days",
        "Active_Days_Last_30_Days", "Support_Contacts",
        "Feature_Usage_Count"
    ]
    for col in numeric_columns:
        data[col] = pd.to_numeric(data[col], errors="coerce")
        data[col] = data[col].fillna(data[col].median())

    data["Churn"] = data["Churn"].astype(str).str.strip().str.title()
    data = data[data["Churn"].isin(["Yes", "No"])]

    total_customers = len(data)
    churned = int((data["Churn"] == "Yes").sum())
    retained = int((data["Churn"] == "No").sum())
    churn_rate = (churned / total_customers * 100) if total_customers else 0

    churn_group = data.groupby("Churn")[numeric_columns].mean().round(2)

    # Compare churned and retained customers visually.
    churn_counts = data["Churn"].value_counts().reindex(["No", "Yes"], fill_value=0)
    plt.figure(figsize=(7, 5))
    churn_counts.plot(kind="bar")
    plt.title("Customer Churn: Retained vs Cancelled")
    plt.xlabel("Customer Status (No = Retained, Yes = Churned)")
    plt.ylabel("Number of Customers")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHART_FILE)
    plt.close()

    report = [
        "CUSTOMER CHURN ANALYSIS REPORT",
        "================================",
        f"Total customers analyzed: {total_customers}",
        f"Customers who cancelled (Churn = Yes): {churned}",
        f"Customers retained (Churn = No): {retained}",
        f"Churn rate: {churn_rate:.2f}%",
        "",
        "AVERAGE CUSTOMER BEHAVIOUR BY CHURN STATUS",
        churn_group.to_string(),
        "",
        "KEY OBSERVATIONS",
        "- Compare tenure, logins, active days, support contacts and feature usage.",
        "- Lower activity and shorter tenure may be associated with churn in this sample.",
        "- These are patterns in the sample dataset, not proof that one factor causes churn.",
        "",
        "RETENTION SUGGESTIONS",
        "1. Contact customers whose login and active-day counts are falling.",
        "2. Provide onboarding guidance to new customers.",
        "3. Offer helpful support and resolve repeated customer problems.",
        "4. Promote useful features so customers get more value from the service.",
        "",
        "Note: This is a sample educational dataset created for this internship task."
    ]
    SUMMARY_FILE.write_text("\\n".join(report), encoding="utf-8")

    print("CUSTOMER CHURN ANALYSIS COMPLETED")
    print(f"Total customers: {total_customers}")
    print(f"Churned customers: {churned}")
    print(f"Retained customers: {retained}")
    print(f"Churn rate: {churn_rate:.2f}%")
    print(f"Report saved: {SUMMARY_FILE.name}")
    print(f"Chart saved: {CHART_FILE.name}")


if __name__ == "__main__":
    main()
