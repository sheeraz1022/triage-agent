"""Fake backing data for the demo — an in-memory "database" of orders and a small FAQ table."""

from __future__ import annotations

from typing import Any

ORDERS: dict[str, dict[str, Any]] = {
    "ORD-1001": {
        "customer_name": "Jamie Rivera",
        "status": "In Transit",
        "items": ["Wireless Noise-Cancelling Headphones"],
        "shipping_address": "482 Elm Street, Austin, TX 78701",
        "tracking_number": "1Z999AA10123456784",
        "carrier": "UPS",
        "estimated_delivery": "2026-07-23",
        "payment_last4": "4242",
        "amount": "$249.00",
    },
    "ORD-1002": {
        "customer_name": "Priya Shah",
        "status": "Delivered",
        "items": ["Stainless Steel Water Bottle", "Yoga Mat"],
        "shipping_address": "77 Harbor View Rd, Seattle, WA 98101",
        "tracking_number": "1Z999AA10123456785",
        "carrier": "FedEx",
        "estimated_delivery": "2026-07-15",
        "payment_last4": "1881",
        "amount": "$68.50",
    },
    "ORD-1003": {
        "customer_name": "Marcus Lee",
        "status": "Processing",
        "items": ["Mechanical Keyboard"],
        "shipping_address": "19 Birchwood Ln, Denver, CO 80202",
        "tracking_number": None,
        "carrier": None,
        "estimated_delivery": "2026-07-28",
        "payment_last4": "5566",
        "amount": "$139.99",
    },
    "ORD-1004": {
        "customer_name": "Ana Torres",
        "status": "Payment Failed",
        "items": ["Ceramic Cookware Set"],
        "shipping_address": "5 Sunset Blvd, Miami, FL 33101",
        "tracking_number": None,
        "carrier": None,
        "estimated_delivery": None,
        "payment_last4": "9021",
        "amount": "$189.00",
    },
}

FAQ: dict[str, str] = {
    "return policy": (
        "Items can be returned within 30 days of delivery for a full refund, provided they are "
        "unused and in original packaging."
    ),
    "shipping time": (
        "Standard shipping takes 5-7 business days. Expedited shipping (available before an order "
        "ships) takes 1-2 business days for an additional fee."
    ),
    "warranty": (
        "All electronics carry a 1-year manufacturer warranty covering defects. Contact support "
        "with your order ID to start a warranty claim."
    ),
    "refund timing": (
        "Refunds are issued to the original payment method and typically appear within 5-10 "
        "business days after the return is received."
    ),
    "promo codes": (
        "Promo codes can be applied any time before an order ships. Only one promo code may be "
        "used per order."
    ),
}


def find_faq_answer(topic: str) -> str:
    topic_lower = topic.lower()
    for key, answer in FAQ.items():
        if key in topic_lower or topic_lower in key:
            return answer
    # Fallback: naive keyword overlap
    for key, answer in FAQ.items():
        if any(word in topic_lower for word in key.split()):
            return answer
    return (
        "I don't have a specific policy entry for that, but general inquiries can be directed to "
        "support@shopdemo.example."
    )
