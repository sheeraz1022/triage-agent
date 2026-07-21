from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel


class OrderSupportContext(BaseModel):
    """Shared state accumulated across a conversation as agents/tools run."""

    customer_name: Optional[str] = None
    order_id: Optional[str] = None
    order_status: Optional[str] = None
    tracking_number: Optional[str] = None
    carrier: Optional[str] = None
    estimated_delivery: Optional[str] = None
    shipping_address: Optional[str] = None
    items: Optional[list[str]] = None
    payment_last4: Optional[str] = None
    promo_code: Optional[str] = None
    refund_amount: Optional[str] = None
    return_id: Optional[str] = None
    return_status: Optional[str] = None
    case_id: Optional[str] = None


def create_initial_context() -> OrderSupportContext:
    return OrderSupportContext()


def public_context(ctx: OrderSupportContext) -> dict[str, Any]:
    """Filtered view of the context suitable for display in the UI."""
    return {k: v for k, v in ctx.model_dump().items() if v is not None}
