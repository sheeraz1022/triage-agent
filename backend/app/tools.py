"""Domain tools available to agents.

Each tool is a plain Python function taking the shared OrderSupportContext as its
first argument (which it may mutate) plus keyword arguments matching its
tool-calling schema, and returning a short string result that is fed
back to the model as the function response.
"""

from __future__ import annotations

import random
import string
from dataclasses import dataclass
from typing import Any, Callable

from .context import OrderSupportContext
from .demo_data import FAQ, ORDERS, find_faq_answer


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]
    func: Callable[..., str]


def _hydrate_from_order(ctx: OrderSupportContext, order_id: str) -> dict[str, Any] | None:
    order = ORDERS.get(order_id)
    if not order:
        return None
    ctx.order_id = order_id
    ctx.customer_name = order["customer_name"]
    ctx.order_status = order["status"]
    ctx.items = order["items"]
    ctx.shipping_address = order["shipping_address"]
    ctx.payment_last4 = order["payment_last4"]
    if order.get("tracking_number"):
        ctx.tracking_number = order["tracking_number"]
        ctx.carrier = order["carrier"]
    if order.get("estimated_delivery"):
        ctx.estimated_delivery = order["estimated_delivery"]
    return order


def get_order_summary(ctx: OrderSupportContext, order_id: str) -> str:
    order = _hydrate_from_order(ctx, order_id)
    if not order:
        return f"No order found with id {order_id}."
    return (
        f"Order {order_id} for {order['customer_name']}: status={order['status']}, "
        f"items={order['items']}, total={order['amount']}."
    )


def get_order_status(ctx: OrderSupportContext, order_id: str) -> str:
    order = _hydrate_from_order(ctx, order_id)
    if not order:
        return f"No order found with id {order_id}."
    return f"Order {order_id} is currently: {order['status']}."


def track_shipment(ctx: OrderSupportContext, order_id: str) -> str:
    order = _hydrate_from_order(ctx, order_id)
    if not order:
        return f"No order found with id {order_id}."
    if not order.get("tracking_number"):
        return f"Order {order_id} has not shipped yet, so there is no tracking number."
    return (
        f"Order {order_id} is being shipped via {order['carrier']}, tracking number "
        f"{order['tracking_number']}, estimated delivery {order['estimated_delivery']}."
    )


def update_shipping_address(ctx: OrderSupportContext, order_id: str, new_address: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    if order["status"] not in ("Processing",):
        return (
            f"Order {order_id} has already shipped ({order['status']}), so the shipping address "
            "can no longer be changed."
        )
    order["shipping_address"] = new_address
    ctx.order_id = order_id
    ctx.shipping_address = new_address
    return f"Shipping address for order {order_id} updated to: {new_address}."


def expedite_shipping(ctx: OrderSupportContext, order_id: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    if order["status"] not in ("Processing",):
        return f"Order {order_id} has already shipped ({order['status']}), so it can't be expedited."
    order["estimated_delivery"] = "2026-07-22"
    ctx.order_id = order_id
    ctx.order_status = order["status"]
    ctx.estimated_delivery = order["estimated_delivery"]
    return f"Order {order_id} upgraded to expedited shipping. New estimated delivery: 2026-07-22."


def cancel_order(ctx: OrderSupportContext, order_id: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    if order["status"] in ("Delivered", "Cancelled"):
        return f"Order {order_id} cannot be cancelled because it is already {order['status']}."
    order["status"] = "Cancelled"
    ctx.order_id = order_id
    ctx.order_status = "Cancelled"
    return f"Order {order_id} has been cancelled."


def initiate_return(ctx: OrderSupportContext, order_id: str, item: str, reason: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    return_id = "RET-" + "".join(random.choices(string.digits, k=5))
    ctx.order_id = order_id
    ctx.return_id = return_id
    ctx.return_status = "Requested"
    return (
        f"Return {return_id} initiated for '{item}' from order {order_id} (reason: {reason}). "
        "A prepaid shipping label has been emailed to the customer."
    )


def check_return_status(ctx: OrderSupportContext, return_id: str) -> str:
    ctx.return_id = return_id
    status = ctx.return_status or "Requested"
    ctx.return_status = status
    return f"Return {return_id} status: {status}."


def issue_refund(ctx: OrderSupportContext, order_id: str, amount: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    case_id = "CASE-" + "".join(random.choices(string.digits, k=5))
    ctx.order_id = order_id
    ctx.refund_amount = amount
    ctx.case_id = case_id
    return (
        f"Refund of {amount} issued for order {order_id} (case {case_id}). It will appear on the "
        "original payment method within 5-10 business days."
    )


def retry_payment(ctx: OrderSupportContext, order_id: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    if order["status"] != "Payment Failed":
        return f"Order {order_id} does not have a failed payment (status: {order['status']})."
    order["status"] = "Processing"
    ctx.order_id = order_id
    ctx.order_status = "Processing"
    return f"Payment for order {order_id} was retried successfully. Order status is now Processing."


def apply_promo_code(ctx: OrderSupportContext, order_id: str, code: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    ctx.order_id = order_id
    ctx.promo_code = code
    return f"Promo code '{code}' applied to order {order_id}."


def request_invoice(ctx: OrderSupportContext, order_id: str) -> str:
    order = ORDERS.get(order_id)
    if not order:
        return f"No order found with id {order_id}."
    ctx.order_id = order_id
    return f"Invoice for order {order_id} (total {order['amount']}) has been emailed to the customer."


def faq_lookup_tool(ctx: OrderSupportContext, topic: str) -> str:
    return find_faq_answer(topic)


TOOLS: dict[str, ToolSpec] = {
    "get_order_summary": ToolSpec(
        name="get_order_summary",
        description="Look up a customer's order by order id and hydrate the conversation context with its details.",
        parameters={
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."}},
            "required": ["order_id"],
        },
        func=get_order_summary,
    ),
    "get_order_status": ToolSpec(
        name="get_order_status",
        description="Get the current status of an order (e.g. Processing, In Transit, Delivered).",
        parameters={
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."}},
            "required": ["order_id"],
        },
        func=get_order_status,
    ),
    "track_shipment": ToolSpec(
        name="track_shipment",
        description="Get tracking number, carrier, and estimated delivery date for a shipped order.",
        parameters={
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."}},
            "required": ["order_id"],
        },
        func=track_shipment,
    ),
    "update_shipping_address": ToolSpec(
        name="update_shipping_address",
        description="Update the shipping address for an order that has not shipped yet.",
        parameters={
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."},
                "new_address": {"type": "string", "description": "The new shipping address."},
            },
            "required": ["order_id", "new_address"],
        },
        func=update_shipping_address,
    ),
    "expedite_shipping": ToolSpec(
        name="expedite_shipping",
        description="Upgrade an unshipped order to expedited shipping.",
        parameters={
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."}},
            "required": ["order_id"],
        },
        func=expedite_shipping,
    ),
    "cancel_order": ToolSpec(
        name="cancel_order",
        description="Cancel an order that has not been delivered yet.",
        parameters={
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."}},
            "required": ["order_id"],
        },
        func=cancel_order,
    ),
    "initiate_return": ToolSpec(
        name="initiate_return",
        description="Start a return for an item in an order.",
        parameters={
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."},
                "item": {"type": "string", "description": "The item being returned."},
                "reason": {"type": "string", "description": "Reason for the return."},
            },
            "required": ["order_id", "item", "reason"],
        },
        func=initiate_return,
    ),
    "check_return_status": ToolSpec(
        name="check_return_status",
        description="Check the status of an existing return by its return id.",
        parameters={
            "type": "object",
            "properties": {"return_id": {"type": "string", "description": "The return id, e.g. RET-12345."}},
            "required": ["return_id"],
        },
        func=check_return_status,
    ),
    "issue_refund": ToolSpec(
        name="issue_refund",
        description="Issue a refund for an order to the original payment method.",
        parameters={
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."},
                "amount": {"type": "string", "description": "The refund amount, e.g. '$68.50'."},
            },
            "required": ["order_id", "amount"],
        },
        func=issue_refund,
    ),
    "retry_payment": ToolSpec(
        name="retry_payment",
        description="Retry a failed payment for an order.",
        parameters={
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."}},
            "required": ["order_id"],
        },
        func=retry_payment,
    ),
    "apply_promo_code": ToolSpec(
        name="apply_promo_code",
        description="Apply a promo code to an order before it ships.",
        parameters={
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."},
                "code": {"type": "string", "description": "The promo code."},
            },
            "required": ["order_id", "code"],
        },
        func=apply_promo_code,
    ),
    "request_invoice": ToolSpec(
        name="request_invoice",
        description="Email an invoice for an order to the customer.",
        parameters={
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "The order id, e.g. ORD-1001."}},
            "required": ["order_id"],
        },
        func=request_invoice,
    ),
    "faq_lookup_tool": ToolSpec(
        name="faq_lookup_tool",
        description=(
            "Look up the answer to a policy question. Topics include: "
            + ", ".join(FAQ.keys())
        ),
        parameters={
            "type": "object",
            "properties": {"topic": {"type": "string", "description": "The policy topic being asked about."}},
            "required": ["topic"],
        },
        func=faq_lookup_tool,
    ),
}
