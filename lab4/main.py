import sqlite3

dishes = [
    ("Омлет", 10.0, "лёгкая"),
    ("Борщ", 110.0, "сложная"),
    ("Карбонара", 25.0),
    ("Цезарь", 15.0, "лёгкая"),
    ("Плов", 50.0, "средняя"),
]

db = sqlite3.connect("lab4.db")
cursor = db.cursor()

cursor.execute("""
  CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    time REAL,
    difficulty TEXT DEFAULT 'средняя'
  )
""")

for i in dishes:
  if len(i) == 3:
    cursor.execute(
        "INSERT INTO recipes (title, time, difficulty) VALUES (?, ?, ?)", i
    )
  elif len(i) == 2:
    cursor.execute("INSERT INTO recipes (title, time) VALUES (?, ?)", i)

cursor.execute("SELECT * FROM recipes")
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("SELECT * FROM recipes WHERE time > ?", (30.0,))
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("UPDATE recipes SET time = ? WHERE id = ?", (120.0, 2))
cursor.execute("SELECT * FROM recipes WHERE id = ?", (2,))
print(cursor.fetchone())

cursor.execute("DELETE FROM recipes WHERE id = ?", (3,))
cursor.execute("SELECT * FROM recipes")
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("SELECT * FROM recipes ORDER BY title")
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("SELECT * FROM recipes ORDER BY time DESC")
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("SELECT * FROM recipes LIMIT 2 OFFSET 1")
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("SELECT * FROM recipes WHERE title LIKE '%мл%'")
print(cursor.fetchone())

cursor.execute("SELECT * FROM recipes WHERE time BETWEEN 15.0 AND 30.0")
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("SELECT * FROM recipes WHERE title IN ('Омлет', 'Плов')")
for recipe in cursor.fetchall():
  print(recipe)

cursor.execute("SELECT AVG(time) FROM recipes")
print(cursor.fetchone())

cursor.execute("""
  SELECT 
    difficulty, 
    COUNT(*) AS dishes 
  FROM RECIPES 
  GROUP BY difficulty
""")
for i in cursor.fetchall():
  print(i)

db.execute("PRAGMA foreign_keys = ON;")

cursor.execute("""
  CREATE TABLE IF NOT EXISTS difficulties (
    id INTEGER PRIMARY KEY AUTOINCREMENT, 
    name TEXT NOT NULL UNIQUE
  )
""")

cursor.executemany(
    "INSERT OR IGNORE INTO difficulties (name) VALUES (?)",
    [("лёгкая",), ("средняя",), ("сложная",)],
)

cursor.execute("""
  CREATE TABLE IF NOT EXISTS recipes2 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    time REAL,
    difficulty_id INTEGER DEFAULT 2,
    FOREIGN KEY (difficulty_id) REFERENCES difficulties(id)
  )
""")

cursor.execute("""
  INSERT OR IGNORE INTO recipes2 (id, title, time, difficulty_id)
  SELECT r.id, r.title, r.time, d.id
  FROM recipes r
  JOIN difficulties d ON r.difficulty = d.name
""")

cursor.execute("""
  SELECT r.title, r.time, d.name
  FROM recipes2 r
  JOIN difficulties d ON r.difficulty_id = d.id
""")
for row in cursor.fetchall():
  print(row)

cursor.execute("""
  SELECT d.name, r.title
  FROM difficulties d
  LEFT JOIN recipes2 r ON d.id = r.difficulty_id
""")
for row in cursor.fetchall():
  print(row)

cursor.execute("""
  SELECT d.name, COUNT(r.id) AS total, AVG(r.time) AS avg_time
  FROM difficulties d
  JOIN recipes2 r ON d.id = r.difficulty_id
  GROUP BY d.name
  HAVING AVG(r.time) > 20
""")
print("GROUP BY + HAVING:", cursor.fetchall())

cursor.execute("""
  SELECT title, time
  FROM recipes2
  WHERE time > (SELECT AVG(time) FROM recipes2)
""")
print("Подзапрос:", cursor.fetchall())

db.commit()

try:
  cursor.execute("BEGIN")
  cursor.execute("UPDATE recipes2 SET time = time + 5 WHERE difficulty_id = 1")
  cursor.execute(
      "INSERT INTO recipes2 (title, time, difficulty_id) VALUES ('Ошибка', 10,"
      " 999)"
  )
  db.commit()
except sqlite3.Error as e:
  db.rollback()
  print("Транзакция отменена (ROLLBACK):", e)

cursor.execute(
    "CREATE INDEX IF NOT EXISTS idx_recipes2_title ON recipes2(title)"
)
cursor.execute(
    "CREATE INDEX IF NOT EXISTS idx_recipes2_difficulty_id ON"
    " recipes2(difficulty_id)"
)

db.commit()
db.close()