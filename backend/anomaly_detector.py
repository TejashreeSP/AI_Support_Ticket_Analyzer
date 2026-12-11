
import pandas as pd


# =========================================================
# 1. DETECT LONG RESOLUTION TIMES
# =========================================================

def detect_long_resolution_tickets(df, threshold=48):
    """
    Find resolved tickets that took longer than the threshold.
    Default threshold: 48 hours.
    """

    result = df[
        (df["status"].str.lower() == "resolved")
        &
        (df["resolution_time_hrs"] > threshold)
    ]

    return result[
        [
            "ticket_id",
            "category",
            "priority",
            "status",
            "resolution_time_hrs",
            "agent_id"
        ]
    ].sort_values(
        by="resolution_time_hrs",
        ascending=False
    )


# =========================================================
# 2. DETECT HIGH-PRIORITY UNRESOLVED TICKETS
# =========================================================

def detect_old_unresolved_tickets(df, threshold=24):
    """
    Find Open or Escalated High/Critical tickets
    that have been unresolved for more than 24 hours.

    Uses response_time_hrs as the available age indicator
    because the dataset does not contain a separate
    last-updated or current-age column.
    """

    result = df[
        (df["status"].str.lower() != "resolved")
        &
        (df["priority"].str.lower().isin(["high", "critical"]))
        &
        (df["response_time_hrs"] > threshold)
    ]

    return result[
        [
            "ticket_id",
            "category",
            "priority",
            "status",
            "response_time_hrs",
            "agent_id",
            "issue_summary"
        ]
    ].sort_values(
        by="response_time_hrs",
        ascending=False
    )


# =========================================================
# 3. DETECT CRITICAL UNRESOLVED TICKETS
# =========================================================

def detect_critical_unresolved_tickets(df):
    """
    Find all critical tickets that are not resolved.
    """

    result = df[
        (df["priority"].str.lower() == "critical")
        &
        (df["status"].str.lower() != "resolved")
    ]

    return result[
        [
            "ticket_id",
            "priority",
            "status",
            "agent_id",
            "issue_summary"
        ]
    ]


# =========================================================
# 4. GENERATE ANOMALY SUMMARY
# =========================================================

def detect_all_anomalies(df):
    """
    Run all anomaly detection functions and
    return a combined summary.
    """

    long_resolution = detect_long_resolution_tickets(df)

    old_unresolved = detect_old_unresolved_tickets(df)

    critical_unresolved = detect_critical_unresolved_tickets(df)

    return {
        "long_resolution_tickets": {
            "count": len(long_resolution),
            "records": long_resolution.to_dict(orient="records")
        },

        "old_high_priority_unresolved_tickets": {
            "count": len(old_unresolved),
            "records": old_unresolved.to_dict(orient="records")
        },

        "critical_unresolved_tickets": {
            "count": len(critical_unresolved),
            "records": critical_unresolved.to_dict(orient="records")
        },

        "total_detected": (
            len(long_resolution)
            + len(old_unresolved)
            + len(critical_unresolved)
        )
    }


# =========================================================
# 5. TEST ANOMALY DETECTION
# =========================================================

if __name__ == "__main__":

    from data_loader import load_data

    df = load_data()

    print("\n========== ANOMALY DETECTION ==========")

    print("\n1. Long resolution time tickets (over 48 hours):")

    long_tickets = detect_long_resolution_tickets(df)

    print("Count:", len(long_tickets))
    print(long_tickets.head(10).to_string(index=False))

    print("\n2. Old high-priority unresolved tickets (over 24 hours):")

    old_tickets = detect_old_unresolved_tickets(df)

    print("Count:", len(old_tickets))
    print(old_tickets.head(10).to_string(index=False))

    print("\n3. Critical unresolved tickets:")

    critical_tickets = detect_critical_unresolved_tickets(df)

    print("Count:", len(critical_tickets))
    print(critical_tickets.head(10).to_string(index=False))

    print("\n4. Overall anomaly summary:")

    summary = detect_all_anomalies(df)

    print("Total detected:", summary["total_detected"])

    print("\n=======================================")
