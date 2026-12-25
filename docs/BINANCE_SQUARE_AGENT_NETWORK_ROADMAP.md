# Binance Square AI Agent Network — Roadmap

## Mission

Build a controlled, auditable AI operator for Binance Square: research market and
creator context, develop signals, prepare articles and community contributions,
and manage approved publishing/trading workflows. GitHub Actions is the initial
short-lived execution environment; repository state and artifacts must not contain
credentials.

## Architecture boundaries

1. Square content plane: research, draft, fact-check, originality review,
   owner approval, publish, reconcile post ID and analytics.
2. Trading plane: public market data, signal hypothesis, independent risk
   review, paper/demo order plan, owner approval, and only after separate review
   an exchange order executor.
3. Community plane: discover public creator discussions and prepare contextual
   reply, poll and debate drafts. Public interactions require approval until an
   official supported API and moderation policy are verified.
4. Learning plane: record outcomes with source, timestamp, scope and confidence;
   owner-approved lessons only. Do not describe prompt/strategy updates as model
   training or consciousness.

## Permission policy

| Action | Default |
|---|---|
| Public research and market-data reads | Allowed |
| Draft article, reply, poll, debate response or signal | Allowed |
| Publish post/reply/comment/poll | Owner approval |
| Place/cancel Spot order on demo/testnet | Owner approval |
| Live Spot order | Disabled until explicitly enabled and separately approved |
| Withdraw, transfer, security changes, API-key creation | Always blocked |
| Margin/Futures execution | Out of scope / blocked |
| Fake engagement, spam or impersonation | Always blocked |

Every external executor must call the existing persistent ControlGate immediately
before the side effect, using approval bound to the exact action and payload.
The policy helper is not a replacement for that gate.

## Integration facts and limitations

- The repository already contains NIC research, content generation, a canonical
  Binance Square publisher, a specialist runtime, a dashboard and a persistent
  approval gate. Extend those systems; do not create a second publisher.
- Binance's official Square posting skill supports content publishing. Its Square
  posting key is not a trading credential and does not grant access to account
  assets or order placement.
- Spot trading uses a separate Binance Spot API credential and signed trading
  endpoints. Keep trading keys in GitHub Actions secrets or an external secret
  store, never in Git, logs, artifacts or prompts.
- Do not assume Binance Square has supported public APIs for reading all feeds,
  replying to creators, commenting, polls or debates. Verify each capability
  before implementation; do not scrape private endpoints or bypass platform
  controls.
- GitHub Actions is event/schedule driven, not an always-on agent host. Persist
  only non-secret task state and evidence artifacts; use bounded runs and explicit
  concurrency controls.

## Delivery phases

### 0 — Controlled foundation (this branch)
- Add role/skill contracts and a default-deny policy.
- Add tests for approval, emergency stop, live-trading default-off and blocked actions.
- Preserve the existing NIC publisher and ControlGate.

### 1 — Read-only intelligence
- Connect documented public market data and approved public creator/news sources.
- Add source provenance, timestamps, freshness checks and evidence confidence.
- Build signal candidates with entry thesis, invalidation, horizon and risk/reward;
  no order execution.

### 2 — Community/content workflows
- Add draft generation for articles, replies, polls and debate contributions.
- Verify official Square API coverage for each operation.
- Use one review queue and the existing publisher for supported publish actions.
- Do not auto-reply at scale, spam, impersonate creators or manufacture engagement.

### 3 — Demo trading
- Integrate Spot demo/testnet only with a dedicated least-privilege key.
- Add deterministic sizing, max notional, daily loss, open-order and duplicate
  client-order protections.
- Require exact-payload owner approval and record exchange order IDs/results.
- Add replayable tests and a manual emergency stop.

### 4 — Controlled production (separate opt-in)
- Only after demo acceptance, security review and operational monitoring.
- Live trading remains disabled by default and requires explicit owner enablement,
  exact-order approval, hard risk limits and a tested emergency stop.
- No withdrawals, transfers, margin or futures in this project scope.

## Acceptance criteria

A capability is marked operational only after it has an implementation, tests,
documented permissions, observed workflow execution and reconciled result evidence.
A skill file or registry entry alone is not proof of an operating agent.
