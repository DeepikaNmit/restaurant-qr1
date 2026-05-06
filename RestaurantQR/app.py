from flask import Flask, render_template, request, redirect, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "secret"

# DATABASE FUNCTION
def db():
    return sqlite3.connect('database.db')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = db()
        user = conn.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        ).fetchone()

        if user:
            session['admin'] = True
            return redirect('/admin')
        else:
            return "Invalid Login ❌"

    return render_template('login.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    conn = db()
    total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    revenue = conn.execute("SELECT SUM(total_amount) FROM orders").fetchone()[0]

    return f"""
    <h2>Total Orders: {total_orders}</h2>
    <h2>Total Revenue: ₹{revenue}</h2>
    """

# ---------------- MENU ----------------
@app.route('/')
def menu():
    table_id = request.args.get('table', 1)
    session['table_id'] = table_id

    conn = db()
    items = conn.execute("SELECT * FROM menu WHERE availability='yes'").fetchall()

    return render_template('menu.html', items=items, table_id=table_id)

# ---------------- ADD TO CART ----------------
@app.route('/add', methods=['POST'])
def add():
    item_id = request.form['item_id']
    quantity = int(request.form['quantity'])

    if 'cart' not in session:
        session['cart'] = []

    session['cart'].append({'item_id': item_id, 'quantity': quantity})
    flash("Item added to cart ✅")

    return redirect('/')

# ---------------- CART ----------------
@app.route('/cart')
def cart():
    conn = db()
    cart_items = []
    total = 0

    for item in session.get('cart', []):
        data = conn.execute(
            "SELECT * FROM menu WHERE item_id=?",
            (item['item_id'],)
        ).fetchone()

        if data:
            subtotal = data[2] * item['quantity']
            total += subtotal
            cart_items.append((data[1], item['quantity'], subtotal))

    return render_template('cart.html', cart=cart_items, total=total)

# ---------------- REMOVE ITEM ----------------
@app.route('/remove/<int:index>')
def remove(index):
    if 'cart' in session and 0 <= index < len(session['cart']):
        session['cart'].pop(index)
        session.modified = True

    return redirect('/cart')

# ---------------- PLACE ORDER ----------------
@app.route('/place_order')
def place_order():
    if 'cart' not in session or len(session['cart']) == 0:
        return redirect('/')

    conn = db()
    table_id = session.get('table_id', 1)

    total = 0
    for item in session.get('cart', []):
        price = conn.execute(
            "SELECT price FROM menu WHERE item_id=?",
            (item['item_id'],)
        ).fetchone()[0]

        total += price * item['quantity']

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO orders (table_id, total_amount, status) VALUES (?, ?, ?)",
        (table_id, total, 'Pending')
    )

    order_id = cursor.lastrowid

    for item in session.get('cart', []):
        price = conn.execute(
            "SELECT price FROM menu WHERE item_id=?",
            (item['item_id'],)
        ).fetchone()[0]

        subtotal = price * item['quantity']

        cursor.execute("""
        INSERT INTO order_items (order_id, item_id, quantity, subtotal)
        VALUES (?, ?, ?, ?)
        """, (order_id, item['item_id'], item['quantity'], subtotal))

    conn.commit()
    session.pop('cart')

    return redirect('/success')

# ---------------- SUCCESS ----------------
@app.route('/success')
def success():
    return """
    <h2 style='color:green;text-align:center;margin-top:50px;'>
    ✅ Order Placed Successfully!
    </h2>
    <div style='text-align:center;'>
        <a href='/' style='padding:10px 20px;background:blue;color:white;text-decoration:none;'>
        Back to Menu
        </a>
    </div>
    """

# ---------------- ADMIN ----------------
@app.route('/admin')
def admin():
    if 'admin' not in session:
        return redirect('/login')

    conn = db()
    orders = conn.execute("""
    SELECT o.order_id, t.table_number, o.total_amount, o.status
    FROM orders o
    JOIN tables t ON o.table_id = t.table_id
    """).fetchall()

    return render_template('admin.html', orders=orders)

# ---------------- BILL ----------------
@app.route('/order/<int:order_id>')
def order_details(order_id):
    conn = db()

    items = conn.execute("""
    SELECT m.item_name, oi.quantity, oi.subtotal
    FROM order_items oi
    JOIN menu m ON oi.item_id = m.item_id
    WHERE oi.order_id=?
    """, (order_id,)).fetchall()

    total = conn.execute(
        "SELECT total_amount FROM orders WHERE order_id=?",
        (order_id,)
    ).fetchone()[0]

    gst = round(total * 0.05, 2)
    grand_total = round(total + gst, 2)

    return render_template(
        'bill.html',
        items=items,
        total=total,
        gst=gst,
        grand_total=grand_total,
        order_id=order_id
    )

# ---------------- UPDATE STATUS ----------------
@app.route('/update_status/<int:order_id>/<status>')
def update_status(order_id, status):
    conn = db()
    conn.execute(
        "UPDATE orders SET status=? WHERE order_id=?",
        (status, order_id)
    )
    conn.commit()

    return redirect('/admin')

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)