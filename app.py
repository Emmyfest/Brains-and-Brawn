"""Brains & Brawn Consultancy - Flask backend."""
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

DATA_FILE = Path(app.instance_path) / "enquiries.jsonl"
CONTACT_EMAIL = "emmyfest643@gmail.com"
BREVO_URL = "https://api.brevo.com/v3/smtp/email"

SERVICES = [
    {"title": "Human Resource Management", "icon": "users",
     "text": "We help organisations strengthen the way they manage people, so that the workforce, the HR function and the wider organisation become more capable and more effective.",
     "points": ["People-management systems", "Workforce effectiveness", "HR processes", "Organisational capability"]},

    {"title": "Project Management", "icon": "flow",
     "text": "We bring structure and discipline to projects, from the first plan to final delivery, with clear coordination and accountability at every stage.",
     "points": ["Planning and coordination", "Project execution", "Monitoring and evaluation", "Delivery and accountability"]},

    {"title": "Organisational Development and Transformation", "icon": "org",
     "text": "We help organisations improve their structures, processes and workplace culture to build stronger, more adaptable and higher-performing organisations.",
     "points": ["Organisational structure and design", "Process improvement", "Change management", "Performance and culture development"]},

    {"title": "Training and Capacity Development", "icon": "cap",
     "text": "We equip individuals, teams and organisations with the knowledge, skills and practical capabilities needed to improve performance, strengthen leadership and achieve professional growth.",
     "points": ["Leadership development", "Professional skills training", "Team and workforce development", "Performance improvement"]}
]


def mail_configured():
    return bool(os.getenv("BREVO_API_KEY"))


@app.route("/")
def index():
    return render_template("index.html", services=SERVICES, email=CONTACT_EMAIL,
                           mail_ready=mail_configured(), year=datetime.now().year)


def send_mail(entry):
    """Send the enquiry through Brevo's HTTPS API (no SMTP ports needed)."""
    payload = {
        # SENDER_EMAIL must be a sender you have verified in Brevo.
        "sender": {"name": "Brains & Brawn website",
                   "email": os.getenv("SENDER_EMAIL", CONTACT_EMAIL)},
        "to": [{"email": os.getenv("ENQUIRY_TO", CONTACT_EMAIL)}],
        "replyTo": {"email": entry["email"]},
        "subject": f"Website enquiry: {entry['area']}",
        "textContent": "\n".join(f"{k}: {v}" for k, v in entry.items()),
    }
    req = urllib.request.Request(
        BREVO_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"api-key": os.environ["BREVO_API_KEY"].strip(),
                 "Content-Type": "application/json",
                 "Accept": "application/json",
                 "User-Agent": "brains-and-brawn-website"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20):
            pass
    except urllib.error.HTTPError as err:
        # Brevo explains the problem in the response body.
        app.logger.error("Brevo replied %s: %s", err.code, err.read().decode(errors="replace"))
        raise


@app.post("/api/enquiry")
def enquiry():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(ok=False, message="Invalid request."), 400
    fields = ("name", "organisation", "email", "phone", "area", "message")
    entry = {f: str(data.get(f, "")).strip()[:3000] for f in fields}
    # Single-line fields must not contain line breaks (email headers).
    for f in fields[:-1]:
        entry[f] = " ".join(entry[f].split())
    if not all(entry[f] for f in ("name", "email", "area", "message")):
        return jsonify(ok=False, message="Please complete your name, email, area of interest and description."), 400
    if not re.fullmatch(r"[^@\s,<>]+@[^@\s,<>]+\.[^@\s,<>]+", entry["email"]):
        return jsonify(ok=False, message="Please enter a valid email address."), 400

    entry["received"] = datetime.now(timezone.utc).isoformat()
    DATA_FILE.parent.mkdir(exist_ok=True)
    with DATA_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")

    if not mail_configured():
        return jsonify(ok=True, message="Saved. Email delivery is not set up yet, so please also contact us by email or phone.")
    try:
        send_mail(entry)
    except OSError:
        app.logger.exception("Enquiry email failed")
        return jsonify(ok=False, message="We could not send your enquiry. Please email or call us."), 502
    return jsonify(ok=True, message="Thank you. Your enquiry has been sent.")


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")