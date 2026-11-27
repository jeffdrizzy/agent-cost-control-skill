# Gotchas

The traps that turn a reasonable agent bill into a surprise.
Each one is cheap to prevent and expensive to discover from
the invoice.

## Repeated context is the biggest leak

Every turn of a long session re-sends the conversation so
far. A session that has run for hours carries hours of
context into every new turn, at full input price. The fixes,
in order of value:

- **Prompt caching.** A cache read costs a fraction of a
  fresh input token (Sonnet: $0.10 against $2 per million).
  Cache the stable context — the codebase summary, the long
  spec, the system prompt — and pay the cache-read rate
  instead of the full rate on every turn.
- **Shrink the context.** Only load the files the task
  needs. An agent that reads the whole repository to change
  one file is paying to read the repository on every turn.
- **Compact or restart.** Compact a long session instead of
  letting it grow, or start a fresh session for a new task.
  A fresh session on the right model is cheaper than a stale
  session on any model.

## Loops multiply cost

A retry loop, a watch mode, a background agent, and a test
loop all run the model again and again. One loop on Opus
costs what ten loops on Haiku cost. Rules:

- Loops run on the cheapest model that can do the loop's
  job.
- Cap the attempts (three is a good default) and stop on the
  first repeated failure instead of retrying the same thing.
- A loop that has failed the same way twice is not going to
  succeed on the third try with the same prompt — escalate
  the model once, with a reason, or hand it to a human.

## Fleets: orca and t3code

Two tools dominate this space right now, and both are tools,
not a skill — they run agents, they do not decide what the
agents should cost. That gap is what this skill fills.

- **orca (stablyai/orca).** A desktop interface for running
  terminal coding agents in separate Git worktrees, so several
  attempts at the same task can be compared. It runs Claude
  Code, Codex, and other agents in parallel, each in its own
  worktree, in chat or terminal, and is available on desktop,
  mobile, and a remote runtime. It uses your own agent
  subscriptions — it orchestrates, it is not a model, and it
  does not resell tokens. On November 25, 2026 it gained
  2,231 stars in a day and stood at about 140,000 stars
  total. A fleet of five orca agents on Opus is five Opus
  bills: run fleets on Sonnet or Haiku unless one agent has
  a named reason to be bigger, and cap the fleet size.
- **t3code (pingdotgg/t3code).** An open-source control plane
  from the T3 team that runs the coding agents already
  installed on your machine behind one interface, usable from
  a phone, web app, or desktop app. It drives Claude Code,
  Codex, Cursor, Grok Build, OpenCode, Antigravity, and fx
  through your own subscriptions. It needs agents already
  installed and signed in; it does not resell tokens. On
  November 25, 2026 it gained 1,809 stars in a day and stood
  at about 80,000 stars total. Same rule as orca: one surface
  does not mean one bill — every agent behind it bills
  separately.

Neither tool caps spend for you. Put the fleet cap in the
cost record, and check the fleet's total cost in the weekly
review, not per agent.

## Usage credits: the silent overrun

On Claude Code, usage credits let a subscription keep going
past its plan limit at API rates, up to a monthly cap you
set. With no cap set, there is no cap. Turn usage credits on
only with a stated monthly cap, and treat that cap as part
of the monthly budget. The Max and Ultra plans' included
$100 / $200 of API credits cannot be spent inside Claude
Code — they are a separate pool for API projects.

## The shared pool surprise

Claude Code and the Claude apps share one usage pool. A long
chat in the app and a long coding session draw from the same
5-hour and weekly limits. If the pool runs dry, check both
places before blaming the agent — the other half of the pool
may have been spent in a chat.

## Model names change

Anthropic renamed Max 5x to Max and Max 20x to Ultra on
October 30, 2026, with no price change. Model versions turn
over too: Haiku 4.5 and Sonnet 5 are legacy models now, and
older guides still quote their prices. Before quoting a cost,
check the provider's current pricing page and the model name
in the routing table. A routing table that names a retired
model is a routing table that silently falls back to
something else — possibly something more expensive.

## What was not verified

- Exact API rate limits (requests per minute, tokens per
  minute) for any provider. They exist and vary by tier, but
  no exact numbers were verified for this skill.
- OpenAI, Google, or any other provider's prices or plan
  limits. The price table in this skill is Anthropic only.
- Third-party prompt-count estimates for Claude Code's
  subscription limits. They are outside measurements, not
  published limits — do not budget on them.
- Whether orca or t3code add any fee of their own. Both are
  open source (MIT) and use your own subscriptions; no fee
  was found, but check their repositories before assuming
  that stays true.
