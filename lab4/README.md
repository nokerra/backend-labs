# Лабораторная работа №4: Основы SQL. Работа с SQLite

**Студент:** Хвостов Ростислав Романович

**Группа:** ПИЖ-б-о-25-2

## Цель работы
Освоить базовые операции SQL. Научиться создавать таблицы, наполнять их данными, выполнять выборку, обновление и удаление записей. Понять разницу между SQL-запросами и работой с данными в памяти. Научиться использовать SQLite в качестве локальной СУБД для прототипирования и обучения.

## Теоритическое обоснование
- SQL (Structured Query Language) - язык структурированных запросов для
работы с реляционными базами данных. SQL позволяет:
1. создавать таблицы и схемы (DDL - Data Definition Language);
2. манипулировать данными (DML - Data Manipulation Language);
3. управлять доступом (DCL - Data Control Language);
4. управлять транзакциями (TCL - Transaction Control Language).

## Ход работы
**Код работы:**

```python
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
```

**Файл init_db.sql**

```sql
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

```

**Вывод в консоль**

```
(1, 'Омлет', 10.0, 'лёгкая')
(2, 'Борщ', 110.0, 'сложная')
(3, 'Карбонара', 25.0, 'средняя')
(4, 'Цезарь', 15.0, 'лёгкая')
(5, 'Плов', 50.0, 'средняя')
(2, 'Борщ', 110.0, 'сложная')
(5, 'Плов', 50.0, 'средняя')
(2, 'Борщ', 120.0, 'сложная')
(1, 'Омлет', 10.0, 'лёгкая')
(2, 'Борщ', 120.0, 'сложная')
(4, 'Цезарь', 15.0, 'лёгкая')
(5, 'Плов', 50.0, 'средняя')
(2, 'Борщ', 120.0, 'сложная')
(1, 'Омлет', 10.0, 'лёгкая')
(5, 'Плов', 50.0, 'средняя')
(4, 'Цезарь', 15.0, 'лёгкая')
(2, 'Борщ', 120.0, 'сложная')
(5, 'Плов', 50.0, 'средняя')
(4, 'Цезарь', 15.0, 'лёгкая')
(1, 'Омлет', 10.0, 'лёгкая')
(2, 'Борщ', 120.0, 'сложная')
(4, 'Цезарь', 15.0, 'лёгкая')
(1, 'Омлет', 10.0, 'лёгкая')
(4, 'Цезарь', 15.0, 'лёгкая')
(1, 'Омлет', 10.0, 'лёгкая')
(5, 'Плов', 50.0, 'средняя')
(48.75,)
('лёгкая', 2)
('сложная', 1)
('средняя', 1)
('Омлет', 10.0, 'лёгкая')
('Борщ', 120.0, 'сложная')
('Цезарь', 15.0, 'лёгкая')
('Плов', 50.0, 'средняя')
('лёгкая', 'Омлет')
('лёгкая', 'Цезарь')
('средняя', 'Плов')
('сложная', 'Борщ')
GROUP BY + HAVING: [('сложная', 1, 120.0), ('
Подзапрос: [('Борщ', 120.0), ('Плов', 50.0)]
```

**Таблица recipes**
![]("./recipes.png")

**Таблица recipes2**
![]("./recipes2.png")

**Таблица difficulties**
![]("./difficulties.png")

# Вывод
Освоили базовые операции SQL. Научились создавать таблицы, наполнять их данными, выполнять выборку, обновление и удаление записей. Поняли разницу между SQL-запросами и работой с данными в памяти. Научились использовать SQLite в качестве локальной СУБД для прототипирования и обучения.


# Контрольные вопросы
1. Что такое SQL? Для чего он используется?
Ответ: SQL - это декларативный язык структурированных запросов. Он используется для создания, изменения, удаления и получения данных в реляционных базах данных.
2. Что такое SQLite? Чем он отличается от PostgreSQL/MySQL?
Ответ: SQLite - это встраиваемая бессерверная СУБД, которая хранит всю базу данных в одном локальном файле. В отличие от клиент-серверных PostgreSQL и MySQL, она не требует установки отдельного сервера и лучше подходит для локальных приложений и прототипов, чем для высоких нагрузок с множеством одновременных записей.
3. Какие основные типы данных в SQLite?
Ответ: В SQLite используется пять основных классов хранения: NULL, INTEGER, REAL, TEXT (строки) и BLOB (бинарные данные).
4. Как создать таблицу? Что такое PRIMARY KEY?
Ответ: Таблица создается с помощью команды CREATE TABLE имя_таблицы (столбец тип, ...). PRIMARY KEY (первичный ключ) - это ограничение, которое уникально идентифицирует каждую запись в таблице и не допускает значений NULL.
5. Как вставить данные? Что делает INSERT?
Ответ: Для вставки используется конструкция INSERT INTO таблица (столбцы) VALUES (значения). Оператор INSERT добавляет одну или несколько новых строк с данными в указанную таблицу.
6. Как выбрать все данные из таблицы?
Ответ: Для получения всех записей и всех столбцов используется запрос SELECT * FROM имя_таблицы.
7. Как выбрать данные с условием? Что такое WHERE?
Ответ: Данные с условием выбираются добавлением фильтра в конец запроса: SELECT * FROM таблица WHERE условие. Оператор WHERE задает критерии отбора, которым должны соответствовать строки для попадания в результат.
8. Как обновить данные? Что делает UPDATE?
Ответ: Обновление выполняется командой UPDATE таблица SET столбец = значение WHERE условие. Оператор UPDATE изменяет существующие данные в строках, удовлетворяющих заданному условию.
9. Как удалить данные? Что делает DELETE?
Ответ: Удаление выполняется запросом DELETE FROM таблица WHERE условие. Оператор DELETE безвозвратно удаляет из таблицы строки, которые подходят под указанное условие (без WHERE удалятся все строки).
10. Что такое AUTOINCREMENT?
Ответ: AUTOINCREMENT - это ключевое слово для целочисленного первичного ключа, которое заставляет СУБД автоматически генерировать уникальное возрастающее число для каждой новой записи. Это гарантирует, что даже после удаления строк их старые идентификаторы не будут использованы повторно.
11. Как отсортировать данные? Что делает ORDER BY?
Ответ: Сортировка задается в конце запроса через ORDER BY столбец ASC|DESC. Оператор ORDER BY упорядочивает результирующие строки по возрастанию (ASC, по умолчанию) или убыванию (DESC) значений указанных столбцов.
12. Как ограничить количество строк? Что такое LIMIT и OFFSET?
Ответ: Ограничение задается конструкцией LIMIT количество OFFSET отступ. LIMIT определяет максимальное число возвращаемых строк, а OFFSET указывает, сколько первых строк нужно пропустить перед началом вывода.
13. Как реализовать поиск по подстроке? Что такое LIKE?
Ответ: Поиск реализуется через условие WHERE столбец LIKE 'шаблон'. Оператор LIKE сравнивает строки с шаблоном, используя спецсимволы % (любое количество любых символов) и _ (один любой символ).
14. Как выбрать данные в диапазоне? Что такое BETWEEN?
Ответ: Выбор в диапазоне записывается как WHERE столбец BETWEEN значение1 AND значение2. Оператор BETWEEN проверяет, попадает ли значение в заданный интервал включительно (от нижней до верхней границы).
15. Как выбрать данные из списка? Что такое IN?
Ответ: Выбор из списка оформляется как WHERE столбец IN (значение1, значение2, ...). Оператор IN проверяет, совпадает ли значение столбца хотя бы с одним элементом из перечисленного набора.
16. Какие агрегатные функции вы знаете?
Ответ: К основным агрегатным функциям относятся COUNT() (подсчет строк), SUM() (сумма значений), AVG() (среднее арифметическое), MIN() (минимальное значение) и MAX() (максимальное значение).
17. Что такое GROUP BY? Для чего используется?
Ответ: GROUP BY - это оператор группировки строк с одинаковыми значениями в указанных столбцах. Он используется совместно с агрегатными функциями для получения сводной статистики по каждой отдельной группе.
18. Чем отличается WHERE от HAVING?
Ответ: WHERE фильтрует отдельные исходные строки таблицы еще до их группировки и вычисления агрегатных функций. HAVING фильтрует уже сформированные группы данных после выполнения GROUP BY и позволяет использовать условия с агрегатными функциями.
19. Как реализовать пагинацию через SQL?
Ответ: Пагинация реализуется с помощью связки LIMIT и OFFSET вместе с обязательной сортировкой ORDER BY. Для получения конкретной страницы используется формула: LIMIT размер_страницы OFFSET (номер_страницы - 1) * размер_страницы.
20. Как избежать SQL-инъекций? Что такое параметризованные запросы?
Ответ: Чтобы избежать SQL-инъекций, нельзя склеивать пользовательский ввод со строкой запроса через форматирование строк, нужно использовать параметризованные запросы. Параметризованный запрос содержит плейсхолдеры (например, ?), куда драйвер БД безопасно подставляет значения как чистые данные, экранируя любые попытки выполнить вредоносный SQL-код.
21. Что такое FOREIGN KEY? Зачем нужен?
Ответ: FOREIGN KEY (внешний ключ) - это столбец или группа столбцов, ссылающихся на PRIMARY KEY другой таблицы. Он нужен для связывания таблиц между собой и обеспечения ссылочной целостности, не позволяя вставить несуществующий идентификатор или удалить связанную запись.
22. Что такое JOIN? Какие виды JOIN вы знаете?
Ответ: JOIN - это оператор для объединения строк из двух и более таблиц на основе логического условия связи между ними. Основные виды: INNER JOIN, LEFT (OUTER) JOIN, RIGHT (OUTER) JOIN, FULL (OUTER) JOIN и CROSS JOIN.
23. Чем отличается INNER JOIN от LEFT JOIN?
Ответ: INNER JOIN возвращает только те строки, для которых нашлось совпадение в обеих объединяемых таблицах. LEFT JOIN возвращает все строки из левой таблицы и совпавшие с ними строки из правой, подставляя NULL в столбцы правой таблицы, если совпадений нет.
24. Что такое подзапрос? Приведите пример.
Ответ: Подзапрос - это SQL-запрос, вложенный внутрь другого запроса (например, в блок WHERE или FROM) для получения промежуточных данных. Пример: SELECT title FROM recipes WHERE time > (SELECT AVG(time) FROM recipes).
25. Что такое транзакция? Что делают BEGIN, COMMIT, ROLLBACK?
Ответ: Транзакция - это неделимая последовательность операций с БД, которая выполняется целиком либо не выполняется вовсе. BEGIN открывает транзакцию, COMMIT фиксирует все сделанные изменения в базе, а ROLLBACK отменяет их и возвращает БД в исходное состояние при возникновении ошибки.
26. Что такое индекс? Зачем нужен? Как создать?
Ответ: Индекс - это специальная структура данных (обычно B-дерево), ускоряющая поиск и сортировку записей по определенным столбцам за счет небольшого замедления записи и расхода памяти. Создается командой CREATE INDEX имя_индекса ON таблица (столбец).
27. Как организовать миграции БД?
Ответ: Миграции организуют с помощью специальных инструментов (например, Alembic для Python или Flyway), которые хранят последовательные скрипты изменения схемы БД в системе контроля версий. Инструмент отслеживает текущую версию базы в служебной таблице и позволяет накатывать или откатывать изменения структуры без потери данных.
28. Что такое нормализация? Какие нормальные формы вы знаете?
Ответ: Нормализация - это процесс проектирования структуры БД путем разбиения таблиц для устранения избыточности данных и аномалий при их изменении. Основные нормальные формы: 1НФ (атомарность значений), 2НФ (отсутствие частичной зависимости от составного ключа), 3НФ (отсутствие транзитивных зависимостей неключевых полей) и НФ Бойса - Кодда (BCNF).
29. Как оптимизировать SQL-запросы?
Ответ: Для оптимизации создают индексы по столбцам из условий WHERE, JOIN и ORDER BY, а также избегают выборки лишних данных через SELECT *. Дополнительно стараются минимизировать количество вложенных подзапросов, используют пагинацию и анализируют узкие места с помощью профилировщиков.
30. Что такое EXPLAIN? Как использовать для анализа запросов?
Ответ: EXPLAIN (в SQLite также EXPLAIN QUERY PLAN) - это команда, показывающая план выполнения SQL-запроса, который выбрал оптимизатор СУБД. Для анализа ее ставят перед проблемным SELECT-запросом, чтобы проверить, используются ли созданные индексы (INDEX SCAN) или происходит медленное полное сканирование таблицы (FULL TABLE SCAN).
