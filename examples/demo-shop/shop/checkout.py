"""Turn a basket into a paid order."""

import logging
import time
from dataclasses import dataclass

log = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 0.2


@dataclass
class Order:
    order_id: str
    items: dict
    total_pence: int
    payment_id: str


def basket_total(items, prices):
    return sum(prices[sku] * quantity for sku, quantity in items.items())


def charge_with_retry(gateway, card, amount_pence, description):
    """Charge the card, trying again if the provider is slow to answer."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return gateway.charge(card, amount_pence, description)
        except TimeoutError:
            log.warning("Payment timed out (attempt %s of %s)", attempt, MAX_ATTEMPTS)
            if attempt == MAX_ATTEMPTS:
                raise
            time.sleep(RETRY_DELAY_SECONDS)


def checkout(order_id, items, card, prices, inventory, gateway):
    """Reserve the stock, take payment and return the order."""
    if not items:
        raise ValueError("The basket is empty.")

    for sku, quantity in items.items():
        inventory.reserve(sku, quantity)

    total = basket_total(items, prices)
    payment_id = charge_with_retry(gateway, card, total, f"Order {order_id}")
    log.info("Order %s paid: %s pence", order_id, total)
    return Order(order_id, dict(items), total, payment_id)
