# Tiny Time Tracker

A lightweight time tracking system: a Windows system tray reminder app + a web UI for building timesheets, backed by Postgres.

## Setup

1. **Clone & install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your Postgres connection string
   ```

3. **Initialize the database:**
   ```bash
   python init_db.py
   ```

## Usage

### Tray App (reminder popup)

```bash
python -m tray_app.main
```

- Sits in the system tray with a clock icon.
- Every N minutes (configurable via `REMINDER_INTERVAL_MINUTES`), a popup asks what you're working on.
- Right-click the tray icon for: **Log Now**, **Launch Web UI**, **Quit**.
- **Launch Web UI** starts the built-in web server (if it isn't already running) and opens it in your default browser.

### Web UI (timesheet)

```bash
python -m web_ui.main
```

- Open `http://localhost:8000` (or the port set in `WEB_PORT`).
- View entries grouped by date.
- Assign hours per task inline.
- See daily and overall totals.

## Configuration

All settings via `.env` or environment variables:

| Variable                    | Default | Description                        |
|----------------------------|---------|------------------------------------|
| `DATABASE_URL`             | —       | Postgres connection string         |
| `REMINDER_INTERVAL_MINUTES`| `60`    | Minutes between reminder popups    |
| `WEB_HOST`                 | `127.0.0.1` | Host the tray-launched web server binds to |
| `WEB_PORT`                 | `8000`  | Port for the web UI                |
