import json
import re
from typing import Any, Dict, List, Optional

import requests

from .config import settings
from .memory import ConversationMemory
from .tools import (
    TOOL_REGISTRY,
    TOOL_SCHEMAS,
    get_order_status,
    get_order_total,
    get_shipping_updates,
)


class SupportAgent:
    """Single-agent orchestration for LLM + tool calling + fallback routing."""

    def __init__(self, memory: ConversationMemory) -> None:
        self.memory = memory

    def respond(self, user_message: str) -> str:
        self.memory.add_message("user", user_message)

        messages = self._build_messages_with_context()

        try:
            first_pass = self._call_ollama_with_tool_fallback(messages=messages)
            tool_calls = self._extract_tool_calls(first_pass)

            if tool_calls:
                final_response = self._handle_tool_calls(messages, first_pass, tool_calls)
            else:
                fallback_response = self._fallback_route(user_message)
                final_response = (
                    fallback_response
                    if fallback_response
                    else first_pass.get("message", {}).get(
                        "content", "I could not generate a response right now."
                    )
                )

        except requests.RequestException:
            # If the model is unavailable, we still support core order/shipping queries.
            fallback_response = self._fallback_route(user_message)
            final_response = (
                fallback_response
                if fallback_response
                else "I could not reach the language model. Please try again shortly."
            )

        self.memory.add_message("assistant", final_response)
        return final_response

    def _call_ollama_with_tool_fallback(
        self, messages: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Some Ollama model tags (including certain llama3 tags) do not support tools.
        Try with tools first, then transparently retry without tools.
        """
        try:
            return self._call_ollama(messages=messages, tools=TOOL_SCHEMAS)
        except requests.RequestException as exc:
            if self._is_tools_not_supported_error(exc):
                return self._call_ollama(messages=messages)
            raise

    @staticmethod
    def _is_tools_not_supported_error(exc: requests.RequestException) -> bool:
        response = getattr(exc, "response", None)
        if response is None:
            return False

        try:
            payload = response.json()
        except ValueError:
            payload = {}

        error_text = str(payload.get("error", "")).lower()
        return "does not support tools" in error_text

    def _build_messages_with_context(self) -> List[Dict[str, str]]:
        system_prompt = {
            "role": "system",
            "content": (
                "You are a customer support assistant and your name is Alex. "
                "For order tracking, delays, and shipping questions, prefer calling available tools. "
                "After receiving tool results, provide a concise, friendly response."
            ),
        }
        return [system_prompt, *self.memory.get_messages()]

    def _call_ollama(
        self, messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "model": settings.ollama_model,
            "messages": messages,
            "stream": False,
        }
        if tools:
            payload["tools"] = tools

        response = requests.post(
            f"{settings.ollama_base_url}/api/chat", json=payload, timeout=45
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def _extract_tool_calls(model_response: Dict[str, Any]) -> List[Dict[str, Any]]:
        return model_response.get("message", {}).get("tool_calls", []) or []

    def _handle_tool_calls(
        self,
        prior_messages: List[Dict[str, Any]],
        first_pass: Dict[str, Any],
        tool_calls: List[Dict[str, Any]],
    ) -> str:
        follow_up_messages: List[Dict[str, Any]] = [
            *prior_messages,
            first_pass.get("message", {}),
        ]

        for call in tool_calls:
            tool_name = call.get("function", {}).get("name", "")
            args = call.get("function", {}).get("arguments", {})

            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {}

            tool_func = TOOL_REGISTRY.get(tool_name)
            if not tool_func:
                tool_result: Any = {"error": f"Unknown tool: {tool_name}"}
            else:
                try:
                    tool_result = tool_func(**args)
                except Exception as exc:  # noqa: BLE001
                    tool_result = {"error": f"Tool execution failed: {exc}"}

            follow_up_messages.append(
                {
                    "role": "tool",
                    "name": tool_name,
                    "content": json.dumps(tool_result),
                }
            )

        second_pass = self._call_ollama(messages=follow_up_messages)
        return second_pass.get("message", {}).get(
            "content", "I processed your request, but I could not format the final answer."
        )

    def _fallback_route(self, user_message: str) -> Optional[str]:
        lowered = user_message.lower()
        order_id = self._extract_order_id(user_message)
        mentions_order = "order" in lowered
        wants_cost = any(keyword in lowered for keyword in ["cost", "price", "total", "amount"])
        wants_shipping = any(
            keyword in lowered for keyword in ["delay", "shipping", "weather", "carrier"]
        )
        explicit_status_request = any(
            keyword in lowered
            for keyword in ["status", "where", "arrive", "eta", "track", "tracking"]
        )
        wants_status = explicit_status_request or (mentions_order and not wants_cost and not wants_shipping)

        if not (wants_cost or wants_shipping or wants_status):
            return None

        if not order_id:
            return "Please share your order number so I can check that for you."

        responses: List[str] = []

        if wants_status:
            status = get_order_status(order_id)
            if status.get("status") == "unknown":
                return f"I could not find order {order_id}. Please verify the order number."
            responses.append(self._format_order_status(order_id, status))

        if wants_cost:
            total = get_order_total(order_id)
            responses.append(self._format_order_total(order_id, total))

        if wants_shipping:
            update = get_shipping_updates(order_id)
            responses.append(self._format_shipping_update(order_id, update))

        return " ".join(responses)

    @staticmethod
    def _extract_order_id(user_message: str) -> Optional[str]:
        match = re.search(r"\b(\d{3,})\b", user_message)
        return match.group(1) if match else None

    @staticmethod
    def _format_order_status(order_id: str, status: Dict[str, str]) -> str:
        if status.get("status") == "unknown":
            return f"I could not find order {order_id}. Please verify the order number."

        return (
            f"Your order {order_id} is currently {status['status']} in "
            f"{status['location']} and is expected to arrive {status['eta']}."
        )

    @staticmethod
    def _format_shipping_update(order_id: str, update: str) -> str:
        return f"Shipping update for order {order_id}: {update}."

    @staticmethod
    def _format_order_total(order_id: str, total: str) -> str:
        if total == "unavailable":
            return f"I could not find pricing details for order {order_id}."
        return f"The total for order {order_id} is {total}."
