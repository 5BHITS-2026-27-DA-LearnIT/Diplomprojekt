# Backend (Django + Django REST Framework)

## Lokal starten

```powershell
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
$env:DJANGO_SECRET_KEY='lokal-nur-zum-testen'; $env:DJANGO_DEBUG='True'
python manage.py migrate
python manage.py create_test_accounts --password <passwort>
python manage.py seed_content
python manage.py runserver
```

`create_test_accounts` legt die Testkonten `schueler1`–`schueler3` (Schüler), `lehrer1` (Lehrkraft) und `admin1` (Administrator, darf in `/admin/`) mit demselben Passwort an. Mehrfach ausführbar.

`seed_content` (#16) legt fünf veröffentlichte Lerninhalte mit 28 Lernkarten aus Softwareentwicklung an (Datenstrukturen, HTTP & REST, SQL, Git, Objektorientierung). Die Daten stehen in [content/seed_data.py](content/seed_data.py). Mehrfach ausführbar: Inhalte und Karten werden über `import_key` wiedererkannt und aktualisiert, gelöscht wird nichts.

### Zusammen mit dem Frontend

1. Backend wie oben starten (Port 8000).
2. Im Ordner `frontend` eine Datei `.env` mit `VITE_API_URL=/api` und `VITE_USE_MOCKS=false` anlegen, dann `npm run dev` (Port 5173). Vite leitet `/api` an Django weiter.
3. Unter `http://localhost:5173` mit `schueler1` anmelden.

`DJANGO_CSRF_TRUSTED_ORIGINS` braucht man dafür nicht: Vite gibt den Host `localhost:5173` unverändert weiter, Origin und Host passen also zusammen.

Ohne `POSTGRES_DB` läuft lokal SQLite. Alle Umgebungsvariablen stehen in [.env.example](.env.example).

Tests: `python manage.py test`

## Grundregeln der API (#12)

- **Anmeldung:** Django-Sitzung (SessionAuthentication). Frontend und API laufen unter derselben Adresse (Entscheidung zu #5), daher kein CORS und keine Tokens.
- **Zugriff:** Global gilt `IsAuthenticated`. Ohne Anmeldung antwortet die API mit `403`. Ausnahmen (z. B. Login, CSRF) werden pro View mit `AllowAny` gesetzt.
- **CSRF:** POST, PUT, PATCH und DELETE brauchen den Header `X-CSRFToken`.
- **Eigene Daten:** Jede View mit benutzerbezogenen Daten (Lernergebnisse, Testversuche, Wiederholungsstatus) erbt von `OwnedByUserMixin` ([api/mixins.py](api/mixins.py)). Der Besitzer kommt immer aus der Sitzung, nie aus den Anfragedaten.
- **Format:** Nur JSON. Die HTML-Ansicht von DRF gibt es nur bei `DJANGO_DEBUG=True`. Fehler im Standardformat von DRF (`{"detail": "..."}` bzw. Fehler pro Feld), siehe #2.

## Endpunkte

| Methode | Pfad | Anmeldung | Zweck |
|---|---|---|---|
| GET | `/api/auth/csrf/` | nein | Setzt das Cookie `csrftoken`, Antwort `204` |
| POST | `/api/auth/login/` | nein (CSRF nötig) | `{"username", "password"}` → Benutzer (`200`), falsch → `400` |
| POST | `/api/auth/logout/` | ja | Beendet die Sitzung, Antwort `204` |
| GET | `/api/auth/me/` | ja | Angemeldeter Benutzer, sonst `403` |
| GET | `/api/learning-units/` | ja | Veröffentlichte Lerninhalte (Themen) mit `card_count` und `due_count` |
| GET | `/api/learning-units/{id}/` | ja | Ein Lerninhalt |
| GET | `/api/learning-units/{id}/flashcards/` | ja | Alle Karten eines Lerninhalts |
| GET | `/api/flashcards/due/` | ja | Fällige Karten, optional `?learning_unit={id}` |
| POST | `/api/flashcards/{id}/review/` | ja | Bewertung `{"rating": 0–5, "response_time_ms"?}` → nächster Termin (`201`) |

Benutzer-Antwort: `{"id", "username", "first_name", "last_name", "email", "role"}` mit `role` = `student`, `teacher` oder `admin`.

Falsche Anmeldedaten: `400` mit `{"non_field_errors": ["Benutzername oder Passwort falsch."]}`. Zu viele Versuche (Standard 10 pro Minute je IP-Adresse): `429`.

### Lernen (#14)

- **Fällig** sind Karten, deren Wiederholungstermin erreicht ist (älteste zuerst), danach **neue Karten** (noch nie bewertet) bis zum Tageslimit `DJANGO_NEW_CARDS_PER_DAY` (Standard 20).
- **Bewertung** nach SM-2: `0` = gar nicht gewusst … `5` = perfekt. Unter 3 beginnt die Karte von vorne (morgen wieder fällig). Antwort: `{"flashcard", "next_review", "interval_days", "repetitions"}`.
- Bei 4 Buttons im Frontend (Protokoll #3, noch offen) empfohlen: Nochmal = 0, Schwer = 3, Gut = 4, Leicht = 5.
- Nur veröffentlichte Lerninhalte sind sichtbar, sonst `404`. Lernstand und Ergebnisse gelten immer für den angemeldeten Benutzer.
- Aufbau: SM-2-Rechnung in [adaptive/sm2.py](adaptive/sm2.py), Ablauf (Ergebnis speichern, Status berechnen und speichern, eine Transaktion) in [progress/services.py](progress/services.py), die App `api` ruft nur auf.

## OpenAPI-Schema (#15)

Der API-Vertrag (#2) wird aus dem Code erzeugt und liegt als [openapi.yaml](openapi.yaml) im Repo.

- **Nach jeder Änderung an der API neu erzeugen:** `python manage.py spectacular --validate --fail-on-warn --file openapi.yaml`. Ein Test schlägt fehl, wenn die Datei veraltet ist.
- **Im laufenden Server:** `/api/schema/` (YAML, `?format=json` für JSON) und `/api/docs/` (Swagger-Oberfläche zum Ausprobieren). Bei `DJANGO_DEBUG=True` frei zugänglich, sonst nur angemeldet.
- Die Swagger-Oberfläche lädt ihre Skripte von cdn.jsdelivr.net, braucht also Internet.

## Hinweise für das Frontend (Jakob, #21, #24)

1. Beim Start der App einmal `GET /api/auth/csrf/` aufrufen.
2. Bei POST, PUT, PATCH und DELETE den Wert des Cookies `csrftoken` im Header `X-CSRFToken` mitschicken.
3. Anfragen mit Cookies senden (bei `fetch` ist das bei gleicher Adresse Standard: `credentials: 'same-origin'`).
4. Im Vite-Dev-Server `/api` auf `http://localhost:8000` weiterleiten (`server.proxy`), damit auch beim Entwickeln nur eine Adresse verwendet wird.
5. `403` ohne Anmeldung → zur Login-Seite.
6. **Nach dem Login das Cookie `csrftoken` neu lesen.** Django erneuert das Token beim Login, das alte gilt dann nicht mehr.
7. **TypeScript-Typen (#23)** aus [openapi.yaml](openapi.yaml) erzeugen, z. B. mit openapi-typescript: `npx openapi-typescript ../backend/openapi.yaml -o src/api/schema.d.ts`. Die Typen heißen dort wie im Schema (`LearningUnit`, `Flashcard`, `DueFlashcard`, `ReviewRequest`, `ReviewResult`, `User`).

## Hinweise für die Infrastruktur (Jai, #28, #29)

- In Produktion setzen: `DJANGO_ALLOWED_HOSTS=<domain>` und `DJANGO_CSRF_TRUSTED_ORIGINS=https://<domain>`.
- `DJANGO_BEHIND_PROXY=True` nur setzen, wenn nginx den Header `X-Forwarded-Proto` **immer selbst setzt** (`proxy_set_header X-Forwarded-Proto $scheme;`). Sonst könnte ein Client ihn fälschen.
- Weiterleitung von HTTP auf HTTPS und HSTS macht nginx, nicht Django. `manage.py check --deploy` meldet deshalb absichtlich die Warnungen `security.W004` und `security.W008`.
- nginx: `/` → React-Build (Fallback auf `index.html`), `/api/`, `/admin/` → Gunicorn, `/media/` → Volume aus `DJANGO_MEDIA_ROOT`.
- Mit `DJANGO_BEHIND_PROXY=True` nimmt die Login-Begrenzung die Client-IP aus `X-Forwarded-For`. nginx braucht dafür `proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;`.
- Testkonten im Container: `docker compose exec <backend> python manage.py create_test_accounts` mit `DJANGO_TEST_ACCOUNT_PASSWORD` in der `.env`.

## Datenmodell (#11)

Die Modelle folgen dem DB-Prototyp v2 in [database/prototype/](../database/prototype/), mit denselben Tabellennamen. Die Gamification-Tabellen sind noch nicht umgesetzt (Protokoll: „vorerst keine Gamification“).

| App | Modelle |
|---|---|
| accounts | `User` (mit `role`: student/teacher/admin, `ad_guid`) |
| content | `LearningUnit`, `Flashcard`, `Media` |
| assessments | `Test`, `Task`, `TaskMedia`, `Attempt` |
| progress | `CardResult`, `TaskResult`, `ReviewState`, `CardBookmark`, `KnowledgeState`, `TaskDifficulty` |

Regeln, die die Datenbank absichert:

- Ein Wiederholungsstatus je Benutzer und Lernkarte, Bewertung nur 0–5 (SM-2).
- Benutzer mit Lerndaten können nicht gelöscht werden (`RESTRICT`), bis geklärt ist, ob gelöscht oder anonymisiert wird (Protokoll #4, #7).
- Lernkarten mit Ergebnissen und Lerninhalte mit Tests können nicht gelöscht werden.

Medien zu Lernkarten haben ein Feld `alt` (Alternativtext für Screenreader, leer bei reiner Dekoration). Die API liefert es in `media[]` als `{"url", "mime_type", "alt"}`.

Hochgeladene Dateien landen in `DJANGO_MEDIA_ROOT` und werden in Produktion von nginx unter `/media/` ausgeliefert.

## Offen

- Die Login-Begrenzung zählt im Arbeitsspeicher je Gunicorn-Prozess. Bei mehreren Prozessen sind es entsprechend mehr Versuche. Für den Prototyp reicht das, später gemeinsamen Cache prüfen.
- Active Directory (django-auth-ldap) kommt nach dem Meilenstein: Backend in `AUTHENTICATION_BACKENDS` vor `ModelBackend` eintragen, die API bleibt gleich.
- `/static/` für den Django-Admin: `STATIC_ROOT` und `collectstatic` fehlen noch (gehört zu #28).
- Migrationen wurden bisher nur mit SQLite getestet, noch nicht mit PostgreSQL.
