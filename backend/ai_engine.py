
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# Find the project root folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Load API key from .env
load_dotenv(BASE_DIR / ".env")

# Read API key securely
API_KEY = os.getenv("GROQ_API_KEY")

# Select Groq model
MODEL_NAME = "openai/gpt-oss-120b"

# Create Groq client
client = Groq(api_key=API_KEY) if API_KEY else None


# Allowed operations
ALLOWED_INTENTS = {
    "count_tickets",
    "status_summary",
    "priority_summary",
    "category_summary",
    "top_resolving_agent",
    "lowest_rated_agent",
    "average_rating",
    "critical_unresolved",
    "unsupported"
}


def interpret_question(question):

    """
    Use Groq LLM to understand a user's question
    and convert it into a structured operation.
    """

    if not client:
        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Please configure your .env file."
        )

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    
    system_prompt = """
    You are an AI assistant for a customer support
    ticket analytics application.

    Understand the user's question and convert it into JSON.
    Do not calculate numerical answers.
    Python will perform all calculations.

    Available intents:

    1. count_tickets
    2. status_summary
    3. priority_summary
    4. category_summary
    5. top_resolving_agent
    6. lowest_rated_agent
    7. average_rating
    8. critical_unresolved
    9. unsupported

    Available filters:

    status: Open, Resolved, Escalated
    priority: Low, Medium, High, Critical
    category: Billing, Technical, General

    Return only valid JSON:

    {
        "intent": "critical_unresolved",
        "filters": {
            "status": null,
            "priority": null,
            "category": null
        }
    }

    IMPORTANT RULES:

    - "Open tickets" means status = Open.
    - "Resolved tickets" means status = Resolved.
    - "Escalated tickets" means status = Escalated.
    - "Unresolved" means status is NOT Resolved.
    - Unresolved includes BOTH Open and Escalated tickets.
    - If the user asks for critical unresolved tickets,
    always use critical_unresolved.
    - Do not interpret unresolved as Open only.
    - Extract relevant filters.
    - Use null for filters not mentioned.
    - Never calculate numerical answers.
    - For unrelated questions, use unsupported.
    """


    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": question
            }
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    try:
        parsed = json.loads(result)
    except json.JSONDecodeError:
        raise ValueError("The AI returned invalid JSON.")

    intent = parsed.get("intent")

    if intent not in ALLOWED_INTENTS:
        raise ValueError("Invalid AI intent.")

    filters = parsed.get("filters", {})

    if not isinstance(filters, dict):
        raise ValueError("Invalid filters returned by AI.")

    allowed_filters = {
        "status": {
            "open", "resolved", "escalated"
        },
        "priority": {
            "low", "medium", "high", "critical"
        },
        "category": {
            "billing", "technical", "general"
        }
    }

    validated_filters = {}

    for field, allowed_values in allowed_filters.items():

        value = filters.get(field)

        if value is None:
            validated_filters[field] = None

        elif (
            isinstance(value, str)
            and value.lower() in allowed_values
        ):
            validated_filters[field] = value.title()

        else:
            raise ValueError(
                f"Invalid {field} filter returned by AI."
            )

    return {
        "intent": intent,
        "filters": validated_filters
    }


if __name__ == "__main__":

    print("Testing Groq AI integration...")

    test_question = (
        "Tell me how many critical tickets "
        "are still unresolved."
    )

    try:
        result = interpret_question(test_question)

        print("\nUser question:")
        print(test_question)

        print("\nAI interpretation:")
        print(json.dumps(result, indent=4))

        print("\nGroq integration working!")

    except Exception as error:
        print("\nError:", error)
