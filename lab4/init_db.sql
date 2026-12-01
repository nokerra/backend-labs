PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS difficulties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    time REAL,
    difficulty TEXT DEFAULT 'средняя',
    difficulty_id INTEGER,
    CONSTRAINT fk_recipes_difficulty
        FOREIGN KEY (difficulty_id) REFERENCES difficulties(id)
        ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_recipes_title ON recipes(title);
CREATE INDEX IF NOT EXISTS idx_recipes_difficulty_id ON recipes(difficulty_id);

INSERT OR IGNORE INTO difficulties (name) VALUES
    ('лёгкая'),
    ('средняя'),
    ('сложная');
