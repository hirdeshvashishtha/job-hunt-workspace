import os
import sqlite3
from pathlib import Path


def connect(path=None):
    path = Path(path or os.getenv("JOBHUNT_DB", "data/jobhunt.sqlite3"))
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialize(path=None):
    db = connect(path)
    try:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS applications (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          company TEXT NOT NULL, title TEXT NOT NULL, status TEXT NOT NULL,
          url TEXT, skills TEXT NOT NULL, notes TEXT NOT NULL,
          follow_up TEXT, interview TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS history (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          application_id INTEGER NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
          status TEXT NOT NULL, changed_at TEXT NOT NULL
        );
        """)
        db.commit()
    finally:
        db.close()


def get_db():
    db = connect()
    try:
        yield db
    finally:
        db.close()
