# CampusHub

A lightweight student record management app built with Streamlit and SQLite.

## Features

- View and search student records
- Add, edit, and delete records
- Dashboard counts for students, groups, and email addresses
- Local SQLite storage

Student records are stored in `student_records.db` in this folder. The database is
created automatically when the app starts and is excluded from Git.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
