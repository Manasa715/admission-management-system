# Admission Management System

A web-based application to register student applicants and manage their admission status.
Built with **Python (Flask)**, **SQLite**, **HTML** and **CSS**.

## Features
- Submit a new admission application with validation (name, email, 10-digit phone, course, percentage)
- Prevent duplicate applications using a unique email
- View all applications with a summary of Pending / Approved / Rejected counts
- Search by name or email and filter by status
- Edit applicant details
- Approve or reject applications
- Delete applications

## Tech Stack
Python, Flask, SQLite (`sqlite3`), Jinja2 templates, HTML, CSS

## Project Structure
```
admission-management-system/
|-- app.py              # routes, validation and database logic
|-- requirements.txt
|-- templates/
|   |-- base.html       # shared layout and styles
|   |-- index.html      # applications list, search, filter
|   `-- form.html       # add / edit form
`-- README.md
```

## Database
Single table `students`: `id`, `name`, `email` (unique), `phone`, `course`, `percentage`, `status`, `applied_on`.

## Run Locally
```bash
git clone https://github.com/Manasa715/admission-management-system.git
cd admission-management-system
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 in your browser. The database file is created automatically on first run.

## What I Learned
- Building CRUD operations with Flask routes and SQLite
- Server-side form validation and handling duplicate records
- Structuring a web app with templates and a database layer

## Future Improvements
- Admin login, document upload, email notifications on status change
