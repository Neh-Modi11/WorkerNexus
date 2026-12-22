# WorkerNexus 2.1 — Industrial & Workforce Management

A local Flask + SQLite portfolio project for managing construction workforce operations. It includes workforce, sites, PPE inspections, safety incidents, welfare requests, attendance, training programmes, equipment inventory, site tasks, announcements and CSV exports.

## Project Preview

![WorkerNexus Operations Dashboard](screenshots/Screenshot%202026-12-22%20071216.png)

## Key Features

WorkerNexus provides an integrated platform for managing industrial workforce operations through the following modules:

* Operations Dashboard: Centralized overview of workforce and site activities.
* Workforce Management: Register, update, search and manage worker information.
* Worksite Management: Manage construction sites, supervisors and project status.
* PPE Compliance: Track personal protective equipment inspections and compliance.
* Safety & Alerts: Record, monitor and resolve workplace safety incidents.
* Worker Welfare: Manage medical, accommodation and other worker support requests.
* Attendance Management: Record and monitor daily worker attendance.
* Training Management: Track worker training programmes and completion status.
* Equipment Management: Maintain equipment inventory, quantities and conditions.
* Site Task Management: Assign tasks, priorities and deadlines to site personnel.
* Announcements: Publish and manage workforce announcements.
* Reports & Insights: View operational summaries and management statistics.
* CSV Export: Export selected operational records for reporting and analysis.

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

### Project Highlights

* Developed a modular industrial workforce management application using Python and Flask.
* Implemented multiple operational modules within a centralized dashboard.
* Used SQLite for storing and managing application records.
* Designed responsive web pages using HTML and CSS.
* Added search, filtering and record management functionality across modules.
* Implemented CSV exports for operational reporting.
* Documented the application architecture and workflows.
* Added application screenshots to demonstrate the user interface and features.

### Future Enhancements

The following improvements can be considered for future versions:

* Role-Based Access Control: Introduce separate permissions for administrators, builders, supervisors and workers.
* Cloud Deployment: Deploy the application using a suitable cloud hosting platform.
* Advanced Analytics: Add interactive charts and detailed workforce performance reports.
* Automated Notifications: Introduce email or SMS notifications for safety alerts and important announcements.
* Enhanced Security: Implement secure authentication, password hashing, CSRF protection and input validation.
* Database Scalability: Migrate from SQLite to PostgreSQL or MySQL for larger deployments.
* Mobile-Friendly Experience: Further optimize the interface for mobile devices.

Project Repository

GitHub: WorkerNexus – Industrial & Workforce Management

Developer: Neh Modi

## Notes
This is a local demonstration project with synthetic sample data. The login route is a prototype session selector, not production authentication. Do not use real worker personal data or deploy publicly without adding password hashing, authorization checks, CSRF protection, input validation, secure secret management and production hosting configuration.

## Application Screenshots

WorkerNexus provides an integrated dashboard for managing industrial workforce operations. The following screenshots demonstrate the main modules and workflows of the application.

### 1. Operations Dashboard

![Operations Dashboard](screenshots/Screenshot%202026-12-22%20071216.png)
### 2. Workforce Management
![Workforce Management](screenshots/Screenshot%202026-12-22%20071327.png)

### 3. Worksite Management
![Worksite Management](screenshots/Screenshot%202026-12-22%20071344.png)

### 4. Safety and Alerts
![Safety and Alerts](screenshots/Screenshot%202026-12-22%20071401.png)

### 5. PPE Compliance
![PPE Compliance](screenshots/Screenshot%202026-12-22%20071417.png)

### 6. Worker Welfare
![Worker Welfare](screenshots/Screenshot%202026-12-22%20071500.png)

### 7. Attendance Management
![Attendance Management](screenshots/Screenshot%202026-12-22%20071514.png)

### 8. Training Management
![Training Management](screenshots/Screenshot%202026-12-22%20071529.png)

### 9. Equipment Management
![Equipment Management](screenshots/Screenshot%202026-12-22%20071543.png)

### 10. Site Task Management
![Site Task Management](screenshots/Screenshot%202026-12-22%20071556.png)

### 11. Reports and Insights
![Reports and Insights](screenshots/Screenshot%202026-12-22%20071610.png)
Project Architecture

WorkerNexus follows a simple Flask-based web application architecture. The frontend communicates with Flask routes, which process requests and interact with the SQLite database

### Application Architecture

- **Frontend:** HTML templates and CSS stylesheets.
- **Backend:** Python Flask application (`app.py`).
- **Application Routes:** Handle user requests and navigation.
- **Business Logic:** Processes and validates application data.
- **Database:** SQLite stores workforce and operational records.

### Application Workflow

User / Browser → HTML & CSS → Flask Routes → Business Logic → SQLite Database

 ### Installation and Usage

Follow these steps to run WorkerNexus locally.

1. Clone the repository

git clone https://github.com/Neh-Modi11/WorkerNexus.git
cd WorkerNexus

2. Create a virtual environment

python -m venv .venv

3. Activate the virtual environment

Windows PowerShell:

.venv\Scripts\Activate.ps1

macOS / Linux:

source .venv/bin/activate

4. Install dependencies

pip install -r requirements.txt

5. Run the application

python app.py

6. Open WorkerNexus

Open your browser and visit:

http://127.0.0.1:5000

The application uses a local SQLite database and provides sample records for demonstration.
