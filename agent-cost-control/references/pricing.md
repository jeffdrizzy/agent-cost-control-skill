# Pricing and quotas

Prices in this file are as published in October 2026, from
Anthropic's pricing and models documentation as read and
reported by published pricing guides that cite Anthropic's
pages. They are in USD per million tokens. Prices change —
check Anthropic's pricing page before quoting a cost to anyone,
and update the cost record when a price moves.

## Anthropic API prices (October 2026)

| Model | Input / million tokens | Output / million tokens | Cache read / million tokens |
| --- | --- | --- | --- |
| Haiku 5.5, prompts up to 100,000 tokens | $0.10 | $0.50 | $0.01 |
| Haiku 5.5, prompts over 100,000 tokens | $0.50 | $2.50 | $0.05 |
| Sonnet 5.5 | $2.00 | $10.00 | $0.10 |
| Opus 5.5 | $4.00 | $20.00 | $0.20 |
| Fable 5.1 | $10.00 | $50.00 | $0.25 |
| Haiku 4.5 (legacy) | $1.00 | $5.00 | $0.10 |
| Sonnet 5 (legacy) | $2.00 | $10.00 | $0.20 |

All four current models have a 1-million-token context window.
Haiku 5.5 is the one with a price step: the $0.10 / $0.50
rates apply only to prompts up to 100,000 tokens. Above that
threshold the rate rises to $0.50 / $2.50 — still a quarter of
Sonnet, but no longer a twentieth. A long document that pushes
a Haiku prompt over 100,000 tokens costs five times what the
headline rate suggests. Check the prompt length before
assuming the cheap rate.

## The two discounts

- **Batch API: 50% off.** Batch requests cost half the
  standard rate on both input and output, on every model
  above. Batch is for work that can wait — it is not for an
  interactive session. If a task can be queued and collected
  later, batching it halves the bill.
- **Prompt caching: cache reads cost a fraction of fresh
  input.** A cached input token costs $0.01 on Haiku 5.5,
  $0.10 on Sonnet 5.5, $0.20 on Opus 5.5, and $0.25 on Fable
  5.1, against $0.10, $2, $4, and $10 for a fresh input token.
  On Sonnet, a cache read is 20x cheaper than re-sending the
  same tokens. Cache writes cost more than a fresh input
  token (for example, $2.50 for a 5-minute cache write on
  Sonnet 5.5), so caching only pays when the same context is
  read more than once. One read of a cached prompt is a loss;
  ten reads is a large win.

## Claude Code subscription plans (November 2026)

Claude Code has no price of its own — it comes with a paid
Claude plan, and it shares that plan's usage pool with the
Claude apps on web, desktop, and mobile. Free does not
include Claude Code.

| Plan | Price a month | Usage |
| --- | --- | --- |
| Pro | $20, or $17 billed yearly | Baseline; at least 5x Free per 5-hour session |
| Max | $100, monthly only | 5x Pro usage per 5 hours and per week |
| Ultra | $200, monthly only | 10x Pro weekly usage; no 5-hour limit for verified accounts |

Anthropic renamed Max 5x to Max and Max 20x to Ultra on
October 30, 2026, with no price change. Older guides still
say Max 5x and Max 20x; they mean Max and Ultra.

Max and Ultra include $100 and $200 a month of Claude
Platform API credits respectively. Those credits work through
the Claude Console at standard API rates and cannot be spent
inside Claude Code or the Claude apps — they are a separate
pool, not extra coding usage.

## The two limits on a subscription

Every paid plan runs on the same two-layer system, and
Anthropic publishes no message or token counts for either
layer — run `/usage` in Claude Code to see where you stand:

- **The 5-hour limit.** A rolling window that starts with
  the first message and resets in full five hours later. It
  applies on Pro and Max. Ultra has no 5-hour limit once
  Anthropic verifies the account.
- **The weekly limit.** A cap on active compute hours that
  resets at a fixed day and time shown in Settings > Usage.
  It applies on every paid plan. Fable has its own weekly
  limit on Max and Ultra, up to half of the overall limit;
  on Pro, Fable runs on usage credits only.

Because the pool is shared, a long chat in the Claude app
and a long Claude Code session draw from the same limits.
Prompt-count estimates for these limits (for example,
"10–45 prompts per 5-hour window on Pro") circulate in
third-party guides, but they are estimates from outside
measurement, not Anthropic numbers — do not put them in a
budget as if they were published limits.

## How to price a task

Cost of one API task =

    (input tokens / 1,000,000 × input price)
    + (output tokens / 1,000,000 × output price)

with cache reads priced at the cache-read rate instead of the
input rate, and batch tasks at half the standard rate.

Worked example, Sonnet 5.5, 200,000 input tokens (half of
them cache reads) and 20,000 output tokens:

- Fresh input: 100,000 × $2 / 1,000,000 = $0.20
- Cache reads: 100,000 × $0.10 / 1,000,000 = $0.01
- Output: 20,000 × $10 / 1,000,000 = $0.20
- Total: $0.41

The same task on Opus 5.5 would cost $0.40 fresh input +
$0.02 cache reads + $0.40 output = $0.82. On Haiku 5.5
(prompt over 100,000 tokens, so the higher rate applies):
$0.05 + $0.0005 + $0.05 = about $0.10. The model choice
is a 8x cost difference for the same task — that is why the
routing table exists.

## What was not verified

- OpenAI, Google, or any other provider's API prices. This
  skill's price table is Anthropic only. Look up the other
  provider's current pricing page and add it to the cost
  record before pricing work on it.
- Exact API rate limits (requests per minute, tokens per
  minute) for any provider. Rate limits exist and vary by
  tier, but no exact numbers were verified for this skill —
  check the provider's rate-limits page for the tier in use.
- Third-party prompt-count estimates for the subscription
  limits (see above). They are measurements, not published
  limits, and they change as Anthropic adjusts the pools.
