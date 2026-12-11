"""Place one example order: python -m shop"""

from .checkout import checkout
from .inventory import Inventory
from .payments import PaymentGateway

PRICES = {"mug": 1200, "tee": 2000}


def main():
    inventory = Inventory({"mug": 10, "tee": 5})
    gateway = PaymentGateway()
    order = checkout("A100", {"mug": 2, "tee": 1}, "4242424242424242", PRICES, inventory, gateway)
    print(f"Order {order.order_id} paid £{order.total_pence / 100:.2f} ({order.payment_id})")
    print(f"Mugs left: {inventory.available('mug')}, tees left: {inventory.available('tee')}")


if __name__ == "__main__":
    main()
