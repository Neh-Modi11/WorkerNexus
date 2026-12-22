# WorkerNexus 2.1 — Industrial & Workforce Management

A local Flask + SQLite portfolio project for managing construction workforce operations. It includes workforce, sites, PPE inspections, safety incidents, welfare requests, attendance, training programmes, equipment inventory, site tasks, announcements and CSV exports.

## Requirements
- Python 3.10+
- VS Code (recommended)

## Run locally
```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. The SQLite database and sample records are created automatically.

## Modules
- Dashboard, workforce and work sites
- PPE inspections, safety incidents and welfare requests
- Attendance, training and certifications
- Equipment inventory and condition tracking
- Site task assignment and announcements
- CSV exports for workers, incidents, attendance and equipment
- `/health` local status endpoint

## Notes
This is a local demonstration project with synthetic sample data. The login route is a prototype session selector, not production authentication. Do not use real worker personal data or deploy publicly without adding password hashing, authorization checks, CSRF protection, input validation, secure secret management and production hosting configuration.
