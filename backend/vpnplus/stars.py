"""Stars invoice request builder adapted from Remnashop v0.8.2 (MIT).

Copyright (c) 2024 snoups. See third_party/remnashop/LICENSE.
Adaptation: order-owned payload, strict integer XTR units, no network side effects.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class StarsInvoice:
    amount_units: int
    payload: str
    title: str
    description: str

    def request_body(self) -> dict:
        if type(self.amount_units) is not int or self.amount_units < 1:
            raise ValueError("Stars amount must be a positive integer")
        if not isinstance(self.payload, str) or not 1 <= len(self.payload.encode("utf-8")) <= 128:
            raise ValueError("Order invoice payload must be 1..128 UTF-8 bytes")
        if not isinstance(self.title, str) or not isinstance(self.description, str) or not self.title or not self.description:
            raise ValueError("Invoice title and description required")
        return {
            "title": self.title[:32], "description": self.description[:255],
            "payload": self.payload, "currency": "XTR",
            "prices": [{"label": "XTR", "amount": self.amount_units}],
        }
