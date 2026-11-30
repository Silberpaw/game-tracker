
## Local MVP – Windows setup

Extract the archive to a new folder first. Keep your original Git repository and your private `.env` files. Python 3.14 and Node 24 are the versions used by the original project. PostgreSQL must be running with database `game_tracker` and user `game_tracker_app` (schema creation privileges required).

In CMD, from the project root:

```cmd
cd backend
py -3.14 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
copy .env.example .env
notepad .env
```

Set your real local database password in `.env`. If you already have a working `.env`, reuse it instead of overwriting it.

```cmd
python check_database.py
python -m alembic upgrade head
python seed_demo_data.py
python seed_demo_snapshots.py
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for API documentation. In a second CMD, from the project root:

```cmd
cd frontend
npm ci
npm start
```

Open http://localhost:4200. Angular proxies `/api` to the local backend. The frontend is an English, responsive local prototype with dashboard, directories, rankings, profiles, comparisons and calculators. CrownMetrics is a working title.

### Tests

From backend with the virtual environment active: `python -m pytest --ignore=tests/integration -q` runs unit tests. For integration tests, create the separate database `game_tracker_test`, copy `.env.test.example` to `.env.test`, set its credentials, and run `python -m pytest -q`. Never use the main database for integration tests.

### Local data import

`python import_observations.py observations.json` imports snapshots atomically for existing player and player-knight UUIDs. Use UUIDs from the API and a unique snapshot UUID per observation; timestamps must include a timezone. Example structure (replace IDs):

```json
{"players":[{"snapshot_id":"00000000-0000-4000-8000-000000000001","player_id":"00000000-0000-4000-8000-000000000002","recorded_at":"2026-11-29T12:00:00Z","state_power":12000000000}],"knights":[]}
```

Player imports use the current identity metadata, so do not use this importer to backfill historical transfers or names. No automatic identity matching is implemented. The API exposes read-only data and a stateless calculator; imports are local CLI only. Calculator formulas are user-supplied and not independently verified against the game. Rankings use latest available observations, which may have different dates. No authentication, subscriptions, OCR, production deployment, or publisher authorization is included. Do not expose the local development server publicly. Large datasets require pagination and optimized database queries.

## Version 2 – Orange & Aubergine

The frontend adds persistent theme selection, sortable/filterable directories and rankings, server/alliance directories, compact power values and profile trend charts. No schema migration is required. Stop both development servers before replacing files. Reuse private .env files and run npm ci in frontend if installing in a new folder.

### CSV / Excel import (local only)

From backend, activate .venv. For Excel support install `python -m pip install openpyxl`. CSV requires no extra dependency. The first row must contain exact field names. Example player CSV:

```csv
player_id,recorded_at,state_power,vip_level,rank
YOUR-PLAYER-UUID,2026-11-29T12:00:00Z,17600000000,10,15
```

Replace the UUID with an existing player ID from /api/players. Knight columns: player_knight_id, recorded_at, knight_power, total_talents, total_attributes, level, tier. Use ISO timestamps with timezone as text in Excel, and exact integer text for large values (Excel can round large numbers). Optional snapshot_id is generated deterministically from identity and timestamp text if absent. Use consistent timestamp formatting. Preview: `python import_table.py observations.csv --kind players`. Commit: `python import_table.py observations.csv --kind players --commit`. For knights use `--kind knights`. Preview validates fields but not database references; commit is atomic. JSON import remains available through import_observations.py. No automatic entity creation, editing or browser upload is provided; the Data import page explains the local workflow. Do not expose development servers publicly.

## V3 local management

Start the backend in Windows CMD with `set CROWN_LOCAL_MANAGEMENT=1` before
`python -m uvicorn app.main:app --reload --host 127.0.0.1`. Never enable this
unauthenticated management mode on a public server. The browser Data import
page supports CSV/XLSX previews and atomic commits for existing UUIDs. The
management player and knight endpoints are available in Swagger `/docs`.
Historical player observations use the current player identity metadata;
imports of older names or servers require a future dedicated workflow.
CSV export uses the filtered directory, not only the current page.

## V4 – screenshot example seed (local preview)

From backend with the existing virtual environment and .env, run:

```cmd
python seed_screenshot_examples.py
python seed_screenshot_examples.py --commit
```

The first command previews counts; the second writes 26 player and five knight observations in one transaction. The seed uses a separate example region and deterministic IDs. Existing demo data is retained. Names with ambiguous truncation are excluded; some decorative characters are transcribed as plain text. Unknown alliance names use their tags as placeholders. Displayed abbreviated values are expanded, not exact measurements. The fixed date 2026-11-29 is illustrative, not verified capture metadata. Do not publish this local dataset without appropriate permission. No OCR, new schema, or automated screenshot capture is implemented in this release. Database execution has not been verified in the packaging environment.

### V4.1 metric display fix
Knight directory, ranking default and profile history now use total attributes. Knight power remains separate. Existing V4 seed values are unchanged; no database migration or reimport required. Elizabeth ranking value is the original rounded screenshot value (4,832,800,000).

## V5 beta: local screenshot OCR
Install Tesseract OCR with English language data separately on Windows. In backend CMD, set `CROWN_TESSERACT=C:\Program Files\Tesseract-OCR\tesseract.exe` (adjust to actual path), `CROWN_LOCAL_MANAGEMENT=1`, then start uvicorn bound to 127.0.0.1. Data import > Screenshot OCR. Up to 10 PNG/JPEG files, 8 MB each. Review extracted labeled values, choose an existing owner, adjust observation timestamp, confirm each row. Images are temporary, not retained. No automatic ranking row segmentation, tier recognition, alliance import, or new entity matching yet. OCR accuracy on game screenshots and Angular build not verified. Do not expose local management publicly.

### V5.2 screenshot confirmation
Separate editable server, player and knight fields replace the owner UUID selector. Confirmation creates missing records in one transaction. New servers use region Unknown; ambiguous existing names are rejected. Same identity and observation timestamp is deduplicated; rescanning with a new timestamp is a new observation. Individual attribute crops are experimental and must be verified. Star recognition and rankings are not implemented. No schema migration needed.

### V5.4
Public knight profile: widened attribute crops, level crop fallback, conservative name fallback (small starter list, not complete). Review every field. Existing database unchanged.

## V6 Kingdom Intelligence
Adds attribute distribution charts (only when all four values exist), a growth planner using the existing bot formulas, and a reference guide with recovered encounter and mount notes. Guide entries are historical notes, not verified current game rules. Original bot source was not available; event details are intentionally incomplete. No database schema changes. Angular build not verified in this environment.

## V7 local beta
Install updated requirements, run `python -m alembic upgrade head`, then start backend and frontend as before. My events provides registration and private event CRUD. Game accounts are labels, not verified linked profiles. Event rewards are copied from the supplied bot; not independently verified. Local beta only: before public deployment add rate limits, email verification, password reset, account deletion, HTTPS with CROWN_SECURE_COOKIE=1, and disable local management. No payment or public hosting included.

## V8 local beta
Run `python -m alembic upgrade head` after backup. Adds event catalog (57 variants), account labels with persistent empty accounts, monthly charts and filters, warm theme, responsive menu, server groups and public feedback posts. Existing events retain their original category and aura; edit to assign a catalog name. Reward category remains manual. Feedback is public, posting requires login. Voting, moderation, account rename and manual reward overrides are not implemented. Monthly totals are earned rewards, not remaining stock. Angular build and live PostgreSQL migration not verified.

## V9 beta
Run `alembic upgrade head` before startup. Adds private personal records, resource ledger, daily/weekly/monthly/yearly grouping, optional notes and purchase offers, personal knight records, event save feedback and mobile table layout. Purchase logging records received items and purchase metadata; Gold balance is not automatically debited. Average monthly/yearly values are extrapolated from daily average. Full Angular and PostgreSQL integration testing is pending. Advanced upgrade planner, feedback voting, favorites, calendar, historical knight snapshots and export are not implemented in this beta.

## V9.1 – Francis
Optional floating pixel pirate with fish slap, 100 HP, ten-second revival, sound toggle and achievements. Counters persist locally in the browser, not in the account database. No new backend migration. Mobile OCR connectivity is not changed in this release; Angular dev server proxies /api to the local backend.

## V9.2 beta
Equipment calculator, lover planner and original-image chess planner. Map grid is estimated, not verified cell by cell. Map saved locally. Relations 3–6 full totals only; 7th levels 1–225 transcribed, not independently verified. Bonuses and invitation equivalence assumptions. No database migration. Angular build not run.

V9.3: Event stamina planner, 23 variants, daily Gold purchase limits and regeneration estimates. No database changes.
