# Village Development System

A Python Flask web application for managing village residents, complaints,
government schemes, and development projects.

## Features

- Dashboard with village statistics
- Add, edit, view, and delete resident records
- Register and track village complaints
- Manage government schemes
- Track village development projects and their status
- SQLite database for local data storage
- Responsive interface with a green village theme

## Technologies

- Python
- Flask
- SQLite
- HTML and CSS (rendered from the Flask application)

## Project structure

```text
Village-Development-System/
├── villagedev.py
├── requirements.txt
├── README.md
├── .gitignore
└── screenshots/
    ├── 01-dashboard.jpg
    ├── 02-villagers.jpg
    ├── 03-complaints.jpg
    ├── 04-government-schemes.jpg
    └── 05-development-projects.jpg
```

## Requirements

- Python 3.9 or newer
- pip

## Run the project locally

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. (Recommended) Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install the required package:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the application:

   ```bash
   python villagedev.py
   ```

6. Open this address in your browser:

   http://127.0.0.1:5000

The application creates its SQLite database (`village.db`) automatically
when it starts. The database is intentionally excluded from Git using
`.gitignore`; it is local application data, not source code.

## Screenshots

See the `screenshots/` folder for the dashboard and main application pages.

## Important notes

- The application currently runs in Flask's local development mode.
  `debug=True` should not be used on a public production server.
- Do not commit real residents' personal information, phone numbers,
  passwords, secret keys, or a database containing private records.
- The optional background image is expected to be named
  `village_background.jpg` and placed beside `villagedev.py` if you use it.
  The application can still run without that optional image.

## Author

Add your name here.
