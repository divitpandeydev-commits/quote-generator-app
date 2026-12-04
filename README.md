# Quote Generator with History — VirtualWorks Task 5

Fetches a random quote from an external API and displays it to the user.
Each quote is also saved in a database as history. This task teaches API
integration and external data handling.

## How it works

- Frontend: a page (`templates/index.html`) with a **New quote** button,
  the latest quote, and the full history below it.
- Backend: Flask (`app.py`):
  - `GET /` — shows the latest quote and the history (newest first)
  - `POST /new-quote` — fetches a random quote from
    `https://dummyjson.com/quotes/random` (free, no API key), saves it in
    SQLite (`quotes.db`: text, author, fetched_at), then shows it
- If the quote API is unreachable, the page shows
  "Could not reach the quote service. Please check your connection and try
  again." instead of crashing, and no empty history row is saved.

## Run it

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Then open http://127.0.0.1:5000 in a browser.

## Files

- `app.py` — Flask backend, API call, SQLite history
- `templates/index.html` — the quote page and history list
- `static/style.css` — styling for the page
- `requirements.txt` — Flask dependency
- `.gitignore` — ignores `.venv/`, `__pycache__/` and `*.db`

## Submitting to VirtualWorks

Push this folder to a GitHub repo and submit that repo link in the
VirtualWorks workspace under Task 5, "Quote Generator with History".
(A video walkthrough link is also accepted instead.)
