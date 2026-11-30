-- LearnIT: Datenbankschema (SQLite) nach ER-Diagramm v2
PRAGMA foreign_keys = ON;

-- ===== App accounts =====
CREATE TABLE accounts_user (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    TEXT NOT NULL UNIQUE,                 -- sAMAccountName
    ad_guid     TEXT UNIQUE,                          -- NULL erlaubt (Testkonten ohne AD)
    email       TEXT NOT NULL DEFAULT '',
    first_name  TEXT NOT NULL DEFAULT '',
    last_name   TEXT NOT NULL DEFAULT '',
    role        TEXT NOT NULL DEFAULT 'student'
                CHECK (role IN ('student','teacher','admin')),
    is_active   INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1)),
    date_joined TEXT NOT NULL DEFAULT (datetime('now')),
    last_login  TEXT
);

-- ===== App content =====
CREATE TABLE content_learning_unit (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    created_by_id INTEGER REFERENCES accounts_user(id) ON DELETE SET NULL,
    title         TEXT NOT NULL,
    description   TEXT NOT NULL DEFAULT '',
    position      INTEGER NOT NULL DEFAULT 0,
    is_published  INTEGER NOT NULL DEFAULT 0 CHECK (is_published IN (0,1)),
    import_key    TEXT UNIQUE,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE content_flashcard (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    learning_unit_id INTEGER NOT NULL
                     REFERENCES content_learning_unit(id) ON DELETE CASCADE,
    question         TEXT NOT NULL,
    answer           TEXT NOT NULL,
    position         INTEGER NOT NULL DEFAULT 0,
    import_key       TEXT,
    UNIQUE (learning_unit_id, import_key)
);

CREATE TABLE content_media (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    flashcard_id INTEGER NOT NULL
                 REFERENCES content_flashcard(id) ON DELETE CASCADE,
    file         TEXT NOT NULL,
    mime_type    TEXT NOT NULL
);

-- ===== App assessments =====
CREATE TABLE assessments_test (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    learning_unit_id INTEGER NOT NULL
                     REFERENCES content_learning_unit(id) ON DELETE RESTRICT,
    title            TEXT NOT NULL,
    time_limit_min   INTEGER CHECK (time_limit_min IS NULL OR time_limit_min > 0),
    is_published     INTEGER NOT NULL DEFAULT 0 CHECK (is_published IN (0,1))
);

CREATE TABLE assessments_task (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id  INTEGER NOT NULL REFERENCES assessments_test(id) ON DELETE RESTRICT,
    type     TEXT NOT NULL CHECK (type IN ('multiple_choice','cloze','free_text')),
    question TEXT NOT NULL,
    hint     TEXT,
    solution TEXT NOT NULL CHECK (json_valid(solution)),
    points   INTEGER NOT NULL DEFAULT 1 CHECK (points >= 0),
    position INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE assessments_task_media (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id   INTEGER NOT NULL REFERENCES assessments_task(id) ON DELETE CASCADE,
    file      TEXT NOT NULL,
    mime_type TEXT NOT NULL
);

CREATE TABLE assessments_attempt (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
    test_id     INTEGER NOT NULL REFERENCES assessments_test(id) ON DELETE RESTRICT,
    started_at  TEXT NOT NULL DEFAULT (datetime('now')),
    finished_at TEXT,
    score       INTEGER NOT NULL DEFAULT 0 CHECK (score >= 0),
    max_score   INTEGER NOT NULL DEFAULT 0 CHECK (max_score >= 0),
    CHECK (score <= max_score OR max_score = 0)
);

-- ===== App progress =====
CREATE TABLE progress_card_result (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
    flashcard_id     INTEGER NOT NULL REFERENCES content_flashcard(id) ON DELETE RESTRICT,
    answered_at      TEXT NOT NULL DEFAULT (datetime('now')),
    rating           INTEGER NOT NULL,               -- Skala je nach Verfahren (SM-2: 0-5)
    response_time_ms INTEGER CHECK (response_time_ms IS NULL OR response_time_ms >= 0)
);
CREATE INDEX idx_card_result_user_time ON progress_card_result (user_id, answered_at);

CREATE TABLE progress_task_result (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
    task_id          INTEGER NOT NULL REFERENCES assessments_task(id) ON DELETE RESTRICT,
    attempt_id       INTEGER REFERENCES assessments_attempt(id) ON DELETE RESTRICT,
    answered_at      TEXT NOT NULL DEFAULT (datetime('now')),
    answer           TEXT CHECK (answer IS NULL OR json_valid(answer)),
    is_correct       INTEGER CHECK (is_correct IS NULL OR is_correct IN (0,1)),
    response_time_ms INTEGER CHECK (response_time_ms IS NULL OR response_time_ms >= 0)
);
CREATE INDEX idx_task_result_user_time ON progress_task_result (user_id, answered_at);

CREATE TABLE progress_review_state (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
    flashcard_id  INTEGER NOT NULL REFERENCES content_flashcard(id) ON DELETE RESTRICT,
    last_review   TEXT,
    next_review   TEXT NOT NULL,
    algorithm     TEXT NOT NULL,                      -- Name und Version, z. B. 'sm2'
    params        TEXT NOT NULL CHECK (json_valid(params)),
    UNIQUE (user_id, flashcard_id)                    -- höchstens ein Status je Benutzer und Karte
);
CREATE INDEX idx_review_due ON progress_review_state (user_id, next_review);

CREATE TABLE progress_card_bookmark (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
    flashcard_id INTEGER NOT NULL REFERENCES content_flashcard(id) ON DELETE CASCADE,
    created_at   TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (user_id, flashcard_id)
);

CREATE TABLE progress_knowledge_state (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
    learning_unit_id INTEGER NOT NULL
                     REFERENCES content_learning_unit(id) ON DELETE RESTRICT,
    ability          REAL NOT NULL DEFAULT 0,         -- Elo theta
    answer_count     INTEGER NOT NULL DEFAULT 0 CHECK (answer_count >= 0),
    updated_at       TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (user_id, learning_unit_id)
);

CREATE TABLE progress_task_difficulty (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id      INTEGER NOT NULL UNIQUE
                 REFERENCES assessments_task(id) ON DELETE RESTRICT,
    difficulty   REAL NOT NULL DEFAULT 0,             -- Elo delta
    answer_count INTEGER NOT NULL DEFAULT 0 CHECK (answer_count >= 0)
);