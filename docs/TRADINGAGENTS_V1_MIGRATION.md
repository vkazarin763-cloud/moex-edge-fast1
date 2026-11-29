# TradingAgents 1.x migration assessment for MOEX signal review

Date: 2026-11-29
Status: assessment only; no runtime migration or production changes.

## Decision

Target upstream release: TradingAgents v1.0.1 (tag `v1.0.1`, published 2026-11-25).

Do not change the existing Python dependency from `v0.7.1` to `v1.0.1` in place. Upstream 1.0.1 is a TypeScript/Bun CLI application (`package.json`, Node >=22, Bun build/runtime), not the prior Python package. The current MOEX integration imports `tradingagents.llm_clients.factory.create_llm_client`; that Python import is not a compatible upgrade path.

## Current MOEX review integration

Branch: `experiment/tradingagents-groq-evaluation`.

Existing script: `scripts/tradingagents_public_signal_review.py`.
- Python integration pinned to upstream TradingAgents v0.7.1 by the workflow.
- Uses `create_llm_client` for Groq/OpenRouter and a custom GigaChat OpenAI-compatible client.
- Four independent specialists (Trend, Technical, Bull, Bear) run concurrently; Risk and Coordinator run sequentially.
- Current dataset is a historical public-signal sample file, not the user's live/manual signal inbox.
- A manual signal mode exists through environment variables, but it still depends on the preloaded dataset file and its checkpointing scheme.
- The script explicitly does not fetch live market data or connect to a broker.
- Workflow currently includes smoke-test jobs; do not dispatch those for this migration.

## What upstream 1.0.1 changes

- Runtime and package model: TypeScript, Node >=22 and Bun; CLI installed via npm or official installer.
- Built-in specialist agents: Equity Research, Macro Strategy, Quant Research, Risk Analysis.
- Custom agents and skills are Markdown files.
- Supports hosted providers and an OpenAI-compatible server.
- Upstream states that it researches and answers; it does not place trades.
- Data services for market data, fundamentals, filings and news are associated with Tauric API access; do not assume MOEX/Finam data coverage.

## MOEX-specific design to preserve

1. User supplies every signal; no autonomous search across 44 MOEX constituents.
2. Review LONG and SHORT exactly as supplied.
3. No invented quote, entry, stop, target, indicators, H1 confirmation, volume, spread or event risk.
4. Unknown critical evidence must result in WAIT, not an inferred value.
5. Risk has a hard veto; Coordinator cannot override deterministic safety gates.
6. No broker, account, order, Finam executor, Telegram execution, or production workflow access.
7. Keep Groq and GigaChat as preferred free providers; do not require Tauric paid data/API access.
8. Keep the existing Python review path intact until a replacement is proven.

## Migration plan

Phase A — compatibility design (this branch):
- Inspect upstream 1.0.1 CLI, custom-agent and skill interfaces.
- Verify Groq OpenAI-compatible endpoint support and GigaChat authentication/compatibility independently.
- Determine whether 1.0.1 can accept a fully supplied signal payload without fetching unsupported market data.
- Define a thin adapter that invokes the CLI as a subprocess, normalizes structured output, applies deterministic safety gates, and falls back between free providers.
- Ensure no secret is written to repository files or logs.

Phase B — isolated implementation:
- Add custom MOEX agents/skills: Trend, Technical, Bull, Bear, Risk, Coordinator, and optional Data Quality / Volume / Levels / Volatility / Performance roles.
- Add a direct manual-signal input format; remove dependence on the public historical sample queue for user submissions.
- Preserve no-broker boundary and existing v0.7.1 path as rollback.
- Pin exact upstream release and runtime versions.

Phase C — acceptance:
- Static and interface checks only first; do not spend model tokens on synthetic team runs unless explicitly requested.
- Then one user-provided signal, with the user's approval of the signal itself, using current supplied evidence only.
- Compare output format and safety behavior against the existing reviewer.
- Do not merge to main or enable any production workflow automatically.

## Important compatibility risks

- A direct `pip install ...@v1.0.1` is invalid because v1.0.1 is no longer the old Python distribution.
- v1.0.1's custom OpenAI-compatible provider config exposes one server endpoint at a time; provider failover may need a small external adapter.
- GigaChat's OAuth and model selection currently live in the existing Python wrapper; preserve or deliberately replace them, not silently discard them.
- The upstream built-in research/data tools are not proof of MOEX market-data correctness. MOEX/Finam evidence must be explicitly supplied or integrated and validated.

## Safety

This branch is isolated from `main`. No source code, secrets, live-trading settings, broker workflows, or production configuration were changed by this assessment.
