
import pandas as pd
from pathlib import Path


# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Excel dataset location
DATA_PATH = BASE_DIR / "data" / "support_tickets.xlsx"


# Required columns
REQUIRED_COLUMNS = [
    "ticket_id",
    "created_at",
    "category",
    "priority",
    "status",
    "response_time_hrs",
    "resolution_time_hrs",
    "agent_id",
    "customer_rating",
    "issue_summary"
]


def load_data():

    # Check whether Excel file exists
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {DATA_PATH}"
        )

    # Read Excel file
    df = pd.read_excel(DATA_PATH)

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Remove unnecessary spaces from text columns
    text_columns = [
        "ticket_id",
        "category",
        "priority",
        "status",
        "agent_id",
        "issue_summary"
    ]

    for col in text_columns:
        df[col] = df[col].astype("string").str.strip()

    # Convert created_at to datetime
    df["created_at"] = pd.to_datetime(
        df["created_at"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        "response_time_hrs",
        "resolution_time_hrs",
        "customer_rating"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Remove duplicate ticket IDs
    df = df.drop_duplicates(
        subset=["ticket_id"]
    ).reset_index(drop=True)

    print("Dataset loaded successfully!")

    return df


def get_dataset_summary(df):

    print("\n========== DATASET SUMMARY ==========")

    print("Total tickets:", len(df))

    print("\nTicket status:")
    print(df["status"].value_counts())

    print("\nTicket priority:")
    print(df["priority"].value_counts())

    print("\nTicket category:")
    print(df["category"].value_counts())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\n=====================================")


if __name__ == "__main__":

    data = load_data()

    get_dataset_summary(data)
