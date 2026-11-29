# TradingAgents / Groq evaluation (isolated experiment)

Status: reconnaissance only. No production code, signal scanner, virtual portfolio, broker executor, Telegram workflow, or scheduled workflow is changed.

## Repository isolation

- Evaluation branch: `experiment/tradingagents-groq-evaluation`
- Base: `main`
- Upstream project: https://github.com/TauricResearch/TradingAgents
- License shown by upstream: Apache-2.0.

## Important upstream version finding

The upstream project has materially changed at v1.0.0 (2026-11-24). The current main branch is now described as **TradingAgents: Towards Agentic Finance Research**. It provides a main research agent plus specialist Equity Research, Macro Strategy, Quant Research and Risk Analysis agents. It can add custom agents/skills as Markdown files, and its README explicitly says it researches and answers; it does not place trades.

This current v1.x product is not the same interface/architecture as the earlier Python LangGraph trading-decision framework. Do not blindly install the latest main release expecting the older `TradingAgentsGraph.propagate()` workflow.

## Groq compatibility: what is verified and what is not

- Existing MOEX EDGE repository already has a working Groq integration in `research_agent/agent_discovery.py`, using `GROQ_API_KEY` and the Groq OpenAI-compatible Chat Completions endpoint. This evaluation must reuse the existing Actions secret; never create or print a replacement key.
- Upstream's current v1.x `docs/models.md` provider table does **not** list Groq as a named provider.
- Current upstream documentation does support a generic OpenAI-compatible provider, with configurable base URL and model key. Groq exposes an OpenAI-compatible endpoint, so a compatibility experiment may be possible, but it has not yet been verified end-to-end against the current v1.x CLI.
- An upstream env example contains a `GROQ_API_KEY` line, but that alone is not sufficient proof that the current v1.x provider registry supports Groq natively. Treat the docs/models provider table and an actual smoke test as authoritative.
- The official upstream v0.7.1 tag still contains the original Python/LangGraph multi-agent trading framework. Its README explicitly lists `groq` as a supported `llm_provider`, documents `GROQ_API_KEY`, and exposes the Python `TradingAgentsGraph.propagate()` interface. This is the stronger match for the requested decision committee. Pin v0.7.1 for the first Groq test rather than using current v1.0.1.

## Fit for the user's objective

Target function is a signal decision committee: independently assess an already-formed LONG/SHORT candidate, debate it, and return a structured `ACCEPT`, `REJECT`, or `WAIT` decision with reasons.

The current upstream v1.x default agents are research specialists, not a prebuilt trade execution/approval committee. Custom Markdown agents/skills could make it useful as an analyst team, but a deterministic decision contract and a separate integration adapter would still be needed. No broker execution should ever be part of this evaluation.

## Preferred target and safe next experiment

Preferred target: upstream tag `v0.7.1` (original Python/LangGraph trading-decision framework), not current `main` / v1.0.1.

1. Keep this branch isolated from `main`.
2. Pin upstream tag `v0.7.1`; do not install moving `main` in a repeatable test.
3. Use the existing GitHub Actions secret `GROQ_API_KEY` without changing its value or name. The v0.7.1 README documents native `llm_provider=groq` support and the `GROQ_API_KEY` environment variable.
4. First perform a tiny provider smoke test; then a bounded single-ticker historical analysis with minimal analyst/debate/risk rounds. This is a framework integration test, not a MOEX signal test.
5. Verify that analyst, bull/bear researcher, trader, risk and portfolio-manager stages actually execute and produce a final decision. Capture sanitized logs and usage/error metadata; never print secrets.
6. If the framework run succeeds, add a separate synthetic-signal decision-committee test with expected `ACCEPT`, `REJECT` and `WAIT` outcomes. No live signals, orders, account/portfolio data or Telegram delivery.
7. Only then decide whether v0.7.1 is a suitable base for a dedicated MOEX signal adapter.

## Safety boundary

- No live or virtual trade is opened by this evaluation.
- No Finam account/order endpoints are called.
- No production secrets are copied, renamed, or printed.
- No existing workflow is edited or enabled.
- No changes are merged to `main`.
