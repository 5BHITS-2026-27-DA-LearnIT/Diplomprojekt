-- OPTIONAL: Gamification (nur verwenden, wenn ihr sie umsetzt)
PRAGMA foreign_keys = ON;

CREATE TABLE progress_player_stats (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL UNIQUE
                   REFERENCES accounts_user(id) ON DELETE RESTRICT,
    xp             INTEGER NOT NULL DEFAULT 0 CHECK (xp >= 0),   -- Level wird berechnet
    streak_days    INTEGER NOT NULL DEFAULT 0 CHECK (streak_days >= 0),
    best_streak    INTEGER NOT NULL DEFAULT 0 CHECK (best_streak >= 0),
    streak_freezes INTEGER NOT NULL DEFAULT 0 CHECK (streak_freezes >= 0),
    last_study_day TEXT
);

CREATE TABLE progress_badge (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT '',
    icon        TEXT NOT NULL DEFAULT '',
    xp_reward   INTEGER NOT NULL DEFAULT 0 CHECK (xp_reward >= 0)
);

CREATE TABLE progress_user_badge (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES accounts_user(id) ON DELETE RESTRICT,
    badge_id    INTEGER NOT NULL REFERENCES progress_badge(id) ON DELETE RESTRICT,
    unlocked_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (user_id, badge_id)
);