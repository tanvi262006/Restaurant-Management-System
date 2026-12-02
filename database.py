import psycopg2

def get_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="restaurant_db",
            user="postgres",
            password="Tanvi2005",  # Replace with your actual PostgreSQL password
            port="5432"
        )
        return conn
    except psycopg2.Error as e:
        print("Database Connection Error:", e)
        return None

def create_tables():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # 1. Food Menu Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS menu (
                item_id SERIAL PRIMARY KEY,
                item_name VARCHAR(100) NOT NULL,
                category VARCHAR(50),
                price NUMERIC(10, 2) NOT NULL,
                available BOOLEAN DEFAULT TRUE
            )
        """)

        # 2. Customers Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(20)
            )
        """)

        # 3. Customer Orders Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id SERIAL PRIMARY KEY,
                customer_id INT REFERENCES customers(customer_id) ON DELETE CASCADE,
                item_id INT REFERENCES menu(item_id) ON DELETE CASCADE,
                quantity INT NOT NULL,
                total_price NUMERIC(10, 2) NOT NULL,
                order_date DATE DEFAULT CURRENT_DATE,
                status VARCHAR(20) DEFAULT 'Unpaid'
            )
        """)

        # 4. Payments Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id SERIAL PRIMARY KEY,
                order_id INT REFERENCES orders(order_id) ON DELETE CASCADE,
                customer_id INT REFERENCES customers(customer_id) ON DELETE CASCADE,
                subtotal NUMERIC(10, 2) NOT NULL,
                tax NUMERIC(10, 2) NOT NULL,
                final_amount NUMERIC(10, 2) NOT NULL,
                payment_mode VARCHAR(30),
                payment_date DATE DEFAULT CURRENT_DATE
            )
        """)

        conn.commit()
        print("All restaurant tables are ready.")

    except psycopg2.Error as e:
        conn.rollback()
        print("Table Creation Error:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()