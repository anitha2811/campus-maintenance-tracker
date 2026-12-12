# Campus Maintenance Tracker

A Flask and MySQL-backed web application and REST API for submitting campus facility maintenance requests, filtering by status, and tracking repair progress.

## Tech Stack
- **Backend:** Python, Flask, `mysql-connector-python`
- **Database:** MySQL (`campus_maintenance` database, `maintenance_requests` table)
- **Frontend:** HTML, CSS, Vanilla JavaScript (`templates/index.html`)

## Project Structure
```text
campus-maintenance-tracker/
├── app.py
├── schema.sql
├── templates/
│   └── index.html
├── .gitignore
└── README.md
```

## Database Setup
Run `schema.sql` in MySQL to create the `campus_maintenance` database and `maintenance_requests` table with `request_id`, `location`, `description`, and `status` (`'open'`, `'in_progress'`, `'resolved'`).

## Local Setup & Run
1. Clone the repository and enter the project directory:
   ```bash
   git clone [https://github.com/anitha2811/campus-maintenance-tracker.git](https://github.com/anitha2811/campus-maintenance-tracker.git)
   cd campus-maintenance-tracker
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. Install required packages:
   ```bash
   python -m pip install Flask mysql-connector-python
   ```
4. Set environment variables and run the Flask server:
   ```powershell
   $env:DB_USER="root"
   $env:DB_PASSWORD="your_mysql_password"
   $env:DB_NAME="campus_maintenance"
   python -m flask --app app run
   ```
5. Open `http://127.0.0.1:5000` in your browser for the UI or test the endpoints in Postman.

## API Endpoints
- `POST /requests` — Create a new maintenance request (`201` Created; `400` Bad Request on missing or blank fields). Defaults `status` to `open`.
- `GET /requests` — Return all maintenance requests (`200` OK). Supports optional query parameter `?status=open|in_progress|resolved` (`400` on invalid filter).
- `PATCH /requests/<request_id>/status` — Update request status (`open`, `in_progress`, `resolved`) (`200` OK; `400` on invalid status; `404` if `request_id` does not exist).
