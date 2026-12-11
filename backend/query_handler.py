
import pandas as pd


# =========================================================
# 1. COUNT TICKETS
# =========================================================

def get_ticket_count(df, status=None, priority=None, category=None):
    """
    Count tickets using optional filters.
    """

    filtered_df = df.copy()

    if status:
        filtered_df = filtered_df[
            filtered_df["status"].str.lower() == status.lower()
        ]

    if priority:
        filtered_df = filtered_df[
            filtered_df["priority"].str.lower() == priority.lower()
        ]

    if category:
        filtered_df = filtered_df[
            filtered_df["category"].str.lower() == category.lower()
        ]

    return len(filtered_df)


# =========================================================
# 2. SUMMARY FUNCTIONS
# =========================================================

def get_status_summary(df):
    """Return the number of tickets in each status."""
    return df["status"].value_counts().to_dict()


def get_priority_summary(df):
    """Return the number of tickets in each priority."""
    return df["priority"].value_counts().to_dict()


def get_category_summary(df):
    """Return the number of tickets in each category."""
    return df["category"].value_counts().to_dict()


# =========================================================
# 3. AGENT PERFORMANCE
# =========================================================

def get_top_resolving_agent(df):
    """Find the agent who resolved the most tickets."""

    resolved_df = df[
        df["status"].str.lower() == "resolved"
    ]

    if resolved_df.empty:
        return None

    agent_counts = resolved_df.groupby("agent_id").size()
    top_agent = agent_counts.idxmax()

    return {
        "agent_id": str(top_agent),
        "resolved_tickets": int(agent_counts.max())
    }


def get_lowest_rated_agent(df):
    """Find the agent with the lowest average customer rating."""

    rated_df = df.dropna(
        subset=["customer_rating", "agent_id"]
    )

    if rated_df.empty:
        return None

    agent_ratings = (
        rated_df.groupby("agent_id")["customer_rating"]
        .mean()
        .sort_values()
    )

    lowest_agent = agent_ratings.index[0]

    return {
        "agent_id": str(lowest_agent),
        "average_rating": round(
            float(agent_ratings.iloc[0]), 2
        )
    }


# =========================================================
# 4. CUSTOMER RATINGS
# =========================================================

def get_average_rating(df, category=None):
    """Calculate average customer rating."""

    filtered_df = df.copy()

    if category:
        filtered_df = filtered_df[
            filtered_df["category"].str.lower()
            == category.lower()
        ]

    ratings = filtered_df["customer_rating"].dropna()

    if ratings.empty:
        return None

    return round(float(ratings.mean()), 2)


# =========================================================
# 5. CRITICAL UNRESOLVED TICKETS
# =========================================================

def get_critical_unresolved_tickets(df):
    """
    Find critical tickets that are not resolved.
    Unresolved includes Open and Escalated tickets.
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
# 6. RULE-BASED QUESTION ANALYSIS
# =========================================================

def analyze_question(df, question):
    """
    Handle common natural-language questions.
    This is the initial rule-based version.
    """

    q = question.lower().strip()

    if "open" in q and "ticket" in q:
        count = get_ticket_count(df, status="Open")
        return f"There are {count} open tickets."

    if "critical" in q and (
        "unresolved" in q or "not resolved" in q
    ):
        count = len(get_critical_unresolved_tickets(df))
        return f"There are {count} critical unresolved tickets."

    if "resolved the most" in q or "most tickets" in q:
        result = get_top_resolving_agent(df)

        if result is None:
            return "No resolved tickets found."

        return (
            f"Agent {result['agent_id']} resolved "
            f"{result['resolved_tickets']} tickets."
        )

    if "lowest average" in q or "lowest rating" in q:
        result = get_lowest_rated_agent(df)

        if result is None:
            return "No customer ratings available."

        return (
            f"Agent {result['agent_id']} has the lowest "
            f"average customer rating of "
            f"{result['average_rating']}."
        )

    if "average customer rating" in q:
        category = None

        if "technical" in q:
            category = "Technical"
        elif "billing" in q:
            category = "Billing"
        elif "general" in q:
            category = "General"

        rating = get_average_rating(df, category)

        if rating is None:
            return "No customer ratings available."

        if category:
            return (
                f"The average customer rating for "
                f"{category} is {rating}."
            )

        return f"The average customer rating is {rating}."

    if (
        "highest number of tickets" in q
        or "most tickets by category" in q
    ):
        summary = get_category_summary(df)

        if not summary:
            return "No ticket categories found."

        category = max(summary, key=summary.get)

        return (
            f"{category} has the highest number of tickets "
            f"with {summary[category]} tickets."
        )

    return (
        "Sorry, I could not understand that question. "
        "Please try asking about ticket status, priority, "
        "category, agent performance or customer ratings."
    )


# =========================================================
# 7. GROQ AI INTEGRATION
# =========================================================

def execute_ai_query(df, question):
    """
    Use Groq LLM to understand a natural-language question,
    then calculate the answer using actual dataset values.
    """

    from backend.ai_engine import interpret_question

    try:
        ai_response = interpret_question(question)

        intent = ai_response.get("intent")
        filters = ai_response.get("filters") or {}

        # Count tickets
        if intent == "count_tickets":

            result = get_ticket_count(
                df,
                status=filters.get("status"),
                priority=filters.get("priority"),
                category=filters.get("category")
            )

            answer = f"There are {result} tickets matching your question."

        # Critical unresolved tickets
        elif intent == "critical_unresolved":

            tickets = get_critical_unresolved_tickets(df)
            result = len(tickets)

            answer = (
                f"There are {result} critical unresolved tickets. "
                "Unresolved includes Open and Escalated tickets."
            )

        # Status summary
        elif intent == "status_summary":

            result = get_status_summary(df)
            answer = f"Ticket status summary: {result}"

        # Priority summary
        elif intent == "priority_summary":

            result = get_priority_summary(df)
            answer = f"Ticket priority summary: {result}"

        # Category summary
        elif intent == "category_summary":

            result = get_category_summary(df)
            answer = f"Ticket category summary: {result}"

        # Top resolving agent
        elif intent == "top_resolving_agent":

            result = get_top_resolving_agent(df)

            if result is None:
                answer = "No resolved tickets found."
            else:
                answer = (
                    f"Agent {result['agent_id']} resolved "
                    f"{result['resolved_tickets']} tickets."
                )

        # Lowest rated agent
        elif intent == "lowest_rated_agent":

            result = get_lowest_rated_agent(df)

            if result is None:
                answer = "No customer ratings available."
            else:
                answer = (
                    f"Agent {result['agent_id']} has the lowest "
                    f"average customer rating of "
                    f"{result['average_rating']}."
                )

        # Average customer rating
        elif intent == "average_rating":

            category = filters.get("category")
            result = get_average_rating(df, category)

            if result is None:
                answer = "No customer ratings available."
            elif category:
                answer = (
                    f"The average customer rating for "
                    f"{category} is {result}."
                )
            else:
                answer = (
                    f"The average customer rating is {result}."
                )

        else:
            result = None
            answer = (
                "Sorry, I could not understand that question. "
                "Please ask about ticket counts, status, priority, "
                "categories, agents or customer ratings."
            )

        return {
            "question": question,
            "intent": intent,
            "filters": filters,
            "answer": answer,
            "result": result
        }

    except Exception as error:
        return {
            "question": question,
            "intent": None,
            "filters": {},
            "answer": "Unable to process your question. Please check the AI configuration.",
            "result": None,
            "error": str(error)
        }


# =========================================================
# 8. TEST THE FUNCTIONS
# =========================================================

if __name__ == "__main__":

    from data_loader import load_data

    df = load_data()

    print("\n========== TICKET ANALYSIS ==========")

    print("\n1. Total tickets:")
    print(get_ticket_count(df))

    print("\n2. Open tickets:")
    print(get_ticket_count(df, status="Open"))

    print("\n3. Critical unresolved tickets:")
    print(len(get_critical_unresolved_tickets(df)))

    print("\n4. Status summary:")
    print(get_status_summary(df))

    print("\n5. Priority summary:")
    print(get_priority_summary(df))

    print("\n6. Category summary:")
    print(get_category_summary(df))

    print("\n7. Top resolving agent:")
    print(get_top_resolving_agent(df))

    print("\n8. Lowest rated agent:")
    print(get_lowest_rated_agent(df))

    print("\n9. Average customer rating:")
    print(get_average_rating(df))

    print("\n10. Technical category average rating:")
    print(get_average_rating(df, "Technical"))

    print("\n11. Test rule-based question:")
    print(
        analyze_question(
            df,
            "How many tickets are currently open?"
        )
    )

    print("\n12. Test Groq AI integration:")

    question = "How many critical tickets are unresolved?"

    ai_result = execute_ai_query(df, question)

    print("Question:", ai_result["question"])
    print("AI intent:", ai_result["intent"])
    print("Answer:", ai_result["answer"])
    print("Calculated result:", ai_result["result"])

    if ai_result.get("error"):
        print("Error:", ai_result["error"])

    print("\n=====================================")
