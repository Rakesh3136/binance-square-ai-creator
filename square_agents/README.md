# Binance Square AI Agent Network

This folder defines the first controlled-autonomy foundation for the Binance Square
network. It is deliberately separate from the existing creator pipeline modules,
which remain the canonical publishing path until end-to-end integration is proven.

## First milestone

- Versioned role/skill registry for orchestration, research, market analysis,
  signal analysis, trade risk, editorial, creator engagement, community and learning.
- Default-deny action policy for reads, drafts, public Square actions and spot orders.
- Public posts, replies, polls, comments and spot orders require owner approval.
- Withdrawals, transfers, account-security changes, key creation, margin/futures
  actions and fake/spam engagement are always denied.
- Live trading is disabled by default. Demo/testnet is the initial trading target.
- Existing src/nic_control_gate.py remains the required one-time exact-payload
  authorization primitive for every external executor.

## Current truth

The registry entries are role contracts only (contract_only); they are not claims
that every agent, skill or API integration is already executable. This milestone
does not add a trading executor, social reply/poll API, or live account access.
Those integrations must be implemented only against documented, authorized
interfaces and covered by integration tests.

## Local checks

    python -m py_compile src/binance_square_controlled_policy.py
    python -m pytest -q tests/test_binance_square_controlled_policy.py tests/test_nic_control_gate.py

See docs/BINANCE_SQUARE_AGENT_NETWORK_ROADMAP.md.
