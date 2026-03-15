import os
from datetime import date, timedelta
from typing import Optional

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from web_ui import db

load_dotenv()

app = FastAPI(title="Tiny Time Tracker")

templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, start: Optional[str] = None, end: Optional[str] = None):
    today = date.today()
    if start:
        start_date = date.fromisoformat(start)
    else:
        start_date = today - timedelta(days=today.weekday())  # Monday of current week

    if end:
        end_date = date.fromisoformat(end)
    else:
        end_date = start_date + timedelta(days=6)  # Sunday

    entries = db.get_entries_range(start_date, end_date)
    timesheet = db.get_timesheet(start_date, end_date)

    # Group entries by date
    grouped = {}
    for entry in entries:
        d = entry["date"]
        if d not in grouped:
            grouped[d] = []
        grouped[d].append(entry)

    # Build all dates in range
    all_dates = []
    current = start_date
    while current <= end_date:
        all_dates.append(current)
        current += timedelta(days=1)

    # Timesheet summary map
    summary_map = {row["date"]: row for row in timesheet}

    grand_total = sum(float(row["total_hours"]) for row in timesheet)

    return templates.TemplateResponse("index.html", {
        "request": request,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "all_dates": all_dates,
        "grouped": grouped,
        "summary_map": summary_map,
        "grand_total": grand_total,
    })


class CreateEntryRequest(BaseModel):
    date: str
    description: str
    hours: Optional[float] = None


class UpdateHoursRequest(BaseModel):
    hours: Optional[float] = None


class UpdateDescriptionRequest(BaseModel):
    description: str


@app.post("/api/entries")
async def create_entry(body: CreateEntryRequest):
    if not body.description.strip():
        raise HTTPException(status_code=400, detail="Description cannot be empty")
    entry_date = date.fromisoformat(body.date)
    if body.hours is not None and body.hours < 0:
        raise HTTPException(status_code=400, detail="Hours cannot be negative")
    entry = db.create_entry(entry_date, body.description.strip(), body.hours)
    entry["date"] = entry["date"].isoformat()
    entry["created_at"] = entry["created_at"].isoformat()
    return entry


@app.patch("/api/entries/{entry_id}/hours")
async def update_hours(entry_id: int, body: UpdateHoursRequest):
    if body.hours is not None and body.hours < 0:
        raise HTTPException(status_code=400, detail="Hours cannot be negative")
    success = db.update_entry_hours(entry_id, body.hours)
    if not success:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"ok": True}


@app.patch("/api/entries/{entry_id}/description")
async def update_description(entry_id: int, body: UpdateDescriptionRequest):
    if not body.description.strip():
        raise HTTPException(status_code=400, detail="Description cannot be empty")
    success = db.update_entry_description(entry_id, body.description.strip())
    if not success:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"ok": True}


@app.delete("/api/entries/{entry_id}")
async def delete_entry(entry_id: int):
    success = db.delete_entry(entry_id)
    if not success:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"ok": True}


@app.get("/api/entries")
async def get_entries(start: str, end: str):
    start_date = date.fromisoformat(start)
    end_date = date.fromisoformat(end)
    entries = db.get_entries_range(start_date, end_date)
    # Convert dates to strings for JSON
    for entry in entries:
        entry["date"] = entry["date"].isoformat()
        entry["created_at"] = entry["created_at"].isoformat()
    return entries


@app.get("/api/timesheet")
async def get_timesheet(start: str, end: str):
    start_date = date.fromisoformat(start)
    end_date = date.fromisoformat(end)
    rows = db.get_timesheet(start_date, end_date)
    for row in rows:
        row["date"] = row["date"].isoformat()
        row["total_hours"] = float(row["total_hours"])
    return rows


def main():
    port = int(os.getenv("WEB_PORT", "8000"))
    uvicorn.run("web_ui.main:app", host="0.0.0.0", port=port, reload=True)


if __name__ == "__main__":
    main()
