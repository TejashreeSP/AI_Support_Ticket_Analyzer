
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.data_loader import load_data
from backend.query_handler import execute_ai_query
from backend.anomaly_detector import detect_all_anomalies


# =========================================================
# 1. INITIALIZE FASTAPI
# =========================================================

app = FastAPI(
    title="AI Support Ticket Analyzer",
    description=(
        "An AI-powered support ticket analysis system "
        "using Groq LLM, Python, Pandas and FastAPI."
    ),
    version="1.0.0"
)


# =========================================================
# 2. LOAD DATASET
# =========================================================

try:
    df = load_data()
    print("Support ticket dataset loaded successfully.")

except Exception as error:
    raise RuntimeError(
        f"Unable to load support ticket dataset: {error}"
    )


# =========================================================
# 3. REQUEST MODEL
# =========================================================

class QueryRequest(BaseModel):
    question: str


# =========================================================
# 4. ROOT ENDPOINT
# =========================================================

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Support Ticket Analyzer API",
        "status": "Running",
        "documentation": "/docs"
    }


# =========================================================
# 5. HEALTH CHECK ENDPOINT
# =========================================================

@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "dataset_loaded": not df.empty,
        "total_tickets": len(df)
    }


# =========================================================
# 6. AI QUESTION ANSWERING ENDPOINT
# =========================================================

@app.post("/query")
def ask_question(request: QueryRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        result = execute_ai_query(
            df,
            request.question
        )

        if result.get("error"):
            raise HTTPException(
                status_code=500,
                detail=result["answer"]
            )

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =========================================================
# 7. ANOMALY DETECTION ENDPOINT
# =========================================================

@app.get("/anomalies")
def get_anomalies():

    try:
        result = detect_all_anomalies(df)

        return {
            "message": "Anomaly detection completed successfully.",
            "anomalies": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =========================================================
# 8. TICKET SUMMARY ENDPOINT
# =========================================================

@app.get("/tickets/summary")
def ticket_summary():

    return {
        "total_tickets": int(len(df)),
        "status_summary": (
            df["status"].value_counts().to_dict()
        ),
        "priority_summary": (
            df["priority"].value_counts().to_dict()
        ),
        "category_summary": (
            df["category"].value_counts().to_dict()
        )
    }
