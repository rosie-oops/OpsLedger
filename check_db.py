from database import get_connection

conn = get_connection()

for table in ["accounts", "orders", "shipments", "refunds"]:
    count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count}")

conn.close()