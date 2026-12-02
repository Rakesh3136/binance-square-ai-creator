"""Local-first Ollama adapter for NIC's Responses-style chat orchestration.

Uses Ollama's OpenAI-compatible /v1/chat/completions endpoint. It never
contacts a hosted provider and never falls back to a paid API.
"""
from __future__ import annotations

import json
import os
import uuid
import urllib.error
import urllib.request
from urllib.parse import urlsplit
import ipaddress
from types import SimpleNamespace
from typing import Any


class OllamaResponses:
    """Small Responses API compatibility layer backed only by local Ollama."""

    def __init__(self, *, base_url: str | None = None, timeout: int | None = None):
        self.base_url = (base_url or os.getenv("NIC_OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1")).rstrip("/")
        parsed = urlsplit(self.base_url)
        host = parsed.hostname or ""
        try:
            is_loopback = ipaddress.ip_address(host).is_loopback
        except ValueError:
            is_loopback = host.lower() == "localhost"
        if parsed.scheme != "http" or not is_loopback or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("ollama_endpoint_must_be_local_loopback_http")
        self.timeout = timeout or int(os.getenv("NIC_OLLAMA_TIMEOUT", "180"))
        self._sessions: dict[str, list[dict[str, Any]]] = {}
        self.responses = self

    def create(self, **kwargs: Any):
        previous_id = kwargs.get("previous_response_id")
        if previous_id:
            if previous_id not in self._sessions:
                raise RuntimeError("ollama_conversation_state_missing")
            messages = self._sessions[previous_id]
        else:
            messages = []
            instructions = kwargs.get("instructions")
            if isinstance(instructions, str) and instructions.strip():
                messages.append({"role": "system", "content": instructions})
            for item in kwargs.get("input") or []:
                if not isinstance(item, dict) or item.get("role") not in {"system", "user", "assistant"}:
                    continue
                messages.append({"role": item["role"], "content": str(item.get("content", ""))})

        for item in kwargs.get("input") or []:
            if not isinstance(item, dict):
                continue
            if item.get("type") == "function_call_output":
                messages.append({
                    "role": "tool",
                    "tool_call_id": str(item.get("call_id", "")),
                    "content": str(item.get("output", "")),
                })

        payload: dict[str, Any] = {
            "model": kwargs.get("model") or os.getenv("NIC_CHAT_MODEL", "qwen3:8b"),
            "messages": messages,
            "stream": False,
            "options": {"num_predict": min(int(kwargs.get("max_output_tokens", 1200)), 4096)},
        }
        tool_defs = kwargs.get("tools") or []
        if tool_defs:
            payload["tools"] = [
                {"type": "function", "function": {
                    "name": tool["name"],
                    "description": tool.get("description", ""),
                    "parameters": tool.get("parameters", {"type": "object", "properties": {}}),
                }}
                for tool in tool_defs if tool.get("type") == "function"
            ]
            if kwargs.get("tool_choice") == "none":
                payload["tool_choice"] = "none"

        request = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise RuntimeError("local_ollama_unavailable_start_ollama_and_check_model") from exc
        choices = data.get("choices") or []
        if not choices or not isinstance(choices[0], dict):
            raise RuntimeError("local_ollama_invalid_response")
        message = choices[0].get("message") or {}
        if not isinstance(message, dict):
            raise RuntimeError("local_ollama_invalid_message")

        output = []
        tool_calls = message.get("tool_calls") or []
        if tool_calls:
            normalized_calls = []
            for call in tool_calls:
                fn = call.get("function") or {}
                call_id = str(call.get("id") or "call_" + uuid.uuid4().hex)
                name = str(fn.get("name") or "")
                arguments = fn.get("arguments", "{}")
                if not isinstance(arguments, str):
                    arguments = json.dumps(arguments)
                normalized_calls.append({
                    "id": call_id,
                    "type": "function",
                    "function": {"name": name, "arguments": arguments},
                })
                output.append(SimpleNamespace(
                    type="function_call", name=name, arguments=arguments, call_id=call_id
                ))
            messages.append({"role": "assistant", "content": message.get("content") or "", "tool_calls": normalized_calls})
        else:
            text = message.get("content")
            if not isinstance(text, str) or not text.strip():
                raise RuntimeError("local_ollama_empty_response")
            output.append(SimpleNamespace(type="message"))
            messages.append({"role": "assistant", "content": text})

        response_id = "ollama_" + uuid.uuid4().hex
        self._sessions[response_id] = messages
        text_output = message.get("content") if isinstance(message.get("content"), str) else ""
        return SimpleNamespace(id=response_id, output=output, output_text=text_output)
