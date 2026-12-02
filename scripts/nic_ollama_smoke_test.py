"""Smoke-test NIC's real chat path against a locally running Ollama model.

Run with NIC_CHAT_PROVIDER=ollama and NIC_CHAT_MODEL set, or rely on the
local-only defaults. This never calls a hosted model provider.
"""
from __future__ import annotations

import os
import sys

os.environ["NIC_CHAT_PROVIDER"] = "ollama"
os.environ.setdefault("NIC_CHAT_MODEL", "qwen3:8b")

from src.nic_assistant_chat import advisor_reply


def main() -> int:
    try:
        reply = advisor_reply(
            "Reply with exactly: NIC LOCAL INFERENCE OK",
            max_tool_calls=0,
        )
    except Exception as exc:
        print(f"NIC local inference FAILED: {exc}", file=sys.stderr)
        return 1
    if not isinstance(reply, str) or not reply.strip():
        print("NIC local inference FAILED: empty response", file=sys.stderr)
        return 1
    print("NIC local inference SUCCEEDED")
    print(f"Model: {os.environ['NIC_CHAT_MODEL']}")
    print(f"Reply: {reply.strip()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
