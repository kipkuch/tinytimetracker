import psycopg
from tray_app.config import DATABASE_URL


def save_entry(description: str) -> None:
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            "INSERT INTO time_entries (description) VALUES (%s)",
            (description,),
        )
        conn.commit()
