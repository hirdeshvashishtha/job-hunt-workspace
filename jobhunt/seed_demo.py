"""Create a separate database containing fictional examples."""
import argparse
import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .db import connect, initialize


def seed(path):
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    # Never replace an existing database.
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    initialize(path)
    db = connect(path)
    today = date.today()
    rows = [
        ("Example Cloud Labs", "Cloud Operations Manager", "interview", ["Azure", "Docker", "Leadership"], 0, 3),
        ("Sample Systems", "Senior Laravel Engineer", "applied", ["Laravel", "PHP", "MySQL"], 2, None),
        ("Demo Analytics Co", "Python Platform Engineer", "screen", ["Python", "FastAPI", "Azure"], 1, 5),
        ("Fictional Digital", "IT Infrastructure Lead", "lead", ["Linux", "Docker", "CI/CD"], None, None),
        ("Example Enterprise", "Engineering Manager", "offer", ["Leadership", "Cloud"], None, None),
    ]
    stamp = datetime.now(timezone.utc).isoformat()
    try:
        with db:
            for company, title, status, skills, follow, interview in rows:
                day = lambda n: (today + timedelta(days=n)).isoformat() if n is not None else None
                cur = db.execute("""INSERT INTO applications
                    (company,title,status,url,skills,notes,follow_up,interview,created_at,updated_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (company, title, status, "https://example.com/jobs/demo", json.dumps(skills),
                     "Fictional demonstration record.", day(follow), day(interview), stamp, stamp))
                db.execute("INSERT INTO history(application_id,status,changed_at) VALUES (?,?,?)",
                           (cur.lastrowid, status, stamp))
    finally:
        db.close()
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, help="New database path; existing files are never overwritten")
    args = parser.parse_args()
    try:
        path = seed(args.db)
    except FileExistsError:
        parser.error("Database already exists. Choose a new path.")
    print(f"Created fictional demo database: {path}")


if __name__ == "__main__":
    main()
