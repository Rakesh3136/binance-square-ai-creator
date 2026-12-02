# Binance Square AI Creator

An autonomous content system for researching crypto topics, creating original Binance Square content, publishing through approved APIs, measuring performance, and improving its strategy.

## Open agent skills

NIC now has a provider-independent, dependency-free Agent Skills loader. Skills
live in `skills/*/SKILL.md` and are discovered dynamically, so new specialist
capabilities can be added without hard-coding a fixed agent count. The initial
research, code-review, and creator-research skills are original NIC-authored
instructions.

A skill is not an agent or permission grant: the orchestrator still chooses the
model, tools, and access policy. Skills cannot grant shell, filesystem-write,
account, publishing, or deployment permissions.

See [Open Agent Architecture](docs/OPEN_AGENT_ARCHITECTURE.md).

## Optional Anthropic compatibility

The official Claude Agent SDK is MIT-licensed software, but using it for
inference still requires Claude access and may incur charges. It is documented
as an optional integration, not installed by default. NIC's default runtime
does not require Anthropic credentials or paid inference. The public upstream
projects are [Claude Agent SDK for Python](https://github.com/anthropics/claude-agent-sdk-python)
and [Anthropic Skills](https://github.com/anthropics/skills).

## Local-first chat inference

NIC chat now supports an explicit local-only Ollama provider. Set `NIC_CHAT_PROVIDER=ollama` and `NIC_CHAT_MODEL=qwen3:8b` on the machine running the chat service after installing Ollama and pulling the model. If the local runtime is unavailable, chat fails clearly; it never silently falls back to a paid hosted model. Existing OpenAI chat behavior remains the default when the provider setting is omitted. See [Local-First Chat](docs/LOCAL_FIRST_CHAT.md) for setup and resource notes.

## Live specialist research tools

Task-scoped NIC specialists can use two bounded public-data connectors:
- Binance public Spot REST ticker and recent candles for one validated USDT symbol.
- Google News RSS headline discovery for a bounded search query.

They can also read NIC's verified-evidence register and reward-pattern lab. News headlines and retrieved URLs are discovery leads, not publication-grade facts; the fact-checker must verify primary sources. Owner-reported rewards remain separate from independently verified rewards, and creator-period totals are never attributed to individual posts. No tool grants publishing, trading, arbitrary URL fetching, shell, secret, or filesystem-write access.

## Task-scoped specialist runtime

NIC chat uses one orchestrator that can create up to two temporary, model-backed
specialists for a request when delegation adds value. The available specialties
cover research, reward analysis, publication/performance auditing, creator
strategy, editorial coaching, and fact checking. Workers are created only for
the current task, receive a role-specific allowlist of bounded read-only tools,
return findings to the orchestrator, and do not respond to the user directly.

The former synthetic 300-node mesh has been retired: those nodes were generated
labels with deterministic hash weights, not 300 independent model-backed workers.
NIC now favors measurable task completion over a permanent agent count. Specialist
creation is bounded, tool access is least-privilege, and publication remains
restricted to the existing publisher and quality gates.

## Safety

- Never store API keys, secrets, passwords, seed phrases, or private keys in this repository.
- Content automation must not perform trading, withdrawals, transfers, or market manipulation.
- Verify market-sensitive claims before publication.
- Earnings are not guaranteed.
- Paid providers must remain explicit opt-ins; no silent paid fallback.

## Planned pipeline

Research → Trend Scoring → Analysis → Fact Check → Content Creation → Quality Control → Publishing → Analytics → Learning

## Current stage

Project foundation. API credentials and automation services will be added later through secure environment variables/secrets.
