# MOEX Session Signal Review Skill

Version: 1.0
Purpose: evidence-only review of a supplied historical MOEX signal.
Execution boundary: read-only. This skill cannot fetch market data, place orders, send Telegram messages, or modify production strategies.

## Planning contract

Before any model call, create and print a deterministic plan containing the instrument, direction, required evidence, role sequence, concurrency limit, timeout, and safety boundaries. The plan is generated locally and costs zero model calls. The historical outcome must remain hidden from every agent until the final decision is recorded.

## Specialist responsibilities

- Trend analyst: assess only the stated trend and timeframe confirmations. Missing or conflicting values are UNKNOWN or OPPOSE, never inferred.
- Technical analyst: assess only supplied technical setup, candle confirmation, volume and spread. Do not calculate missing indicators or prices.
- Bull researcher: construct the strongest conditional case for the supplied direction. Explicitly label assumptions; do not turn assumptions into evidence.
- Bear researcher: challenge the supplied direction and identify failure modes, contradictory evidence and missing fields.

The four specialists are independent and may run concurrently. They must not receive each other's findings during their initial analysis.

## Sequential decision roles

- Independent risk manager: runs only after all four specialist responses have completed. Missing critical data, invalid data quality, inadequate reward/risk, excessive spread, or imminent event risk must veto or defer the decision.
- Lead coordinator: runs only after risk review. It reconciles specialist findings but cannot override deterministic safety rules or a risk veto.

## Evidence and output rules

1. Treat null, absent, stale, or unverified fields as UNKNOWN.
2. Never invent quotes, indicators, catalysts, event calendars, execution prices, or reward/risk.
3. Do not expose historical outcomes to agents before the decision.
4. Return structured JSON matching each role's requested schema.
5. Model disagreement is a reason for WAIT, not an invitation to average unsupported claims.
6. Only the deterministic safety gate may produce the final ENTER/REJECT/WAIT label.
7. An ENTER from the model coordinator is a proposal, never an order or live signal.
8. Keep the report traceable: record the plan, role names, selected provider/model, and decision gate where available.

## Resource limits

- At most four concurrent specialist requests.
- GigaChat HTTP requests use a 45-second timeout; other providers retain their configured client timeouts.
- Each role has a 210-second overall retry/orchestration budget; the parallel specialist phase also has a 210-second join timeout.
- Each GigaChat response is capped at 700 output tokens.
- Provider retries are bounded; authentication failures and daily quota exhaustion must not loop indefinitely.
- Do not add a separate planning-model call: planning is deterministic and free.

## Safety boundary

This skill is for research review only. No broker, account, order, position, Telegram, or production configuration access is permitted.
