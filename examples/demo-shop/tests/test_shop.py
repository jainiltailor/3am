import unittest

from shop.checkout import checkout
from shop.inventory import Inventory, OutOfStock
from shop.payments import PaymentDeclined, PaymentGateway

PRICES = {"mug": 1200, "tee": 2000}
CARD = "4242424242424242"


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        self.inventory = Inventory({"mug": 10, "tee": 5})
        self.gateway = PaymentGateway(declined_cards={"4000000000000002"})

    def test_order_is_paid_and_stock_reduced(self):
        order = checkout("A1", {"mug": 2, "tee": 1}, CARD, PRICES, self.inventory, self.gateway)

        self.assertEqual(order.total_pence, 4400)
        self.assertEqual(len(self.gateway.charges), 1)
        self.assertEqual(self.inventory.available("mug"), 8)
        self.assertEqual(self.inventory.available("tee"), 4)

    def test_cannot_buy_more_than_in_stock(self):
        with self.assertRaises(OutOfStock):
            checkout("A2", {"tee": 6}, CARD, PRICES, self.inventory, self.gateway)
        self.assertEqual(self.gateway.charges, [])

    def test_declined_card_is_not_charged(self):
        with self.assertRaises(PaymentDeclined):
            checkout("A3", {"mug": 1}, "4000000000000002", PRICES, self.inventory, self.gateway)
        self.assertEqual(self.gateway.charges, [])

    def test_empty_basket_is_rejected(self):
        with self.assertRaises(ValueError):
            checkout("A4", {}, CARD, PRICES, self.inventory, self.gateway)


class InventoryTests(unittest.TestCase):
    def test_release_puts_items_back(self):
        inventory = Inventory({"mug": 3})
        inventory.reserve("mug", 2)
        inventory.release("mug", 2)
        self.assertEqual(inventory.available("mug"), 3)

    def test_quantity_must_be_positive(self):
        with self.assertRaises(ValueError):
            Inventory({"mug": 3}).reserve("mug", 0)


if __name__ == "__main__":
    unittest.main()
