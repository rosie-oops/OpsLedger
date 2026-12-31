CHAOS_503_ORDER = 1024
CHAOS_TIMEOUT_ORDER = 1025


class TemporaryServiceError(Exception):
    pass


class RefundTimeoutError(Exception):
    pass


def simulate_failure(order_id, chaos_enabled=False):

    if not chaos_enabled:
        return

    if order_id == CHAOS_503_ORDER:
        raise TemporaryServiceError(
            "503: Service temporarily unavailable"
        )

    if order_id == CHAOS_TIMEOUT_ORDER:
        raise RefundTimeoutError(
            "Refund timed out after shipment cancellation"
        )