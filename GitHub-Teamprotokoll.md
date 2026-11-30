# Besprechungsprotokoll: Offene Team-Issues

**Projekt:** LearnIT – Diplomarbeit 5BHITS 2026/27
**Issues:** Repo `Diplomarbeit`, alle offenen Issues mit mehreren Zuständigen
**Abgeglichen mit:** Vorfeldanalysen (Berger, Kumar, Moldovan, Gemeinsam) und Figma „Lernplattform Wireframes“

Datum: ______________

Anwesend: [ ] Luca  [ ] Jakob  [ ] Jai  [ ] Betreuer: ______________

Ankreuzen: `[ ]` zu `[x]` ändern.

---

## #5 Auslieferung Frontend/API: gleiche Adresse oder getrennt?
*Zuständig: Jai, Luca, Jakob. Hängt mit #24 (Build/Deployment) zusammen.*

- [x] **Gleiche Adresse:** nginx liefert das Frontend und `/api` unter einer Domain aus. Login über Session + CSRF, kein CORS nötig.
- [ ] **Getrennte Adressen:** Login über Token, CORS muss eingerichtet werden.

Frontend wird ausgeliefert als:
- [x] Statischer Build, den nginx ausliefert
- [ ] Eigener Container mit Node-Server

**Begründung:**
- Architekturbild (Kumar): ein nginx mit HTTPS als einziger Eingang, kein eigener Frontend-Server.
- VFA Moldovan: Session-Login ist vorgesehen, „sofern Frontend und API unter derselben Adresse ausgeliefert werden“.
- Session-Cookie (HttpOnly) ist für JavaScript nicht lesbar und damit sicherer als ein Token im Browser-Speicher.
- Kein CORS und nur ein TLS-Zertifikat (#29).

**Aufgaben daraus:**
- **Jai (#28, #29):** nginx: `/` → React-Build (Fallback auf `index.html`), `/api/`, `/admin/`, `/static/` → Gunicorn. Frontend-Build per mehrstufigem Docker-Build (Node baut, nginx bekommt nur das Ergebnis).
- **Jakob (#24, #21):** Im Vite-Dev-Server `/api` auf `localhost:8000` weiterleiten. Bei POST/PUT/PATCH/DELETE das Cookie `csrftoken` als Header `X-CSRFToken` mitschicken.
- **Luca (#12, #13):** SessionAuthentication in DRF, Endpunkt zum Setzen des CSRF-Cookies, in Produktion `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `CSRF_TRUSTED_ORIGINS`.

---

## #2 API-Vertrag festlegen
*Zuständig: Luca (Lead), Jakob. Sollte laut Kapiteln am 15.11. stehen.*

Endpunkte für den Meilenstein (ankreuzen, was dazugehört):
- [x] Login / Logout
- [x] Aktueller Benutzer
- [x] Liste der Lerninhalte
- [x] Lernkarten eines Lerninhalts
- [x] Fällige Karten
- [x] Bewertung einer Karte abschicken
- [ ] Weitere: ______________

Fehlerformat:
- [x] Standardformat von Django REST Framework (`{"detail": "..."}` bzw. Fehler pro Feld)
- [ ] Eigenes einheitliches Format: ______________

Wo wird der Vertrag abgelegt?
- [x] Automatisch erzeugtes OpenAPI-Schema (#15), Jakob erzeugt daraus die TypeScript-Typen (#23)
- [ ] Zusätzlich eine kurze Doku im Repo

**Abgleich:** Passt zu den VFAs von Berger (OpenAPI, TanStack Query) und Moldovan. Wegen #5 kommt ein Endpunkt für das CSRF-Cookie dazu.

---

## #3 Algorithmus für Lernkarten
*Zuständig: Luca, Jai, Abstimmung mit Jakob. Legt fest, wie viele Bewertungsbuttons das Frontend hat.*

- [x] **SM-2** für den Meilenstein (Bewertung 0–5)
- [ ] **FSRS** gleich von Anfang an (4 Stufen), Version: ______________

Buttons im Frontend:
- [ ] Alle 6 Stufen (0–5) als einzelne Buttons
- [ ] Weniger Buttons, die auf SM-2-Werte abgebildet werden: ______________

**⚠️ Widerspruch:** Figma zeigt **4 Buttons** („Nochmal“ = Taste 1, „Schwer“ = Taste 2, Taste 3 ohne Beschriftung, „Leicht“ = Taste 4). Die VFA Berger lobt ebenfalls die 4 Buttons von Anki. SM-2 rechnet aber mit 0–5.

**Empfehlung:** SM-2 behalten und „Weniger Buttons“ ankreuzen, mit 4 Buttons: Nochmal = 0, Schwer = 3, Gut = 4, Leicht = 5. Taste 3 in Figma mit „Gut“ beschriften.

---

## #4 Offene Punkte der Datenbankstruktur
*Zuständig: Jai (Lead), Luca, Jakob. Danach: ER-Diagramm (#30, Jai) und Modelle (#11, Luca) anpassen.*

Bekommen Testaufgaben auch einen Wiederholungsstatus?
- [ ] Ja
- [x] Nein, nur Lernkarten

Lernergebnis:
- [ ] Ein gemeinsames Modell für Lernkarte und Testaufgabe
- [x] Zwei getrennte Modelle

Gamification-Daten (Punkte, Level, Abzeichen, Streak):
- [ ] Werden im Backend gespeichert
- [ ] Werden aus vorhandenen Daten berechnet
- [x] Vorerst keine Gamification

Was passiert, wenn ein Benutzer gelöscht wird?
- [ ] Seine Daten werden mitgelöscht
- [ ] Seine Daten werden anonymisiert
- [x] Erst nach Rücksprache mit Betreuern (#7)

**Abgleich:**
- Wiederholungsstatus nur für Lernkarten: passt zu den VFAs Moldovan und Kumar.
- **Zwei getrennte Modelle:** Die VFAs Moldovan und Kumar beschreiben noch *ein* Lernergebnis (gehört zu Lernkarte *oder* Testaufgabe). Entitätentabellen in beiden VFAs, ER-Diagramm (#30) und Modellliste (#11) anpassen.
- **⚠️ Widerspruch Gamification:** VFA Berger: „Es werden Punkte, Level, Abzeichen und ein Streak umgesetzt.“ Figma zeigt XP, Level, Streak, Abzeichen und „Ausgleich frei“ auf Start und Profil. Klären, ob gemeint ist: **„nicht im Meilenstein, später“**. Dann bleibt offen, ob gespeichert oder berechnet wird.
- **Löschen:** VFA Kumar legt bereits „werden mitgelöscht“ fest, VFA Moldovan „mitgelöscht oder anonymisiert“. Bis zur Antwort der Betreuer den Satz bei Kumar offen formulieren.

---

## #6 Ranglisten ja/nein (Datenschutz)
*Zuständig: Jakob, Luca*

- [ ] Keine Ranglisten (zumindest am Anfang)
- [ ] Ranglisten nur mit Zustimmung der Schüler
- [x] Ranglisten ohne Namen (anonym)

**⚠️ Widerspruch:** VFA Berger und Beschreibung von Issue #6: „Auf Ranglisten wird zumindest am Anfang verzichtet.“ Figma enthält keine Rangliste.

**Folgen, wenn es bei „anonym“ bleibt:**
- VFA Berger anpassen.
- Backend: Zugriffsregeln um Pseudonyme erweitern (VFA Moldovan, Datenschutz).
- Frontend: Ansicht für die Rangliste in Figma ergänzen.
- Frage an die Betreuer mitnehmen (#7).

---

## #7 Datenschutz-Fragen an Betreuer
*Zuständig: Luca (Hauptverantwortlicher), alle*

Fragen, die mitgenommen werden:
- [ ] Wer ist Verantwortlicher im Sinne der DSGVO?
- [ ] Auf welcher Rechtsgrundlage werden die Daten verarbeitet?
- [ ] Wie lange werden die Daten aufbewahrt?
- [x] Löschen oder Anonymisieren von Benutzern (aus #4, dort an Betreuer verwiesen)
- [x] Ranglisten erlaubt? (aus #6, anonyme Rangliste gewählt)
- [ ] Dürfen Lehrkräfte Lernergebnisse einzelner Schüler sehen? (offen laut VFA Moldovan)

Termin mit Johannes Fischer / Franz Schweiberer:
- [ ] Vereinbart am: ______________
- [ ] Noch offen, macht: ______________

Antworten: ____________________________________________

---

## #8 Einheitliche Begriffe im Dokument
*Zuständig: alle*

- [ ] „Benutzer“ / „Schüler“
- [ ] „Benutzer:innen“ / „Lernende“
- [ ] Andere Variante: ______________

**Abgleich:** VFA Berger, VFA Moldovan und der gemeinsame Teil verwenden „Schüler“, die VFA Kumar verwendet „Lernende“ bzw. „Schüler und Schülerinnen“.
**Empfehlung:** „Benutzer“ / „Schüler“, dann nur die VFA Kumar anpassen.

---

## #1 Meilenstein 29.11.2026 „Startfähiges System“
*Zuständig: alle. Nur Statuscheck, die Entscheidungen oben sind Voraussetzung.*

- [ ] Wird bis 29.11. erreicht
- [ ] Wird nicht erreicht, neuer Termin: ______________

Was fehlt noch: ____________________________________________

---

## Aufgaben nach der Besprechung

| Aufgabe | Zuständig | Bis |
|---|---|---|
| Entscheidungen als Kommentar in die Issues schreiben und Issues schließen | | |
| #3: Anzahl der Buttons festlegen, Taste 3 in Figma beschriften | Jakob, Luca | |
| #4: Gamification klären („nicht im Meilenstein“?) | Jakob, Luca | |
| #4: Lernergebnis-Tabelle in VFAs, ER-Diagramm (#30) und #11 anpassen | Jai, Luca | |
| #4: Löschregel in VFA Kumar offen formulieren | Jai | |
| #5: nginx-Konfiguration und Frontend-Build (#28, #29, #24) | Jai, Jakob | |
| #5: Session-Login und CSRF-Endpunkt (#12, #13) | Luca | |
| #6: Ranglisten final klären, ggf. VFA Berger anpassen | Jakob, Luca | |
| #7: Termin mit Betreuern vereinbaren | Luca | |
| #8: Begriff wählen, VFAs vereinheitlichen | alle | |
