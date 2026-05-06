import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()

# Drop old tables (so you don't get errors if re-running)
c.execute("DROP TABLE IF EXISTS tables")
c.execute("DROP TABLE IF EXISTS menu")
c.execute("DROP TABLE IF EXISTS orders")
c.execute("DROP TABLE IF EXISTS order_items")

c.execute('''
CREATE TABLE admin (
    id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT
)
''')

c.execute("INSERT INTO admin VALUES (1, 'admin', '1234')")



# TABLES TABLE
c.execute('''
CREATE TABLE tables (
    table_id INTEGER PRIMARY KEY,
    table_number INTEGER,
    qr_code TEXT
)
''')

# MENU TABLE
c.execute('''
CREATE TABLE menu (
    item_id INTEGER PRIMARY KEY,
    item_name TEXT,
    price REAL,
    category TEXT,
    image TEXT,
    availability TEXT
)
''')

# ORDERS TABLE
c.execute('''
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    table_id INTEGER,
    total_amount REAL,
    status TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# ORDER ITEMS TABLE
c.execute('''
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER,
    item_id INTEGER,
    quantity INTEGER,
    subtotal REAL
)
''')

# INSERT TABLE DATA (QR links)
c.execute("INSERT INTO tables VALUES (1, 1, 'http://127.0.0.1:5000/?table=1')")
c.execute("INSERT INTO tables VALUES (2, 2, 'http://127.0.0.1:5000/?table=2')")
c.execute("INSERT INTO tables VALUES (3, 3, 'http://127.0.0.1:5000/?table=3')")

# INSERT MENU DATA
menu_items = [
(1, 'Pizza', 250, 'Food', 'https://source.unsplash.com/300x200/?pizza', 'yes'),
(2, 'Burger', 120, 'Food', 'https://source.unsplash.com/300x200/?burger', 'yes'),
(3, 'Pasta', 200, 'Food', 'https://source.unsplash.com/300x200/?pasta', 'yes'),
(4, 'Coke', 50, 'Drinks', 'https://source.unsplash.com/300x200/?coke', 'yes'),
(5, 'Coffee', 80, 'Drinks', 'https://source.unsplash.com/300x200/?coffee', 'yes')
]

c.executemany("INSERT INTO menu VALUES (?, ?, ?, ?, ?, ?)", menu_items)

conn.commit()
conn.close()

print("✅ Database created successfully with sample data!")