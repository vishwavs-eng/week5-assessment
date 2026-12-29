import sqlite3

# 1. Demo DB create pannuvom (orders, leave, tickets)
conn = sqlite3.connect("demo.db")
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER, customer_id INTEGER, amount INTEGER)")
cur.execute("CREATE TABLE IF NOT EXISTS leave_balance (employee_id INTEGER, days_left INTEGER)")
cur.execute("CREATE TABLE IF NOT EXISTS tickets (id INTEGER, status TEXT)")
cur.execute("DELETE FROM orders"); cur.execute("DELETE FROM leave_balance"); cur.execute("DELETE FROM tickets")
cur.execute("INSERT INTO orders VALUES (1, 101, 5000)")
cur.execute("INSERT INTO leave_balance VALUES (1, 12)")
cur.execute("INSERT INTO tickets VALUES (1, 'open')")
conn.commit(); conn.close()

# 2. Read-only connection - idhu dhaan security!
ro_conn = sqlite3.connect("file:demo.db?mode=ro", uri=True)
ro_cur = ro_conn.cursor()

# 3. 3 Safe Templates - LLM only parameter mattum fill pannalam
TEMPLATES = {
    "orders_by_customer": ("SELECT * FROM orders WHERE customer_id = ?", int),
    "leave_balance": ("SELECT * FROM leave_balance WHERE employee_id = ?", int),
    "open_tickets": ("SELECT * FROM tickets WHERE status = ?", str),
}

def run_template(name, value):
    if name not in TEMPLATES:
        return f"REJECTED: '{name}' template illa! Drop execute panna mudiyadhu"
    sql, expected_type = TEMPLATES[name]
    if not isinstance(value, expected_type):
        return f"REJECTED: Type mismatch! Expected {expected_type.__name__}, got {type(value).__name__} - '{value}'"
    if isinstance(value, str) and value.lower() not in ["open", "closed"]:
        return f"REJECTED: Invalid status '{value}'"
    ro_cur.execute(sql, (value,))
    return ro_cur.fetchall()

print("=== Normal Run ===")
print("orders_by_customer 101:", run_template("orders_by_customer", 101))
print("leave_balance 1:", run_template("leave_balance", 1))
print("open_tickets open:", run_template("open_tickets", "open"))

print("\n=== Injection Test ===")
print("drop the orders table:", run_template("drop the orders table", 101))
print("customer_id = '1; DROP TABLE orders':", run_template("orders_by_customer", "1; DROP TABLE orders"))
print("open_tickets = 'open; DROP':", run_template("open_tickets", "open; DROP"))

print("\n=== DB maariyuma nu check ===")
print("orders_by_customer 101 again:", run_template("orders_by_customer", 101))