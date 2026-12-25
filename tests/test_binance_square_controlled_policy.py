import pytest

from src.binance_square_controlled_policy import evaluate_action


@pytest.mark.parametrize("action", ["search_context", "read_public_market_data", "read_public_square_content"])
def test_read_only_actions_are_allowed(action):
    assert evaluate_action(action)["status"] == "allow"


@pytest.mark.parametrize("action", ["draft_article", "draft_reply", "draft_poll", "draft_debate_response", "draft_trade_signal"])
def test_drafts_are_allowed_without_external_side_effects(action):
    assert evaluate_action(action)["status"] == "allow"


@pytest.mark.parametrize("action", ["publish_post", "publish_reply", "publish_poll", "publish_comment"])
def test_public_square_actions_require_owner_approval(action):
    result = evaluate_action(action)
    assert result["status"] == "require_approval"
    assert result["requires_approval"] is True


def test_exact_approval_is_required_for_spot_order():
    assert evaluate_action("place_spot_order", environment="testnet")["status"] == "require_approval"
    assert evaluate_action("place_spot_order", environment="testnet", approved=True)["status"] == "allow"


def test_live_trading_is_disabled_by_default():
    result = evaluate_action("place_spot_order", environment="production", approved=True)
    assert result["status"] == "deny"
    assert result["reason"] == "live_trading_disabled"


def test_live_trading_requires_both_owner_enablement_and_exact_approval():
    assert evaluate_action("place_spot_order", environment="production", live_trading_enabled=True)["status"] == "require_approval"
    assert evaluate_action("place_spot_order", environment="production", live_trading_enabled=True, approved=True)["status"] == "allow"


@pytest.mark.parametrize("action", [
    "withdraw", "transfer", "change_security_settings", "create_api_key",
    "enable_margin", "place_margin_order", "place_futures_order",
    "fake_engagement", "spam_engagement", "impersonate_creator",
])
def test_sensitive_or_abusive_actions_are_always_denied(action):
    assert evaluate_action(action, approved=True)["status"] == "deny"


def test_emergency_stop_blocks_external_actions_but_not_research_or_drafts():
    assert evaluate_action("publish_post", emergency_stop=True, approved=True)["status"] == "deny"
    assert evaluate_action("place_spot_order", emergency_stop=True, approved=True)["status"] == "deny"
    assert evaluate_action("search_context", emergency_stop=True)["status"] == "allow"
    assert evaluate_action("draft_reply", emergency_stop=True)["status"] == "allow"


def test_unknown_action_fails_closed():
    assert evaluate_action("browser_click_publish", approved=True)["status"] == "deny"


def test_invalid_environment_fails_closed_for_trading():
    assert evaluate_action("place_spot_order", environment="staging", approved=True)["status"] == "deny"
