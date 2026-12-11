
# AI Support Ticket Analyzer

An AI-powered application that analyzes customer support tickets, answers natural-language questions, and detects unusual ticket patterns.

## Features

- Loads and processes support ticket data from an Excel file.
- Provides ticket statistics and visual dashboards.
- Answers natural-language questions using the Groq LLM API.
- Calculates ticket counts, summaries, and agent performance.
- Detects long resolution times and high-priority unresolved tickets.
- Provides REST API endpoints using FastAPI.
- Provides an interactive dashboard using Streamlit.

## Technology Stack

- Python
- Pandas
- FastAPI
- Streamlit
- Groq API (LLM integration)
- Plotly
- Pydantic
- Uvicorn

## Project Structure

```text
AI_Support_Ticket_Analyzer/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── data_loader.py
│   ├── query_handler.py
│   ├── ai_engine.py
│   └── anomaly_detector.py
│
├── frontend/
│   └── app.py
│
├── data/
│   └── support_tickets.xlsx
│
├── requirements.txt
├── README.md
├── .env
└── .gitignore
```

## Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Open the project folder:

```bash
cd AI_Support_Ticket_Analyzer
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root:

```text
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your own Groq API key.

Do not upload your `.env` file or API key to GitHub.

## Running the Application

Start the FastAPI backend:

```bash
uvicorn backend.main:app --reload
```

Start the Streamlit frontend in a second terminal:

```bash
streamlit run frontend/app.py
```

Open the dashboard:

http://localhost:8501

API documentation:

http://127.0.0.1:8000/docs

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Backend health check |
| POST | `/query` | Ask natural-language questions |
| GET | `/anomalies` | Detect unusual ticket patterns |
| GET | `/tickets/summary` | Get ticket statistics |

### Example AI Questions

- How many tickets are currently open?
- How many critical tickets are unresolved?
- What is the total number of tickets?
- Which agent resolved the most tickets?
- What is the average customer rating?
- What is the average rating for technical tickets?

## Anomaly Detection

The application identifies:

- Resolved tickets with resolution times greater than 48 hours.
- High-priority unresolved tickets with response times greater than 24 hours.
- Critical unresolved tickets.

## Dataset

The application uses a support ticket dataset containing 500 records.

The dataset includes ticket IDs, creation dates, categories, priorities, statuses, response times, resolution times, agent IDs, customer ratings, and issue summaries.

## Known Limitations

- The application requires an internet connection and a valid Groq API key for LLM-based queries.
- The unresolved-ticket detector uses `response_time_hrs` as a proxy for ticket age because the dataset does not provide a separate current-age field.
- Anomaly categories can overlap, so the total number of anomaly flags may include the same ticket more than once.
- LLM responses depend on the model's interpretation of the question and the available dataset.

## Author

Tejashree S.P.
