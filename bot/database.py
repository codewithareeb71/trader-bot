import sqlite3

DB_PATH = "bot.db"

def init_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT,
            direction TEXT,
            price REAL,
            entry TEXT,
            expiry TEXT,
            result TEXT,
            confidence REAL
        )
        """)

        conn.commit()
        conn.close()

    except Exception as e:
        print(f"Database Init Error: {e}")

def insert_trade(symbol, direction, price, entry, expiry, result, confidence):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO trades
            (symbol, direction, price, entry, expiry, result, confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                symbol,
                direction,
                price,
                entry,
                expiry,
                result,
                confidence
            )
        )

        conn.commit()
        conn.close()

    except Exception as e:
        print(f"Database Insert Error: {e}")