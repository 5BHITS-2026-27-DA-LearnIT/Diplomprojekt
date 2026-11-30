"""Erstellt learnit.db aus den SQL-Dateien.
Aufruf:  python create_db.py                    (mit Gamification)
         python create_db.py --no-gamification  (ohne Gamification)
         python create_db.py --reset            (vorhandene DB löschen und neu anlegen)
"""
import sqlite3, sys, os
from pathlib import Path

here = Path(__file__).parent
db = here / "learnit.db"
if "--reset" in sys.argv and db.exists():
    os.remove(db)
if db.exists():
    sys.exit("learnit.db existiert schon. Mit --reset neu anlegen.")

files = ["01_schema.sql"]
if "--no-gamification" not in sys.argv:
    files.append("02_gamification.sql")

con = sqlite3.connect(db)
con.execute("PRAGMA foreign_keys = ON")
for f in files:
    con.executescript((here / f).read_text(encoding="utf-8"))
con.commit()

tables = [r[0] for r in con.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
print(f"learnit.db erstellt mit {len(tables)} Tabellen:")
for t in tables:
    print(" -", t)
print("Foreign-Key-Prüfung:", con.execute("PRAGMA foreign_key_check").fetchall() or "ok")
con.close()