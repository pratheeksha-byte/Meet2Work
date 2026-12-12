import os
import shutil
import uuid
from datetime import date, datetime, time, timedelta
from pathlib import Path
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
SECRETS = Path("/etc/secrets")  # where Render puts Secret Files (read-only)
TOKEN = Path(os.getenv("DATA_DIR", ".")) / "token.json"
CREDS = SECRETS / "credentials.json" if (SECRETS / "credentials.json").exists() else Path("credentials.json")
if (SECRETS / "token.json").exists():  # work from a writable copy so refreshed tokens can be saved
    TOKEN.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SECRETS / "token.json", TOKEN)

def login():
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if creds and creds.valid:
        return creds
    if creds and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            creds = None
    if not creds or not creds.valid:
        if os.getenv("RENDER"):
            raise RuntimeError("Google sign-in expired: make a new token.json on your computer and upload it as a Secret File")
        creds = InstalledAppFlow.from_client_secrets_file(str(CREDS), SCOPES).run_local_server(port=0)
    TOKEN.write_text(creds.to_json())
    return creds

def add_events(tasks):
    service = build("calendar", "v3", credentials=login())
    zone = os.getenv("TIMEZONE", "Asia/Kolkata")
    # TEAM_EMAILS=Meena:meena@example.com,Ravi:ravi@example.com
    emails = dict(p.strip().split(":", 1) for p in os.getenv("TEAM_EMAILS", "").split(",") if ":" in p)
    count = 0
    for t in tasks:
        if not t["due"]:
            continue
        start = datetime.combine(date.fromisoformat(t["due"]), time(9, 0))
        body = {
            "summary": f"DUE: {t['task']} - {t['owner']}",
            "start": {"dateTime": start.isoformat(), "timeZone": zone},
            "end": {"dateTime": (start + timedelta(minutes=30)).isoformat(), "timeZone": zone},
            "reminders": {"useDefault": False, "overrides": [
                {"method": "popup", "minutes": 0},
                {"method": "popup", "minutes": 1440}]},
        }
        email = emails.get(t["owner"], "").strip()
        if email:
            body["attendees"] = [{"email": email}]
        service.events().insert(calendarId="primary", body=body,
                                sendUpdates="all" if email else "none").execute()
        count += 1
    return count

def create_meet():
    service = build("calendar", "v3", credentials=login())
    zone = os.getenv("TIMEZONE", "Asia/Kolkata")
    now = datetime.now()
    body = {
        "summary": "Meet2Work meeting",
        "start": {"dateTime": now.isoformat(timespec="seconds"), "timeZone": zone},
        "end": {"dateTime": (now + timedelta(hours=1)).isoformat(timespec="seconds"), "timeZone": zone},
        "conferenceData": {"createRequest": {
            "requestId": str(uuid.uuid4()),
            "conferenceSolutionKey": {"type": "hangoutsMeet"}}},
    }
    ev = service.events().insert(calendarId="primary", body=body, conferenceDataVersion=1).execute()
    return ev["hangoutLink"]
