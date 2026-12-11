"""Stock levels for the shop."""

import logging

log = logging.getLogger(__name__)


class OutOfStock(Exception):
    """There is not enough stock to fill the order."""


class Inventory:
    def __init__(self, stock):
        self._stock = dict(stock)

    def available(self, sku):
        return self._stock.get(sku, 0)

    def reserve(self, sku, quantity):
        """Take items out of stock for an order."""
        if quantity <= 0:
            raise ValueError("Quantity must be at least 1.")

        available = self.available(sku)
        if available < quantity:
            raise OutOfStock(f"Only {available} of {sku} left.")

        log.info("Reserving %s x %s", quantity, sku)
        self._stock[sku] = available - quantity

    def release(self, sku, quantity):
        """Put items back into stock."""
        self._stock[sku] = self.available(sku) + quantity
