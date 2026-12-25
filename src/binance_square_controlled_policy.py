"""Default-deny action policy for the Binance Square AI network.

This module classifies proposed actions. It does not execute API calls. Every
external action must also pass the repository's persistent ControlGate directly
before execution. Live trading is disabled unless explicitly enabled by the owner.
"""
from __future__ import annotations

from typing import Any

READ_ONLY_ACTIONS = frozenset({
    "search_context", "read_public_market_data",
    "read_public_square_content", "read_account_readonly",
})
DRAFT_ACTIONS = frozenset({
    "draft_article", "draft_reply", "draft_poll",
    "draft_debate_response", "draft_trade_signal",
})
APPROVAL_ACTIONS = frozenset({
    "publish_post", "publish_reply", "publish_poll", "publish_comment",
    "place_spot_order", "cancel_spot_order",
})
BLOCKED_ACTIONS = frozenset({
    "withdraw", "transfer", "change_security_settings", "create_api_key",
    "enable_margin", "place_margin_order", "place_futures_order",
    "delete_account", "fake_engagement", "spam_engagement", "impersonate_creator",
})
KNOWN_ACTIONS = READ_ONLY_ACTIONS | DRAFT_ACTIONS | APPROVAL_ACTIONS | BLOCKED_ACTIONS


def evaluate_action(
    action: str,
    *,
    mode: str = "controlled",
    emergency_stop: bool = False,
    approved: bool = False,
    environment: str = "demo",
    live_trading_enabled: bool = False,
) -> dict[str, Any]:
    """Return a deterministic allow/approval/deny decision for one action.

    approved must represent a fresh approval for the exact payload, consumed
    through ControlGate by the eventual executor. This helper is not a substitute
    for ControlGate authorization.
    """
    if not isinstance(action, str) or not action.strip():
        return _decision("deny", "action_required")
    action = action.strip().lower()
    if mode != "controlled":
        return _decision("deny", "unsupported_operating_mode")
    if action not in KNOWN_ACTIONS:
        return _decision("deny", "unknown_action")
    if action in BLOCKED_ACTIONS:
        return _decision("deny", "action_outside_authorized_scope")
    if action in READ_ONLY_ACTIONS | DRAFT_ACTIONS:
        return _decision("allow", "non_external_action")
    if emergency_stop:
        return _decision("deny", "emergency_stop_active")

    if action in {"place_spot_order", "cancel_spot_order"}:
        if environment not in {"demo", "testnet", "production"}:
            return _decision("deny", "unsupported_trading_environment")
        if environment == "production" and not live_trading_enabled:
            return _decision("deny", "live_trading_disabled")
        if environment in {"demo", "testnet"} and live_trading_enabled:
            return _decision("deny", "live_trading_flag_conflicts_with_demo_environment")

    if action in APPROVAL_ACTIONS:
        if not approved:
            return _decision("require_approval", "owner_approval_required")
        return _decision("allow", "exact_action_approval_required_at_executor")
    return _decision("deny", "no_policy_for_action")


def _decision(status: str, reason: str) -> dict[str, Any]:
    return {
        "status": status,
        "allowed": status == "allow",
        "requires_approval": status == "require_approval",
        "reason": reason,
    }
