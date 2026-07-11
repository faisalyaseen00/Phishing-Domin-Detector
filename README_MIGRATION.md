# Phishing Domain Detector — MySQL Migration & API Scaffold

## 1) Environment Variables

Set these before running (PowerShell examples):

```powershell
$env:DATABASE_URL = "mysql+pymysql://user:pw@127.0.0.1:3306/phishdb?charset=utf8mb4"
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "pw"
$env:MYSQL_DB = "phishdb"
$env:VIRUSTOTAL_API_KEY = "your_vt_api_key"
```

If `DATABASE_URL` is not set, the app falls back to local SQLite `phishing_detection.db`.

## 2) Create MySQL Schema

In MySQL Workbench, run:

```sql
SOURCE mysql_schema.sql;
```

## 3) Migrate Existing SQLite Data (comparisons)

```powershell
python scripts/migrate_sqlite_to_mysql.py
```

This upserts rows from `phishing_detection.db` → MySQL `comparisons`.

## 4) Run the App

```powershell
python app.py
```

Visit `http://127.0.0.1:5000/`.

API is available under `/api` (blueprint registered).

## 5) API Endpoints (initial scaffolding)

- POST `/api/check_link` { url }
- GET `/api/domains?live=true`
- POST `/api/snapshots/scan` { domain, mode }
- GET `/api/scans/{scan_id}/events` (SSE)

## 6) Worker (placeholder)

Run in a separate shell for future queued scans:

```powershell
python worker.py
```

## Notes
- No existing route behavior changed; API and DB are additive.
- Extend importer scripts for other tables when ready (domains, snapshots, typosquats, etc.).


