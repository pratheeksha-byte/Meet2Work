# Meet2Work
React + FastAPI + LangGraph + Chroma (RAG). A person approves tasks before anything is sent.

## Run (Windows)
Install Python (3.11 or 3.12), then double-click run.bat. The first run needs internet and takes longer.

.env: LLM_API_KEY and LLM_MODEL are required. LLM_BASE_URL only for other OpenAI-compatible providers.
Email: SMTP_USER is your address, SMTP_PASSWORD is a Gmail app password (not your login password).

Accuracy check: .venv\Scripts\python eval.py

## Limits
Calendar is an .ics file (import or email attachment), not a live calendar API.
No login; run locally only.
