# Brains & Brawn website (Flask)

## Run it
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

## Enquiry form
Submissions are saved to instance/enquiries.jsonl.
To also receive them by email, set these before starting the app
(for Gmail, use an App Password, not your normal password):

    SMTP_USER       address that sends the mail
    SMTP_PASSWORD   its app password
    ENQUIRY_TO      optional; defaults to thebrains.brawnteams@gmail.com

Once these are set, the "Demonstration form" notice disappears.

## Still to fill in
- Service cards 3 and 4: description and four points (SERVICES in app.py)
- Insights section (templates/index.html)
- Photos in static/img were cropped from screenshots. Replace them with the
  originals, keeping the same file names.

## Going live
`python app.py` is for local use. On a server, run it with gunicorn or waitress,
and add spam protection / rate limiting to the form.
