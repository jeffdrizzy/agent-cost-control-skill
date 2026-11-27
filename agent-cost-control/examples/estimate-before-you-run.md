# Example: estimate before you run

A task comes in: "Refactor the authentication module and add
tests." Before running the agent, estimate the cost. All
numbers here are placeholders to show the method — replace
them with the real token counts from the session log.

## Step 1 — Guess the tokens

| Input | Tokens |
| --- | --- |
| The user's prompt | 500 |
| The auth module files the agent must read | 8,000 |
| Related files (routes, middleware, tests) | 12,000 |
| Tool output and repeated context across turns | 30,000 |
| **Total input** | **50,500** |

| Output | Tokens |
| --- | --- |
| Refactored code | 6,000 |
| Tests | 4,000 |
| Explanations and summaries | 2,000 |
| **Total output** | **12,000** |

## Step 2 — Price it on each model

Prices: Anthropic API, October 2026 (see
`references/pricing.md`). Input 50,500 tokens, output
12,000 tokens.

| Model | Input cost | Output cost | Total |
| --- | --- | --- | --- |
| Haiku 5.5 | 50,500 × $0.10 / 1M = $0.01 | 12,000 × $0.50 / 1M = $0.01 | **$0.02** |
| Sonnet 5.5 | 50,500 × $2 / 1M = $0.10 | 12,000 × $10 / 1M = $0.12 | **$0.22** |
| Opus 5.5 | 50,500 × $4 / 1M = $0.20 | 12,000 × $20 / 1M = $0.24 | **$0.44** |
| Fable 5.1 | 50,500 × $10 / 1M = $0.51 | 12,000 × $50 / 1M = $0.60 | **$1.11** |

With prompt caching, the 20,000 tokens of files read every
turn cost the cache-read rate instead of the input rate. On
Sonnet that turns $0.04 of re-sent context into $0.002 —
the saving is small on one task and large across a week of
tasks.

## Step 3 — Decide

- The routing table says refactoring a module is Sonnet
  work: $0.22. Haiku at $0.02 is tempting, but a refactor
  needs real coding judgement — this is the task Sonnet
  exists for.
- Opus at $0.44 buys nothing here unless the auth module
  has a bug Sonnet has already failed to fix twice. Start
  on Sonnet; escalate only on failure.
- Fable at $1.11 is 5x Sonnet for a routine refactor. No.
- The per-task cap in this example is $5. The Sonnet
  estimate ($0.22) is well under it — run it, no need to
  ask the user first.

## Step 4 — Compare with reality

After the run, check the real token counts in the session
log and price them the same way. If the real cost was $0.90
instead of $0.22, find out why: usually the agent read more
files than expected, or the session ran long and re-sent
context every turn. Write the real number in the cost record
and adjust the next estimate — estimates get better fast
once they are checked against reality.
