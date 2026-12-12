Meet2Work

Turn what was said in a meeting into what gets done.

Meet2Work starts a Google Meet, records and transcribes it, extracts the action items with an LLM, and, once a person approves them, saves the tasks, adds them to Google Calendar and emails them. Past meetings are searchable with retrieval-augmented question answering.

Live demo:(https://meet2work.onrender.com)
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/c57f1e04-c757-4536-b117-4e7816d8b2c0" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/6e8ed2b3-38bc-4471-b608-a6fc5c2d4355" />



Features
Start a Meet creates a Google Meet link through the Google Calendar API.
Record meeting captures the Meet tab audio and your microphone in the browser, with no bot joining the call.
Auto transcription sends the recording to Gemini in 5-minute chunks and returns speaker-labelled text, using your team's names where it can tell who is speaking.
Task extraction finds the commitments, owners and due dates in the transcript. Ideas nobody committed to are ignored.
Human approval means nothing is saved, emailed or scheduled until a person reviews, edits and ticks the tasks.
Calendar and email add approved tasks as Google Calendar events and email them with an .ics attachment. If Calendar fails, a downloadable .ics file is offered instead.
Ask past meetings answers questions from saved meetings, with dates cited, using retrieval-augmented generation.
How it works


| Step | User action (browser) | Endpoint | What happens on the server |
|---|---|---|---|
| 1 | Start a Meet | `/api/meet` | Creates a Meet link with the Google Calendar API |
| 2 | Record tab + mic (WAV chunks) | `/api/transcribe` | Gemini turns the audio into text |
| 3 | Transcript | `/api/extract` | LangGraph extracts the tasks, then indexes the transcript in Chroma |
| 4 | Review and approve | `/api/execute` | Saves to SQLite, sends the SMTP email, adds the Google Calendar events |
| 5 | Ask a question | `/api/ask` | LangGraph retrieves passages from Chroma, then answers |
  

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

| Metric | What it measures | Result |
|---|---|---|
| Recall | Expected tasks that were found | 3 / 4 |
| Precision | Extracted tasks that were correct | 3 / 4 |
| Owner accuracy | Matched tasks with the right owner | 3 / 3 |
| Due-date accuracy | Matched tasks with the right date | 2 / 3 |

Limitations and privacy
Tab-audio recording works in Chrome and Edge on desktop only, over HTTPS or localhost. You must pick the Meet tab and tick Also share tab audio.
Tell everyone in the meeting before you record.
Only audio played in the shared tab plus your microphone is captured, so participants you cannot hear are not transcribed.
Meet links are created on the connected Google account's calendar.
The audio and transcripts are sent to Google's Gemini API for processing.
