from datetime import datetime
from decimal import Decimal
from database import get_connection

# ==========================================
# 1. FOOD MENU MANAGEMENT
# ==========================================
def add_menu_item():
    print("\n--- Add Food Menu Item ---")
    item_name = input("Enter Dish / Item Name: ").strip()
    if not item_name:
        print("Item name is required.")
        return

    category = input("Enter Category (Starter/Main Course/Beverage/Dessert): ").strip()
    try:
        price = Decimal(input("Enter Item Price: "))
        if price < 0:
            print("Price cannot be negative.")
            return
    except Exception:
        print("Please enter a valid numeric price.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO menu (item_name, category, price, available)
            VALUES (%s, %s, %s, TRUE)
            RETURNING item_id
        """, (item_name, category, price))

        item_id = cur.fetchone()[0]
        conn.commit()
        print("Menu Item Added Successfully! Item ID:", item_id)

    except Exception as e:
        conn.rollback()
        print("Error Adding Menu Item:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def view_menu():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT item_id, item_name, category, price, available FROM menu ORDER BY item_id")
        records = cur.fetchall()
        print("\n--- Restaurant Food Menu ---")

        if not records:
            print("No items in menu yet.")
        else:
            for item in records:
                status = "Available" if item[4] else "Unavailable"
                print(f"ID: {item[0]} | {item[1]} ({item[2]}) | Price: {item[3]:.2f} | {status}")

    except Exception as e:
        print("Error Viewing Menu:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def update_menu_price():
    print("\n--- Update Menu Item Price ---")
    try:
        item_id = int(input("Enter Item ID: "))
        new_price = Decimal(input("Enter New Price: "))
        if new_price < 0:
            print("Price cannot be negative.")
            return
    except Exception:
        print("Please enter valid numeric values.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("UPDATE menu SET price = %s WHERE item_id = %s", (new_price, item_id))
        conn.commit()

        if cur.rowcount > 0:
            print("Menu Item Price Updated Successfully!")
        else:
            print("Item ID not found!")

    except Exception as e:
        conn.rollback()
        print("Error Updating Price:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 2. CUSTOMER REGISTRATION & ORDERS
# ==========================================
def register_customer():
    print("\n--- Register Customer ---")
    name = input("Enter Customer Name: ").strip()
    if not name:
        print("Customer name is required.")
        return

    phone = input("Enter Phone Number: ").strip()

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO customers (name, phone)
            VALUES (%s, %s)
            RETURNING customer_id
        """, (name, phone))

        customer_id = cur.fetchone()[0]
        conn.commit()
        print("Customer Registered Successfully! Customer ID:", customer_id)

    except Exception as e:
        conn.rollback()
        print("Error Registering Customer:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def place_order():
    print("\n--- Place Customer Order ---")
    try:
        customer_id = int(input("Enter Customer ID: "))
        item_id = int(input("Enter Menu Item ID: "))
        quantity = int(input("Enter Quantity: "))
        if quantity <= 0:
            print("Quantity must be at least 1.")
            return
    except ValueError:
        print("Please enter valid numeric values.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # Verify customer exists
        cur.execute("SELECT name FROM customers WHERE customer_id = %s", (customer_id,))
        customer = cur.fetchone()
        if not customer:
            print("Customer ID not found! Register the customer first.")
            return

        # Verify menu item exists and is available
        cur.execute("SELECT item_name, price, available FROM menu WHERE item_id = %s", (item_id,))
        item = cur.fetchone()
        if not item:
            print("Menu Item ID not found!")
            return
        if not item[2]:
            print(f"Sorry, '{item[0]}' is currently unavailable.")
            return

        item_name, unit_price, _ = item
        total_price = unit_price * quantity

        cur.execute("""
            INSERT INTO orders (customer_id, item_id, quantity, total_price, status)
            VALUES (%s, %s, %s, %s, 'Unpaid')
            RETURNING order_id
        """, (customer_id, item_id, quantity, total_price))

        order_id = cur.fetchone()[0]
        conn.commit()
        print("----------------------------------------")
        print("Order Placed Successfully! Order ID:", order_id)
        print(f"Customer   : {customer[0]}")
        print(f"Item       : {item_name} x {quantity}")
        print(f"Subtotal   : {total_price:.2f}")

    except Exception as e:
        conn.rollback()
        print("Error Placing Order:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def view_orders():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT o.order_id, c.name, m.item_name, o.quantity, o.total_price, o.order_date, o.status
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            JOIN menu m ON o.item_id = m.item_id
            ORDER BY o.order_id DESC
        """)
        records = cur.fetchall()
        print("\n--- Customer Orders ---")

        if not records:
            print("No orders found.")
        else:
            for o in records:
                print(f"Order ID: {o[0]} | Customer: {o[1]} | Item: {o[2]} (x{o[3]}) | Total: {o[4]:.2f} | Date: {o[5]} | Status: {o[6]}")

    except Exception as e:
        print("Error Viewing Orders:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 3. GENERATE BILLS
# ==========================================
def generate_bill():
    print("\n--- Generate Customer Bill ---")
    try:
        order_id = int(input("Enter Order ID: "))
    except ValueError:
        print("Please enter a valid numeric Order ID.")
        return

    payment_mode = input("Enter Payment Mode (Cash/UPI/Card): ").strip().capitalize()
    if not payment_mode:
        payment_mode = "Cash"

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT o.customer_id, c.name, m.item_name, o.quantity, o.total_price, o.status
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            JOIN menu m ON o.item_id = m.item_id
            WHERE o.order_id = %s
        """, (order_id,))

        order = cur.fetchone()
        if not order:
            print("Order ID not found!")
            return

        customer_id, customer_name, item_name, qty, subtotal, status = order
        if status == "Paid":
            print("Bill has already been generated and paid for this order!")
            return

        tax = (subtotal * Decimal("0.05")).quantize(Decimal("0.01"))  # 5% GST
        final_amount = subtotal + tax

        cur.execute("""
            INSERT INTO payments (order_id, customer_id, subtotal, tax, final_amount, payment_mode)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING payment_id
        """, (order_id, customer_id, subtotal, tax, final_amount, payment_mode))

        payment_id = cur.fetchone()[0]

        cur.execute("UPDATE orders SET status = 'Paid' WHERE order_id = %s", (order_id,))
        conn.commit()

        print("========================================")
        print("           RESTAURANT RECEIPT")
        print("========================================")
        print(f"Bill / Receipt ID : {payment_id}")
        print(f"Order ID          : {order_id}")
        print(f"Customer          : {customer_name}")
        print(f"Item              : {item_name} x {qty}")
        print("----------------------------------------")
        print(f"Subtotal          : {subtotal:.2f}")
        print(f"GST (5%)          : {tax:.2f}")
        print(f"Total Payable     : {final_amount:.2f}")
        print(f"Payment Mode      : {payment_mode}")
        print("========================================")

    except Exception as e:
        conn.rollback()
        print("Error Generating Bill:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 4. DAILY SALES REPORTS
# ==========================================
def daily_sales_report():
    print("\n--- Daily Sales Report ---")
    date_str = input("Enter Date (YYYY-MM-DD) or press Enter for today: ").strip()
    try:
        if date_str:
            report_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        else:
            report_date = datetime.now().date()
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.payment_id, p.order_id, c.name, p.subtotal, p.tax, p.final_amount, p.payment_mode
            FROM payments p
            JOIN customers c ON p.customer_id = c.customer_id
            WHERE p.payment_date = %s
            ORDER BY p.payment_id
        """, (report_date,))

        bills = cur.fetchall()
        print(f"\nSales Report for Date: {report_date}")
        print("========================================================================")

        if not bills:
            print("No paid bills recorded on this date.")
            return

        total_subtotal = Decimal("0.00")
        total_tax = Decimal("0.00")
        total_revenue = Decimal("0.00")

        for b in bills:
            print(f"Bill ID: {b[0]} | Order: {b[1]} | Customer: {b[2]} | Subtotal: {b[3]:.2f} | Tax: {b[4]:.2f} | Total: {b[5]:.2f} ({b[6]})")
            total_subtotal += b[3]
            total_tax += b[4]
            total_revenue += b[5]

        print("========================================================================")
        print(f"Total Paid Bills  : {len(bills)}")
        print(f"Total Food Sales  : {total_subtotal:.2f}")
        print(f"Total GST Collected: {total_tax:.2f}")
        print(f"Gross Daily Sales : {total_revenue:.2f}")

    except Exception as e:
        print("Error Generating Sales Report:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()