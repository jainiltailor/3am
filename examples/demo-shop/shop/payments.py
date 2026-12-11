"""A stand-in for a card payment provider. It never contacts a real service."""

import itertools


class PaymentDeclined(Exception):
    """The card was declined."""


class PaymentGateway:
    def __init__(self, declined_cards=()):
        self.charges = []
        self._declined = set(declined_cards)
        self._ids = itertools.count(1)

    def charge(self, card, amount_pence, description):
        """Charge a card and return the payment ID."""
        if amount_pence <= 0:
            raise ValueError("Amount must be positive.")
        if card in self._declined:
            raise PaymentDeclined(f"Card ending {card[-4:]} was declined.")

        payment_id = f"pay_{next(self._ids)}"
        self.charges.append({
            "id": payment_id,
            "card": card,
            "amount_pence": amount_pence,
            "description": description,
        })
        return payment_id
