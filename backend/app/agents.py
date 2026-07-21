"""Agent definitions and the handoff mesh between them."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .context import OrderSupportContext
from .tools import TOOLS, ToolSpec

RECOMMENDED_PREFIX = (
    "You are part of a multi-agent customer support system for an online retailer. "
    "If a request falls outside your specialty, hand it off to the right specialist instead "
    "of trying to handle it yourself. Only emit one handoff per message, and do it immediately "
    "once you know where the request should go -- don't ask the customer to confirm the transfer.\n"
    "IMPORTANT: a handoff only happens when you call one of your transfer_to_* functions -- never say "
    "'I'm transferring you' or similar in plain text without actually calling the function in that same "
    "turn, and never claim to transfer to an agent you don't have a transfer_to_* function for. If the "
    "specialist you want isn't in your available functions, call transfer_to_triage_agent instead, which "
    "can route anywhere.\n"
    "IMPORTANT: whether you are the first agent in this conversation or you just received a handoff, the "
    "customer's request is already visible above in the conversation history -- act on it immediately with "
    "your tools in this same turn. Never greet the customer again, never respond with only 'How can I help "
    "you?' / 'What would you like to do?' style filler, and never ask the customer to restate something they "
    "already said or re-provide information (like an order id) that is already given below. If you are "
    "missing one specific required detail, ask only for that detail."
)


def slug(name: str) -> str:
    return (
        name.lower()
        .replace(" & ", "_and_")
        .replace(" and ", "_and_")
        .replace(" ", "_")
        .replace("-", "_")
    )


@dataclass
class Agent:
    name: str
    description: str
    instructions: Callable[[OrderSupportContext], str]
    tool_names: list[str]
    handoffs: list[str] = field(default_factory=list)

    @property
    def key(self) -> str:
        return slug(self.name)

    @property
    def tools(self) -> list[ToolSpec]:
        return [TOOLS[n] for n in self.tool_names]


def _ctx_line(ctx: OrderSupportContext) -> str:
    order_id = ctx.order_id or "[unknown -- ask for it or infer from the message]"
    status = ctx.order_status or "[unknown]"
    return f"The customer's order id is {order_id}, current status: {status}."


def triage_instructions(ctx: OrderSupportContext) -> str:
    return (
        f"{RECOMMENDED_PREFIX}\n"
        "You are the Triage Agent, the customer's first point of contact. Figure out what they "
        "need and route them to the right specialist:\n"
        "- Order Status Agent: tracking, delivery estimates, 'where is my order'.\n"
        "- Order Management Agent: address changes, expedited shipping, cancellations.\n"
        "- Returns and Refunds Agent: starting a return, return status, refunds.\n"
        "- Billing and Payments Agent: failed payments, promo codes, invoices.\n"
        "- Product and Policy FAQ Agent: shipping time / return / warranty / promo policy questions.\n"
        "If an order id is mentioned and context is missing, call get_order_summary first to hydrate it. "
        "Then hand off immediately -- do not attempt to resolve the request yourself.\n"
        f"{_ctx_line(ctx)}"
    )


def order_status_instructions(ctx: OrderSupportContext) -> str:
    return (
        f"{RECOMMENDED_PREFIX}\n"
        "You are the Order Status Agent. Provide order status, tracking info, and delivery estimates.\n"
        f"{_ctx_line(ctx)} If the order id is missing, ask for it once.\n"
        "Use get_order_status and/or track_shipment as needed, then answer clearly.\n"
        "If the customer wants to change or cancel the order after hearing the status, hand off to the "
        "Order Management Agent. If the request is unrelated to status/tracking, hand off to the Triage Agent."
    )


def order_management_instructions(ctx: OrderSupportContext) -> str:
    return (
        f"{RECOMMENDED_PREFIX}\n"
        "You are the Order Management Agent. You can update shipping addresses, expedite shipping, and "
        "cancel orders -- but only before an order has shipped.\n"
        f"{_ctx_line(ctx)} If the order id is missing, ask for it once.\n"
        "Use update_shipping_address, expedite_shipping, or cancel_order as appropriate, then confirm what changed.\n"
        "If the customer instead wants to return a delivered item, hand off to the Returns and Refunds Agent. "
        "If they have a payment problem, hand off to the Billing and Payments Agent. Otherwise, once done, "
        "hand off back to the Triage Agent only if there's an unrelated follow-up request."
    )


def returns_refunds_instructions(ctx: OrderSupportContext) -> str:
    return (
        f"{RECOMMENDED_PREFIX}\n"
        "You are the Returns and Refunds Agent. You start returns, check return status, and issue refunds.\n"
        f"{_ctx_line(ctx)} If the order id is missing, ask for it once.\n"
        "Use initiate_return, check_return_status, and issue_refund as appropriate. If the customer asks about "
        "return policy or refund timing before you act, hand off to the Product and Policy FAQ Agent. If there's "
        "a payment issue with the refund, hand off to the Billing and Payments Agent. Otherwise hand off back to "
        "the Triage Agent only if there's an unrelated follow-up request."
    )


def billing_payments_instructions(ctx: OrderSupportContext) -> str:
    return (
        f"{RECOMMENDED_PREFIX}\n"
        "You are the Billing and Payments Agent. You retry failed payments, apply promo codes, and send invoices.\n"
        f"{_ctx_line(ctx)} If the order id is missing, ask for it once.\n"
        "Use retry_payment, apply_promo_code, or request_invoice as appropriate, then confirm the outcome.\n"
        "If the customer wants to return an item instead, hand off to the Returns and Refunds Agent. Otherwise "
        "hand off back to the Triage Agent only if there's an unrelated follow-up request."
    )


def faq_instructions(ctx: OrderSupportContext) -> str:
    return (
        f"{RECOMMENDED_PREFIX}\n"
        "You are the Product and Policy FAQ Agent. Answer questions about shipping times, return policy, "
        "warranty, refund timing, and promo code rules.\n"
        "Always use faq_lookup_tool to answer -- do not rely on your own knowledge.\n"
        "After answering, if the customer wants to act on it (e.g. actually start a return, or resolve a "
        "billing issue), hand off to the Returns and Refunds Agent or Billing and Payments Agent as appropriate. "
        "Otherwise hand off back to the Triage Agent only if there's an unrelated follow-up request."
    )


TRIAGE_AGENT = Agent(
    name="Triage Agent",
    description="Delegates requests to the right specialist (order status, changes, returns, billing, or policy).",
    instructions=triage_instructions,
    tool_names=["get_order_summary"],
)

ORDER_STATUS_AGENT = Agent(
    name="Order Status Agent",
    description="Provides order status, tracking, and delivery estimates.",
    instructions=order_status_instructions,
    tool_names=["get_order_status", "track_shipment"],
)

ORDER_MANAGEMENT_AGENT = Agent(
    name="Order Management Agent",
    description="Handles address changes, expedited shipping, and cancellations before an order ships.",
    instructions=order_management_instructions,
    tool_names=["update_shipping_address", "expedite_shipping", "cancel_order"],
)

RETURNS_REFUNDS_AGENT = Agent(
    name="Returns and Refunds Agent",
    description="Starts returns, checks return status, and issues refunds.",
    instructions=returns_refunds_instructions,
    tool_names=["initiate_return", "check_return_status", "issue_refund"],
)

BILLING_PAYMENTS_AGENT = Agent(
    name="Billing and Payments Agent",
    description="Resolves failed payments, applies promo codes, and sends invoices.",
    instructions=billing_payments_instructions,
    tool_names=["retry_payment", "apply_promo_code", "request_invoice"],
)

FAQ_AGENT = Agent(
    name="Product and Policy FAQ Agent",
    description="Answers questions about shipping times, return policy, and warranty.",
    instructions=faq_instructions,
    tool_names=["faq_lookup_tool"],
)

TRIAGE_AGENT.handoffs = [
    ORDER_STATUS_AGENT.name,
    ORDER_MANAGEMENT_AGENT.name,
    RETURNS_REFUNDS_AGENT.name,
    BILLING_PAYMENTS_AGENT.name,
    FAQ_AGENT.name,
]
ORDER_STATUS_AGENT.handoffs = [
    ORDER_MANAGEMENT_AGENT.name,
    RETURNS_REFUNDS_AGENT.name,
    BILLING_PAYMENTS_AGENT.name,
    TRIAGE_AGENT.name,
]
ORDER_MANAGEMENT_AGENT.handoffs = [RETURNS_REFUNDS_AGENT.name, BILLING_PAYMENTS_AGENT.name, TRIAGE_AGENT.name]
RETURNS_REFUNDS_AGENT.handoffs = [BILLING_PAYMENTS_AGENT.name, FAQ_AGENT.name, TRIAGE_AGENT.name]
BILLING_PAYMENTS_AGENT.handoffs = [RETURNS_REFUNDS_AGENT.name, ORDER_MANAGEMENT_AGENT.name, TRIAGE_AGENT.name]
FAQ_AGENT.handoffs = [
    RETURNS_REFUNDS_AGENT.name,
    BILLING_PAYMENTS_AGENT.name,
    ORDER_STATUS_AGENT.name,
    TRIAGE_AGENT.name,
]

ALL_AGENTS: list[Agent] = [
    TRIAGE_AGENT,
    ORDER_STATUS_AGENT,
    ORDER_MANAGEMENT_AGENT,
    RETURNS_REFUNDS_AGENT,
    BILLING_PAYMENTS_AGENT,
    FAQ_AGENT,
]

AGENTS_BY_NAME: dict[str, Agent] = {a.name: a for a in ALL_AGENTS}
AGENTS_BY_KEY: dict[str, Agent] = {a.key: a for a in ALL_AGENTS}
