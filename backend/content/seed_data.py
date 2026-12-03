"""Testdaten für die Entwicklung (Issue #16): Lerninhalte aus Softwareentwicklung.

Jeder Lerninhalt und jede Karte hat einen festen ``import_key``. Daran
erkennt ``manage.py seed_content`` beim nächsten Aufruf, was es schon gibt.
Keys nicht ändern, sonst entstehen Doppelte.
"""

LEARNING_UNITS = [
    {
        'import_key': 'seed-datenstrukturen',
        'title': 'Datenstrukturen',
        'description': 'Arrays, Listen, Stapel, Warteschlangen und Bäume',
        'cards': [
            ('ds-01', 'Was ist der Unterschied zwischen einem Array und einer verketteten Liste?',
             'Ein Array liegt zusammenhängend im Speicher und erlaubt direkten Zugriff über den '
             'Index. Eine verkettete Liste verbindet Knoten über Zeiger: Einfügen und Löschen '
             'sind schnell, der Zugriff auf ein bestimmtes Element dafür langsamer.'),
            ('ds-02', 'Nach welchem Prinzip arbeitet ein Stack (Stapel)?',
             'LIFO (Last In, First Out): Das zuletzt abgelegte Element wird als Erstes entnommen.'),
            ('ds-03', 'Nach welchem Prinzip arbeitet eine Queue (Warteschlange)?',
             'FIFO (First In, First Out): Das zuerst eingefügte Element wird als Erstes entnommen.'),
            ('ds-04', 'Welche Laufzeit hat der Zugriff auf ein Array-Element über den Index?',
             'O(1), also konstant, unabhängig von der Größe des Arrays.'),
            ('ds-05', 'Was ist ein binärer Suchbaum?',
             'Ein Baum, in dem jeder Knoten höchstens zwei Kinder hat. Links stehen kleinere, '
             'rechts größere Werte als im Knoten selbst.'),
            ('ds-06', 'Wofür eignet sich eine Hash-Tabelle (z. B. dict in Python)?',
             'Für schnelles Nachschlagen über einen Schlüssel: Suchen, Einfügen und Löschen '
             'dauern im Durchschnitt O(1).'),
        ],
    },
    {
        'import_key': 'seed-http-rest',
        'title': 'HTTP & REST',
        'description': 'Methoden, Statuscodes und Ressourcen',
        'cards': [
            ('http-01', 'Welche HTTP-Methode legt in einer REST-API eine neue Ressource an?',
             'POST'),
            ('http-02', 'Welche HTTP-Methode liest eine Ressource, ohne sie zu verändern?',
             'GET'),
            ('http-03', 'Was bedeutet der Statuscode 404?',
             'Not Found: Die angefragte Ressource gibt es nicht.'),
            ('http-04', 'Was ist der Unterschied zwischen 401 und 403?',
             '401 Unauthorized: nicht angemeldet. 403 Forbidden: angemeldet bzw. erkannt, '
             'aber ohne Berechtigung.'),
            ('http-05', 'Was bedeutet „zustandslos“ (stateless) bei REST?',
             'Jede Anfrage enthält alle nötigen Informationen. Der Server merkt sich zwischen '
             'zwei Anfragen keinen Zustand des Clients.'),
            ('http-06', 'Welcher Statuscode passt zu „Ressource erfolgreich angelegt“?',
             '201 Created'),
        ],
    },
    {
        'import_key': 'seed-sql',
        'title': 'SQL Grundlagen',
        'description': 'SELECT, WHERE, JOIN und Aggregatfunktionen',
        'cards': [
            ('sql-01', 'Welche Klausel filtert Datensätze, bevor sie gruppiert werden?',
             'WHERE'),
            ('sql-02', 'Welche Klausel filtert Gruppen nach GROUP BY?',
             'HAVING'),
            ('sql-03', 'Was liefert ein INNER JOIN?',
             'Nur die Zeilen, für die es in beiden Tabellen einen passenden Partner gibt.'),
            ('sql-04', 'Was liefert ein LEFT JOIN?',
             'Alle Zeilen der linken Tabelle. Fehlt rechts ein Partner, stehen dort NULL-Werte.'),
            ('sql-05', 'Was ist ein Primärschlüssel?',
             'Eine Spalte (oder Spaltenkombination), die jede Zeile einer Tabelle eindeutig '
             'kennzeichnet. Sie darf nicht NULL sein.'),
            ('sql-06', 'Wie zählt man die Zeilen einer Tabelle „schueler“?',
             'SELECT COUNT(*) FROM schueler;'),
        ],
    },
    {
        'import_key': 'seed-git',
        'title': 'Git',
        'description': 'Versionsverwaltung im Team',
        'cards': [
            ('git-01', 'Was macht „git commit“?',
             'Es speichert die vorgemerkten Änderungen (Staging Area) als neuen Stand im '
             'lokalen Repository.'),
            ('git-02', 'Was ist der Unterschied zwischen „git fetch“ und „git pull“?',
             'fetch lädt nur die Änderungen vom Remote. pull lädt sie und führt sie zusätzlich '
             'mit dem aktuellen Branch zusammen.'),
            ('git-03', 'Wozu dient ein Branch?',
             'Um parallel an einer Änderung zu arbeiten, ohne den Hauptzweig zu verändern.'),
            ('git-04', 'Was ist ein Merge-Konflikt?',
             'Zwei Branches haben dieselbe Stelle unterschiedlich geändert. Git kann nicht '
             'automatisch entscheiden, welche Version gilt.'),
            ('git-05', 'Wozu dient ein Pull Request?',
             'Änderungen eines Branches zur Prüfung (Review) vorschlagen, bevor sie in den '
             'Hauptzweig übernommen werden.'),
        ],
    },
    {
        'import_key': 'seed-oop',
        'title': 'Objektorientierung',
        'description': 'Klassen, Objekte, Vererbung und Kapselung',
        'cards': [
            ('oop-01', 'Was ist der Unterschied zwischen einer Klasse und einem Objekt?',
             'Die Klasse ist der Bauplan, das Objekt ein konkretes Exemplar (eine Instanz) '
             'dieses Bauplans.'),
            ('oop-02', 'Was bedeutet Kapselung?',
             'Die Daten eines Objekts sind nach außen verborgen und nur über definierte '
             'Methoden erreichbar.'),
            ('oop-03', 'Was bedeutet Vererbung?',
             'Eine Klasse übernimmt Attribute und Methoden einer anderen Klasse und kann sie '
             'erweitern oder überschreiben.'),
            ('oop-04', 'Was ist Polymorphie?',
             'Objekte verschiedener Klassen können über dieselbe Schnittstelle angesprochen '
             'werden und reagieren jeweils auf ihre eigene Weise.'),
            ('oop-05', 'Was ist ein Konstruktor?',
             'Eine besondere Methode, die beim Erzeugen eines Objekts aufgerufen wird und es '
             'initialisiert (in Python __init__).'),
        ],
    },
]
