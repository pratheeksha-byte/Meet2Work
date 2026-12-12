import os, smtplib, uuid
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage

def make_ics(tasks):
    esc = lambda t: t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r", "").replace("\n", "\\n")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Meet2Work//EN"]
    for t in tasks:
        if not t["due"]:
            continue
        d = date.fromisoformat(t["due"])
        lines += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d + timedelta(1):%Y%m%d}",
                  f"SUMMARY:{esc(t['task'] + ' - ' + t['owner'])}", "END:VEVENT"]
    return "\r\n".join(lines + ["END:VCALENDAR", ""])

def send_email(to, tasks):
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = "Meeting action items", os.environ["SMTP_USER"], to
    msg.set_content("\n".join(f"- {t['task']} ({t['owner']}, {t['due'] or 'no date'})" for t in tasks))
    if any(t["due"] for t in tasks):
        msg.add_attachment(make_ics(tasks).encode(), maintype="text", subtype="calendar", filename="tasks.ics")
    with smtplib.SMTP_SSL(os.getenv("SMTP_HOST", "smtp.gmail.com"), 465, timeout=20) as s:
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        s.send_message(msg)
