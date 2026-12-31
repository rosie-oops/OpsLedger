from datetime import date
from database import get_connection


def check_eligibility(order_id: int):
    conn = get_connection()

    try:
        order = conn.execute("""
            SELECT orders.*, accounts.tier, accounts.region
            FROM orders
            JOIN accounts ON orders.account_id = accounts.id
            WHERE orders.id = ?
        """, (order_id,)).fetchone()

        if not order:
            return {
                "eligible": False,
                "reason": "Order not found"
            }

        existing = conn.execute("""
            SELECT id FROM refunds WHERE order_id = ?
        """, (order_id,)).fetchone()

        if existing:
            return {
                "eligible": False,
                "reason": "Order already refunded"
            }

        days = (
            date.today() - date.fromisoformat(order["order_date"])
        ).days

        if days > 30:
            return {
                "eligible": False,
                "reason": "Refund window expired"
            }

        amount = order["amount_cents"]

        if order["defective"] or order["tier"] == "Enterprise":
            fee = 0
        elif days > 14:
            fee = amount * 10 // 100
        else:
            fee = 0

        return {
            "eligible": True,
            "order_id": order_id,
            "days": days,
            "original_cents": amount,
            "fee_cents": fee,
            "refund_cents": amount - fee
        }

    finally:
        conn.close()


def execute_refund(
    order_id: int,
    approved: bool,
    key: str,
    chaos_enabled: bool = False
):
    from chaos import simulate_failure, RefundTimeoutError

    if approved is not True:
        return {
            "success": False,
            "reason": "Approval required"
        }

    if not key or not key.strip():
        return {
            "success": False,
            "reason": "Idempotency key required"
        }

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        existing_key = conn.execute("""
            SELECT * FROM refunds
            WHERE idempotency_key = ?
        """, (key,)).fetchone()

        if existing_key:
            conn.rollback()

            if existing_key["order_id"] != order_id:
                return {
                    "success": False,
                    "reason": "Key belongs to another order"
                }

            return {
                "success": True,
                "amount_cents": existing_key["amount_cents"],
                "replayed": True
            }

        result = check_eligibility(order_id)

        if not result["eligible"]:
            conn.rollback()
            return result

        if chaos_enabled and order_id == 1025:

            conn.execute("""
                UPDATE shipments
                SET status = 'cancelled'
                WHERE order_id = ?
            """, (order_id,))

            simulate_failure(order_id, True)

        conn.execute("""
            INSERT INTO refunds
            (order_id, amount_cents, idempotency_key, status)
            VALUES (?, ?, ?, ?)
        """, (
            order_id,
            result["refund_cents"],
            key,
            "completed"
        ))

        conn.commit()

        return {
            "success": True,
            "amount_cents": result["refund_cents"],
            "replayed": False
        }

    except RefundTimeoutError:
        conn.rollback()

        return {
            "success": False,
            "reason": "Refund timed out",
            "shipment_restored": True,
            "escalate": True
        }

    except Exception as e:
        conn.rollback()

        return {
            "success": False,
            "reason": str(e)
        }

    finally:
        conn.close()