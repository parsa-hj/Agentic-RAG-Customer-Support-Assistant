from typing import Any, Callable, Dict

from .mock_data import MOCK_ORDER_DB


def get_order_status(order_id: str) -> Dict[str, str]:
    order = MOCK_ORDER_DB.get(order_id)
    if not order:
        return {
            "status": "unknown",
            "location": "not found",
            "eta": "unavailable",
        }

    return {
        "status": order["status"],
        "location": order["location"],
        "eta": order["eta"],
    }


def get_shipping_updates(order_id: str) -> str:
    order = MOCK_ORDER_DB.get(order_id)
    if not order:
        return "shipping details unavailable for this order"
    return order["shipping_updates"]


def get_order_total(order_id: str) -> str:
    order = MOCK_ORDER_DB.get(order_id)
    if not order:
        return "unavailable"
    return order["total"]


TOOL_REGISTRY: Dict[str, Callable[..., Any]] = {
    "get_order_status": get_order_status,
    "get_shipping_updates": get_shipping_updates,
    "get_order_total": get_order_total,
}


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get the latest order status, current location, and ETA for an order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID, for example 123",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_shipping_updates",
            "description": "Get delay-related shipping updates for an order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID, for example 123",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_total",
            "description": "Get the total amount paid for an order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID, for example 123",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
]
