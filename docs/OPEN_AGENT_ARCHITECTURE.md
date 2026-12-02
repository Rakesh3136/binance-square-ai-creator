# NIC open agent architecture

## Default: model-provider independent

NIC's skill layer is local, dependency-free, and provider-independent. Skills
are loaded from `skills/*/SKILL.md` only when relevant to a task. The loader
validates names and paths, caps manifest size and assembled prompt context, and
treats skill content as instructions rather than executable code.

The orchestration layer remains responsible for:
- choosing a model provider;
- selecting the minimum necessary tools;
- enforcing owner permissions and emergency stop;
- requiring approval for publication, external account actions, and production
  deployment;
- recording task outcomes and evidence.

## Anthropic compatibility

Anthropic's Claude Agent SDK for Python is MIT-licensed source code, but it is
an SDK for Claude Agent/Claude Code—not a free local Claude model. Inference
still requires eligible Claude access and may incur charges. It is therefore
documented as an optional integration, not a dependency of NIC's default
runtime. The official SDK is here:
https://github.com/anthropics/claude-agent-sdk-python

Anthropic's public skill examples are here:
https://github.com/anthropics/skills

NIC's initial skills are independently authored. The repository does not copy
Anthropic's full SDK or skill files. This avoids silently importing third-party
code or skill-specific licence obligations. If a particular upstream skill is
later vendored, preserve its exact licence and notices.

## Cost policy

- No Anthropic provider is enabled by default.
- No API key, Claude subscription, Bedrock credentials, or paid service is
  created or configured by this change.
- Installing `requirements-anthropic.txt` is optional and does not activate
  inference.
- Local models remain the preferred route for zero per-request provider fees,
  subject to compatible compute, memory, storage, and model licences.
- Paid providers must remain explicit opt-ins and must not be silently selected
  as fallbacks.

## Limits

A skill is not an autonomous agent and does not itself provide reasoning,
memory, tools, vision, or a persistent computer. NIC must combine the skill
context with its selected model and separately authorized tools.
