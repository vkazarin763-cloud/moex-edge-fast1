# External signals -> AI review -> paper trading

This subsystem is isolated from Finam executors. It does not place real orders.

1. Collects RSS articles and Telegram messages received by the existing bot.
2. Extracts only unambiguous LONG/SHORT mentions for MOEX shares.
3. Rejects old items (8h) and deduplicates messages.
4. Uses five Groq specialist roles: trend, technical, bull, bear and risk, followed by a coordinator.
5. Confirms only when trend and technical agree with the proposed direction, risk does not block and confidence is at least 0.65.
6. Opens a virtual position at the current MOEX ISS LAST price. Planned paper exits: stop 3%, target 5%; no broker orders.

Telegram notes: the user can forward source posts directly to the bot. To read channel posts automatically, add the bot to the source channel with permission to receive posts. If a webhook is configured, intake skips polling and leaves it untouched. Do not run a second poller for the same bot token.

Required secrets: GROQ_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Missing Groq credentials cause WAIT, never a virtual entry.

History is stored in data/external_signals: sources.json, state.json, inbox.jsonl, reviews.jsonl and paper_trades.json.


Virtual exits are processed from completed MOEX ISS H1 candles. If stop and target are both touched in one candle, stop is applied first. Round-trip costs are recorded as 0.26 percentage points. At most one open virtual position per ticker is allowed. Unprocessed and temporarily failed signals remain queued for later scheduled runs.
