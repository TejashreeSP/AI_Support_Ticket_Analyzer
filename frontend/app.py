
import streamlit as st
import requests
import pandas as pd
import plotly.express as px


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Support Ticket Analyzer",
    page_icon="🎫",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# =========================================================
# 2. PAGE HEADER
# =========================================================

st.title("🎫 AI Support Ticket Analyzer")

st.write(
    "An AI-powered dashboard to analyze support tickets, "
    "answer questions and detect unusual ticket patterns."
)

st.divider()


# =========================================================
# 3. API CONNECTION
# =========================================================

def check_api():
    """Check whether the FastAPI backend is running."""

    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException:
        return None


# =========================================================
# 4. LOAD TICKET SUMMARY
# =========================================================

def get_ticket_summary():
    """Fetch ticket statistics from FastAPI."""

    try:
        response = requests.get(
            f"{API_URL}/tickets/summary",
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Unable to load ticket summary: {error}")
        return None


# =========================================================
# 5. LOAD ANOMALIES
# =========================================================

def get_anomalies():
    """Fetch anomaly detection results from FastAPI."""

    try:
        response = requests.get(
            f"{API_URL}/anomalies",
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Unable to load anomalies: {error}")
        return None


# =========================================================
# 6. ASK AI QUESTION
# =========================================================

def ask_ai(question):
    """Send a question to the Groq-powered API."""

    try:
        response = requests.post(
            f"{API_URL}/query",
            json={"question": question},
            timeout=60
        )

        response.raise_for_status()
        return response.json()

    except requests.HTTPError:
        try:
            error_message = response.json().get(
                "detail", response.text
            )
        except ValueError:
            error_message = response.text

        st.error(f"AI query failed: {error_message}")
        return None

    except requests.RequestException as error:
        st.error(f"Unable to connect to the API: {error}")
        return None


# =========================================================
# 7. SIDEBAR
# =========================================================

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a page",
    [
        "Dashboard",
        "Ask AI Assistant",
        "Anomaly Detection"
    ]
)

st.sidebar.divider()

if st.sidebar.button("Refresh Data", use_container_width=True):
    st.rerun()


# =========================================================
# 8. CHECK API STATUS
# =========================================================

health = check_api()

if health is None:
    st.error(
        "Backend API is not running. "
        "Please start FastAPI in another terminal."
    )
    st.code("uvicorn backend.main:app --reload")

    st.stop()

else:
    st.sidebar.success("Backend Connected")


# =========================================================
# 9. DASHBOARD PAGE
# =========================================================

if page == "Dashboard":

    st.header("📊 Ticket Dashboard")

    summary = get_ticket_summary()

    if summary is not None:

        total_tickets = summary["total_tickets"]

        status_summary = summary["status_summary"]
        priority_summary = summary["priority_summary"]
        category_summary = summary["category_summary"]

        open_tickets = status_summary.get("Open", 0)
        resolved_tickets = status_summary.get("Resolved", 0)
        escalated_tickets = status_summary.get("Escalated", 0)

        critical_tickets = priority_summary.get("Critical", 0)

        # Metrics

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Tickets",
            total_tickets
        )

        col2.metric(
            "Resolved",
            resolved_tickets
        )

        col3.metric(
            "Open",
            open_tickets
        )

        col4.metric(
            "Critical Priority",
            critical_tickets
        )

        st.divider()

        # Status Chart

        st.subheader("Ticket Status Distribution")

        status_df = pd.DataFrame(
            list(status_summary.items()),
            columns=["Status", "Count"]
        )

        status_fig = px.pie(
            status_df,
            names="Status",
            values="Count",
            title="Tickets by Status",
            hole=0.4
        )

        st.plotly_chart(
            status_fig,
            use_container_width=True
        )

        # Priority and Category Charts

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Priority Distribution")

            priority_df = pd.DataFrame(
                list(priority_summary.items()),
                columns=["Priority", "Count"]
            )

            priority_fig = px.bar(
                priority_df,
                x="Priority",
                y="Count",
                title="Tickets by Priority",
                text="Count"
            )

            st.plotly_chart(
                priority_fig,
                use_container_width=True
            )

        with col2:

            st.subheader("Category Distribution")

            category_df = pd.DataFrame(
                list(category_summary.items()),
                columns=["Category", "Count"]
            )

            category_fig = px.bar(
                category_df,
                x="Category",
                y="Count",
                title="Tickets by Category",
                text="Count"
            )

            st.plotly_chart(
                category_fig,
                use_container_width=True
            )


# =========================================================
# 10. AI ASSISTANT PAGE
# =========================================================

elif page == "Ask AI Assistant":

    st.header("🤖 Ask AI Assistant")

    st.write(
        "Ask questions about ticket counts, priorities, "
        "categories, agents and customer ratings."
    )

    question = st.text_area(
        "Enter your question:",
        placeholder="Example: How many critical tickets are unresolved?",
        height=100
    )

    if st.button("Ask AI", type="primary"):

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            with st.spinner("AI is analyzing your question..."):

                result = ask_ai(question)

            if result is not None:

                st.success("Answer generated successfully!")

                st.subheader("AI Answer")

                st.write(result.get("answer", "No answer returned."))

                with st.expander("View technical details"):

                    st.write("Detected intent:")
                    st.write(result.get("intent"))

                    st.write("Filters:")
                    st.json(result.get("filters", {}))

                    st.write("Calculated result:")
                    st.json(result.get("result"))


    st.divider()

    st.subheader("Example Questions")

    example_questions = [
        "How many tickets are currently open?",
        "How many critical tickets are unresolved?",
        "Which agent resolved the most tickets?",
        "Which agent has the lowest average rating?",
        "What is the average customer rating?",
        "What is the average customer rating for Technical tickets?",
        "Which category has the highest number of tickets?"
    ]

    for example in example_questions:

        st.write(f"• {example}")


# =========================================================
# 11. ANOMALY DETECTION PAGE
# =========================================================

elif page == "Anomaly Detection":

    st.header("🚨 Anomaly Detection")

    st.write(
        "Identify unusual support tickets using "
        "automated detection rules."
    )

    if st.button("Run Anomaly Detection", type="primary"):

        with st.spinner("Analyzing support tickets..."):

            anomaly_response = get_anomalies()

        if anomaly_response is not None:

            anomalies = anomaly_response["anomalies"]

            st.success("Anomaly detection completed!")

            # Total detected

            st.metric(
                "Total Detected",
                anomalies["total_detected"]
            )

            st.divider()

            # Long resolution tickets

            st.subheader("1. Long Resolution Tickets")

            long_data = anomalies["long_resolution_tickets"]

            st.metric(
                "Tickets taking over 48 hours",
                long_data["count"]
            )

            if long_data["records"]:

                st.dataframe(
                    pd.DataFrame(long_data["records"]),
                    use_container_width=True
                )

            else:
                st.info("No long resolution tickets found.")

            st.divider()

            # Old unresolved tickets

            st.subheader("2. Old High-Priority Unresolved Tickets")

            old_data = anomalies[
                "old_high_priority_unresolved_tickets"
            ]

            st.metric(
                "Tickets over 24 hours",
                old_data["count"]
            )

            if old_data["records"]:

                st.dataframe(
                    pd.DataFrame(old_data["records"]),
                    use_container_width=True
                )

            else:
                st.info("No matching tickets found.")

            st.divider()

            # Critical unresolved tickets

            st.subheader("3. Critical Unresolved Tickets")

            critical_data = anomalies[
                "critical_unresolved_tickets"
            ]

            st.metric(
                "Critical unresolved tickets",
                critical_data["count"]
            )

            if critical_data["records"]:

                st.dataframe(
                    pd.DataFrame(critical_data["records"]),
                    use_container_width=True
                )

            else:
                st.info("No critical unresolved tickets found.")

            st.caption(
                "Note: The 24-hour detection uses response_time_hrs "
                "as a proxy for ticket age."
            )

        else:

            st.warning(
                "Could not retrieve anomaly detection results."
            )


# =========================================================
# 12. FOOTER
# =========================================================

st.divider()

st.caption(
    "AI Support Ticket Analyzer | Built with Python, "
    "FastAPI, Streamlit, Pandas and Groq AI."
)
