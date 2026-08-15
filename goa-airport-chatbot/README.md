# Airport Navigation & Information Chatbot

A working Flask + SQLAlchemy airport assistant chatbot: passengers ask natural-language
questions about gates, facilities, restaurants, airlines, flights, transportation, hotels,
weather, and FAQs; the bot answers from a verified database first, live APIs second, and
never invents airport facts.

---

## 1. Features

- **Chatbot** — rule-based intent detection + entity extraction (gate, terminal, flight
  number, airline name, and airport). Works 100% offline; external APIs are optional
  add-ons, not requirements.
- **Multi-airport aware** — when the database has more than one airport, the bot asks
  which one before answering an airport-specific question ("Which airport are you asking
  about — Dabolim (GOI) or Manohar International (GOX)?"), remembers your answer for the
  rest of that chat, and resumes your original question once you reply. Name the airport
  up front (by code, name, or "north/south Goa") and it skips straight to the answer.
- **Database-first answers** — facilities, restaurants, shops, airlines, transportation,
  hotels, announcements, and FAQs all come from the database. If nothing verified is found,
  the bot says so instead of guessing.
- **Live data (optional)** — flight status (AviationStack) and weather (OpenWeather) are
  used when API keys are configured; otherwise the bot clearly says the service isn't
  configured, and never fakes a value.
- **Auth** — registration/login with hashed passwords and JWT tokens; passenger vs. admin
  roles; protected routes.
- **Admin dashboard** — stats overview, CRUD for facilities/restaurants/shops/airlines/
  hotels/FAQs/announcements/transportation, feedback and conversation views.
- **Dataset importer** — drop CSV/JSON files into `data/raw/` and run one script; column
  names are normalized automatically ("Airport Name" / "airport_name" / "AirportName" all
  match) and bad rows are skipped, not fatal.
- **Chat history & feedback** — sessions persist to the database; 👍/👎 feedback per message.
- **Responsive chat UI** — plain HTML/CSS/JS, no build step, works on desktop and mobile.

## 2. What's intentionally minimal

This is a real, runnable project, not a mockup — but a few of the spec's "nice to have"
items are simplified rather than fully built out, so nothing here is silently broken:

- **DOCX import** is not implemented (CSV and JSON are). Adding it is a matter of adding a
  `python-docx`-based reader to `scripts/import_data.py`.
- **Rate limiting** is not implemented. For production, put something like `Flask-Limiter`
  in front of `/api/auth/*` and `/api/chat`.
- **Hotel/maps external APIs** are not wired up — hotels are database-only. The schema and
  service layer (`backend/services/hotel_service.py`-style) are ready for you to add a real
  provider the same way `flight_service.py`/`weather_service.py` are structured.
- **LLM integration** is not included. The chatbot is fully rule-based by design (per the
  "must work without an LLM" requirement) — the `intent_service.py` module is where you'd
  plug in an LLM later, strictly for intent/entity refinement, never as a source of facts.

## 3. Architecture

```
Frontend (HTML/CSS/JS)
      |
   REST API (Flask blueprints, /api/*)
      |
Chatbot / Intent Engine (backend/services/*)
      |
Database (SQLAlchemy models) + optional live APIs (flight, weather)
```

## 4. Technology stack

- **Backend:** Python, Flask, Flask-CORS, Flask-SQLAlchemy
- **Database:** SQLite by default, swappable for PostgreSQL via `DATABASE_URL`
- **Auth:** Werkzeug password hashing + PyJWT
- **Frontend:** HTML5, CSS3, vanilla JavaScript (no framework, no build step)
- **Testing:** pytest

## 5. Project structure

```
airport-chatbot/
├── backend/
│   ├── app.py               # Flask app factory, error handlers, health/status
│   ├── config.py            # Env-driven configuration
│   ├── extensions.py        # db, cors
│   ├── models.py            # All SQLAlchemy models + relationships
│   ├── routes/               # chat, auth, flights, airport info, feedback, admin
│   ├── services/              # chatbot, intent, search, flight, weather, response
│   └── utils/                 # logger, security, validators, helpers
├── data/
│   ├── raw/                   # drop CSV/JSON source files here
│   └── processed/
├── scripts/
│   ├── init_db.py             # create tables + default admin
│   ├── seed_db.py             # insert sample data (clearly marked)
│   ├── import_data.py         # import data/raw/*.csv|json
│   └── reset_db.py            # drop + recreate all tables
├── templates/                 # index.html, login.html, register.html, admin.html
├── static/{css,js,assets}/
├── tests/                     # pytest suite
├── instance/                  # SQLite database file lives here
├── logs/                      # app.log
├── .env.example
├── requirements.txt
├── run.py
├── run_backend.bat
└── run_tests.bat
```

## 6. Installation (Windows)

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and fill in what you have. You can leave every API key blank — the chatbot
works fully offline. At minimum, change `SECRET_KEY` and `ADMIN_PASSWORD` before anything
beyond local testing.

## 7. Database setup

```bat
python scripts\init_db.py
python scripts\import_data.py
python scripts\seed_db.py
```

- `init_db.py` creates all tables, a default `Airport` row, and the admin account from
  `.env` (`ADMIN_EMAIL` / `ADMIN_PASSWORD`).
- `import_data.py` reads every `.csv`/`.json` file in `data/raw/` and inserts matching
  records (a sample facilities CSV is included so you can see it work immediately).
- `seed_db.py` adds a small set of clearly-marked `[SAMPLE DATA]` terminals, gates,
  facilities, restaurants, shops, airlines, flights, transportation, hotels, announcements,
  and FAQs, so the chatbot has something to answer with locally. Safe to skip in a real
  deployment.

To wipe everything and start over: `python scripts\reset_db.py` (asks for confirmation).

## 8. Running the app

```bat
python run.py
```
or double-click / run `run_backend.bat`.

Open **http://localhost:5000** in a browser. Admin dashboard is at **/admin** (sign in with
the `ADMIN_EMAIL`/`ADMIN_PASSWORD` from your `.env`).

## 9. Running tests

```bat
python -m pytest -v
```
or `run_tests.bat`. Tests use an in-memory SQLite database and never call real external
APIs, so they run the same with or without API keys configured. 34 tests covering auth,
chat/intent routing, search, flights, facilities, and admin CRUD.

## 10. API endpoints

| Method | Path | Notes |
|---|---|---|
| GET | `/api/health` | DB connectivity check |
| GET | `/api/status` | Dataset counts, which external APIs are configured |
| POST | `/api/chat` | `{ message, session_id? }` → chatbot reply |
| GET | `/api/chat/history?session_id=...` | Message history for a session |
| POST | `/api/auth/register` | `{ name, email, password }` |
| POST | `/api/auth/login` | `{ email, password }` → JWT |
| POST | `/api/auth/logout` | Stateless — client discards token |
| GET | `/api/profile` | Requires `Authorization: Bearer <token>` |
| GET | `/api/flights` / `/api/flights/<number>` / `/api/arrivals` / `/api/departures` | |
| GET | `/api/facilities` \| `/restaurants` \| `/shops` \| `/airlines` \| `/transportation` \| `/hotels` \| `/announcements` \| `/faqs` | Query filters: `category`, `terminal_id` |
| GET | `/api/search?q=...` | Search across all categories at once |
| POST | `/api/feedback` | `{ session_id, message_id, rating: helpful\|not_helpful, comment? }` |
| GET/POST/PUT/DELETE | `/api/admin/<entity>[/<id>]` | Admin-only CRUD (`facilities`, `restaurants`, `shops`, `airlines`, `hotels`, `faqs`, `announcements`, `transportation`) |
| GET | `/api/admin/dashboard` \| `/admin/conversations` \| `/admin/feedback` | Admin-only |

All responses use `{ "success": true/false, ... }`, and errors return
`{ "success": false, "error": { "code", "message" } }`.

## 11. Security notes

- Passwords are hashed with Werkzeug's `generate_password_hash` — never stored or returned
  in plain text.
- Auth uses stateless JWTs signed with `SECRET_KEY`; change this before any real deployment.
- Admin routes check both authentication and `role == "admin"`.
- All SQL goes through SQLAlchemy's query builder — no raw string-interpolated SQL.
- External API calls always pass a timeout (`EXTERNAL_API_TIMEOUT` in `config.py`) so the
  chatbot can never hang waiting on a third party.
- `.env` is git-ignored; only `.env.example` (with placeholder values) is committed.

## 12. Setting up real, live flight status (optional)

By default, flight questions ("Is flight AI123 delayed?") only check the local database,
which is empty unless you add flights yourself. To get real, live flight status:

1. Sign up for a free account at **https://aviationstack.com/signup/free** (free tier: 100
   requests/month, HTTP only — HTTPS requires a paid plan).
2. Copy your API access key from the AviationStack dashboard.
3. Open `.env` and set:
   ```
   AVIATIONSTACK_API_KEY=your_key_here
   ```
4. Restart the server (`python run.py`).

That's it — `backend/services/flight_service.py` already checks the database first, then
calls AviationStack automatically once a key is present. No code changes needed. Without a
key, the bot honestly says live flight status isn't configured instead of guessing.

The `/api/status` endpoint (and the admin dashboard) show whether the flight API key is
currently detected, so you can confirm it picked up your key without needing to test a
real flight number.

## 13. Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Activate the venv (`venv\Scripts\activate`) and re-run `pip install -r requirements.txt`. |
| `unable to open database file` | Make sure you've run `python scripts\init_db.py` at least once; it creates `instance/`. |
| Port already in use | Another process is on 5000. Stop it, or run `python run.py` after editing the port in `run.py`. |
| API key missing / live weather or flights not working | Expected without keys — the app tells the user the service isn't configured instead of crashing. Add keys to `.env` to enable. |
| CORS error from a separate frontend host | `Flask-CORS` is enabled for `/api/*`; check you're calling the right origin/port. |
| Chat shows the typing dots forever and never responds | Requests now time out client-side after 20 seconds and show an error instead of hanging (fixed in `static/js/api.js`). If it still hangs, check the terminal running `python run.py` for a Python traceback, and confirm the browser's Network tab shows the `/api/chat` request completing. |
| Frontend loads but chat does nothing | Open browser dev tools → Network tab; confirm `POST /api/chat` returns 200, not a CORS or 500 error. |
| `ImportError` from `scripts/*.py` | Run scripts from the project root (`python scripts\init_db.py`), not from inside `scripts/`. |
| CSV import skips everything | Check your CSV has a `Name` (or `Question`, for FAQs) column — rows without one are skipped, not errored. |

## 14. Future improvements

- DOCX dataset import
- Rate limiting on auth/chat endpoints
- Real hotel/maps API integration
- Multi-airport-aware weather (currently single-airport config only)
- Optional LLM-assisted intent classification (wire into `intent_service.py`)
- WebSocket-based typing/streaming responses
- Multi-language support
