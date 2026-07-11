# Phishing Domain Detector

Phishing Domain Detector is a Flask-based web application that compares suspicious domains against a target brand using a collection of page, logo, text, SSL, WHOIS, and link-analysis techniques.

## Features

- Web UI for phishing domain analysis
- VirusTotal-based malicious link check
- SQLite by default, with optional MySQL support
- Separate API blueprint under `/api`

## Requirements

- Python 3.10 or newer
- Google Chrome or Chromium for screenshot and scraping features
- Tesseract OCR for OCR-related features
- Optional: MySQL if you want to use the migration path instead of SQLite

## Install

From the project root:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you run into package build issues on Windows, install the dependencies in a fresh virtual environment and make sure Chrome and Tesseract are available on your system path.

## Run with SQLite

SQLite is the default mode. Do not set `DATABASE_URL` or `SQLALCHEMY_DATABASE_URI`.

```powershell
python app.py
```

Then open:

```text
http://127.0.0.1:5000/
```

The app will create `phishing_detection.db` automatically on first launch.

## Optional Environment Variables

```powershell
$env:VIRUSTOTAL_API_KEY = "your_vt_api_key"
$env:DATABASE_URL = "mysql+pymysql://user:pw@127.0.0.1:3306/phishdb?charset=utf8mb4"
```

If `DATABASE_URL` is set, the app uses MySQL instead of SQLite.

## MySQL Setup

If you want the MySQL migration path:

1. Create the database and run `mysql_schema.sql`.
2. Set the MySQL environment variables.
3. Run the migration script:

```powershell
python scripts/migrate_sqlite_to_mysql.py
```

## Other Commands

Run the placeholder worker in a separate terminal:

```powershell
python worker.py
```

## Repository Cleanliness

The repository includes a `.gitignore` that excludes virtual environments, caches, generated SQLite files, screenshots, logo assets, and report exports. Before your first push, remove any already tracked generated files from Git history/index so the repository stays clean.
