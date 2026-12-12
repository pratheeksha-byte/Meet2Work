Meet2Work

Turn what was said in a meeting into what gets done.

Meet2Work starts a Google Meet, records and transcribes it, extracts the action items with an LLM, and, once a person approves them, saves the tasks, adds them to Google Calendar and emails them. Past meetings are searchable with retrieval-augmented question answering.

Live demo: https://YOUR-APP-NAME.onrender.com (password protected)
Repository: https://github.com/pratheeksha-byte/Meet2Work

Features
Start a Meet creates a Google Meet link through the Google Calendar API.
Record meeting captures the Meet tab audio and your microphone in the browser, with no bot joining the call.
Auto transcription sends the recording to Gemini in 5-minute chunks and returns speaker-labelled text, using your team's names where it can tell who is speaking.
Task extraction finds the commitments, owners and due dates in the transcript. Ideas nobody committed to are ignored.
Human approval means nothing is saved, emailed or scheduled until a person reviews, edits and ticks the tasks.
Calendar and email add approved tasks as Google Calendar events and email them with an .ics attachment. If Calendar fails, a downloadable .ics file is offered instead.
Ask past meetings answers questions from saved meetings, with dates cited, using retrieval-augmented generation.
How it works

Browser (React)                       FastAPI server
  Start a Meet ───────────────────▶  /api/meet        ─▶ Google Calendar API (Meet link)
  Record tab + mic (WAV chunks) ──▶  /api/transcribe  ─▶ Gemini (audio to text)
  Transcript ─────────────────────▶  /api/extract     ─▶ LangGraph: extract ─▶ index in Chroma
  Review and approve ─────────────▶  /api/execute     ─▶ SQLite, SMTP email, Google Calendar
  Question ───────────────────────▶  /api/ask         ─▶ LangGraph: retrieve (Chroma) ─▶ answer

Model output is never trusted directly. Unknown owners become "Unassigned", and invalid dates are blanked before anything is stored.

Tech stack
Layer	Tools
Frontend	React 18 (single page, no build step)
Backend	FastAPI, Uvicorn
Orchestration	LangGraph
Retrieval	Chroma vector store
LLM and audio	Gemini API through its OpenAI-compatible endpoint
Scheduling	Google Calendar API
Storage	SQLite (tasks and logs)
Hosting	Render
Run locally

Requires Python 3.11 or 3.12.

Open http://127.0.0.1:8000.

Project structure
server.py        FastAPI routes, password check
core.py          clients, database, extraction prompt, output cleaning
graphs.py        LangGraph pipelines and the Chroma index
transcribe.py    audio to text
gcal.py          Google Calendar events and Meet links
actions.py       email and .ics generation
eval.py          accuracy check
static/index.html  the web app

Limitations and privacy
Tab-audio recording works in Chrome and Edge on desktop only, over HTTPS or localhost. You must pick the Meet tab and tick Also share tab audio.
Tell everyone in the meeting before you record.
Only audio played in the shared tab plus your microphone is captured, so participants you cannot hear are not transcribed.
Meet links are created on the connected Google account's calendar.
The audio and transcripts are sent to Google's Gemini API for processing.
