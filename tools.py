from database import get_connection
from refund_engine import check_eligibility, execute_refund
from typing import TypedDict
from chaos import simulate_failure, TemporaryServiceError
import time


class OrderLookupInput(TypedDict):
    order_id: int


class EligibilityInput(TypedDict):
    order_id: int


class RefundInput(TypedDict):
    order_id: int
    approved: bool
    key: str
    chaos_enabled: bool


def lookup_order(order_id: int, chaos_enabled: bool = False):

    for attempt in range(3):
        try:
            if order_id == 1024:
                simulate_failure(order_id, chaos_enabled)

            break

        except TemporaryServiceError:
            if attempt == 2:
                return {
                    "found": False,
                    "error": "Service unavailable after 3 attempts",
                    "escalate": True
                }

            time.sleep(0.5 * (2 ** attempt))

    conn = get_connection()

    try:
        order = conn.execute("""
            SELECT orders.*, accounts.name,
                   accounts.tier, accounts.region
            FROM orders
            JOIN accounts ON orders.account_id = accounts.id
            WHERE orders.id = ?
        """, (order_id,)).fetchone()

        if not order:
            return {
                "found": False,
                "reason": "Order not found"
            }

        return {
            "found": True,
            "order": dict(order)
        }

    finally:
        conn.close()


def check_refund_eligibility(order_id: int):
    return check_eligibility(order_id)


def process_refund(
    order_id: int,
    approved: bool,
    key: str,
    chaos_enabled: bool = False
):
    return execute_refund(
        order_id,
        approved,
        key,
        chaos_enabled
    )