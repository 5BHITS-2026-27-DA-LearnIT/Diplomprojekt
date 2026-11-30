# Datenbank-Prototyp (SQLite)

Prototyp der Datenbankstruktur nach ER-Diagramm v2. Dient als Vorlage für die
Django-Modelle (#11). In Produktion erzeugt Django das Schema für PostgreSQL
über Migrationen; diese SQL-Dateien werden dort nicht eingespielt.

| Datei | Inhalt |
|---|---|
| `01_schema.sql` | Kernschema: accounts, content, assessments, progress |
| `02_gamification.sql` | Optional: XP, Streak, Abzeichen |
| `create_db.py` | Erzeugt `learnit.db` aus den SQL-Dateien |

## Datenbank erzeugen

```bash
cd database/prototype
python create_db.py                    # mit Gamification (17 Tabellen)
python create_db.py --no-gamification  # ohne Gamification (14 Tabellen)
python create_db.py --reset            # vorhandene learnit.db löschen und neu anlegen
```

`learnit.db` wird erzeugt und ist deshalb nicht im Repository (`.gitignore`).
