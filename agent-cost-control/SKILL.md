---
name: agent-cost-control
description: Keep an AI coding agent's token spend under control: audit what it actually costs, set a monthly budget with alerts and a kill switch, route cheap work to cheap models and save the expensive models for work that needs them, stay inside Claude Code's 5-hour and weekly usage limits, and estimate the cost of a task before running it. Covers Claude Code, Codex, Copilot and other agents, Anthropic API pricing as published in October 2026, prompt caching, batch pricing, and the orca/t3code multi-agent tools. Use when someone's agent bill surprises them, an agent keeps hitting rate limits, or they want a cheaper model for routine work without losing quality where it matters.
---

# Agent Cost Control

An AI coding agent is cheap until it is not. One long session on
the most expensive model, one runaway loop re-reading a whole
codebase, one fleet of parallel agents each on a flagship model —
and the bill is ten times what the work was worth. This skill
puts a budget, a routing rule, and a kill switch around any coding
agent, so the cost is a decision made before the run, not a
surprise after it.

## The numbers, in one paragraph

On the Anthropic API, as published in October 2026, the price
spread between the cheapest and the most expensive Claude model is
100x on input tokens: Haiku 5.5 costs $0.10 per million input
tokens for prompts up to 100,000 tokens, Sonnet 5.5 costs $2,
Opus 5.5 costs $4, and Fable 5.1 costs $10 — with output tokens
at $0.50, $10, $20, and $50 per million respectively. On a
subscription, Claude Code has no token allowance at all: Pro is
$20 a month, Max is $100, Ultra is $200, and each plan is governed
by a rolling 5-hour limit plus a weekly limit, shared across
Claude Code and the Claude apps. Routing the right work to the
right model is the single biggest cost lever there is, and it
costs nothing to do.

Sources for the prices and limits in this skill: Anthropic's
pricing and models documentation as read and reported in October
2026 (via published pricing guides that cite Anthropic's pages),
and Anthropic's plan documentation as reported in November 2026.
Prices and plan names change — the skill tells you to verify the
live price before quoting a cost to anyone. Where a number comes
from a third-party measurement rather than the provider, this
skill says so.

## When to use this skill

Use this skill when the user asks for any of these:

- Work out what an AI agent is actually costing, per task, per
  day, or per month
- Set a monthly budget for agent usage, with alerts and a point
  where spending stops
- Choose which model to use for a task — cheap model vs expensive
  model, and when the expensive one is worth it
- Fix an agent that keeps hitting rate limits or usage limits
- Run several agents at once (orca, t3code, or plain parallel
  sessions) without multiplying the bill by the number of agents
- Cut the cost of an agent that re-reads the same files, repeats
  the same context, or loops on a failing task
- Estimate what a task will cost before running it, and decide
  whether it is worth running at all

Do not use this skill to pick a model for quality alone with no
cost question attached — if the user only wants the best answer
and does not care what it costs, say so and use the strongest
model. Do not use it for a human-only workflow with no agent
involved. If the user only wants to compare two models' abilities,
that is a benchmark question, not a cost question.

## Scope: which agents, which bills

This skill covers any coding agent that bills by the token or by
a subscription usage pool: Claude Code, Codex, Copilot, Cursor,
OpenCode, and agents driven through multi-agent tools such as
orca and t3code. The worked prices in the references are
Anthropic's, because Claude Code is the most common agent in this
setup and its prices are published per token. The method — audit,
budget, route, track, stop — applies to any provider; only the
price table changes. When the agent runs on another provider,
look up that provider's current price table first and put it in
the cost record. Never apply Anthropic's prices to another
provider's models.

Two kinds of bill, two different controls:

- **API (pay per token).** Every token has a price. Cost control
  is arithmetic: tokens in, tokens out, model price, cache and
  batch discounts. The budget is a dollar number, and the kill
  switch is a spend limit on the API key or account.
- **Subscription (Claude Code Pro / Max / Ultra).** There is no
  token bill, but there is a usage pool: a rolling 5-hour limit
  and a weekly limit, shared with the Claude apps. Cost control
  here means not burning the week's pool on Monday, not hitting
  the 5-hour wall mid-task, and knowing when usage credits
  (extra spend at API rates) are about to kick in. The budget is
  a time budget as much as a money budget.

Most people run a mix: a subscription for day-to-day coding and
an API key for scripts, CI, or background agents. Track the two
pools separately and never let one pool's limit surprise the
other.

## Rules that apply to every cost-control setup

1. Measure first, then optimise. Find the real spend — from the
   provider's billing page, the usage log, or `/usage` — before
   changing any model or setting. A budget built on a guess is a
   guess.
2. Write the budget down. A monthly dollar cap for API spend,
   and a weekly usage plan for subscription pools, recorded in
   the cost record (see step 5). A budget nobody wrote down is a
   budget nobody keeps.
3. Route by task, not by habit. Every task gets the cheapest
   model that can do it well. The default model is the cheap
   one; the expensive model is the exception, chosen on purpose
   for a named reason. See `references/routing.md`.
4. Never run an expensive model on a loop. A retry, a watch
   mode, a background agent, and a fleet of parallel agents all
   multiply cost. Cheap models for loops and fleets; expensive
   models for single, deliberate runs.
5. Cache what repeats, batch what can wait. Prompt caching and
   batch pricing are the two cheapest discounts available — see
   `references/pricing.md`. A prompt that re-sends the same
   context every turn is paying full price for the same words.
6. Every run has a stop condition. A spend cap, a token cap, a
   time cap, or a "stop after N failed attempts" rule — written
   down before the run starts, not discovered after the bill.
7. Verify with the check script, not by reading code. Run
   `scripts/check-cost-control.py` against the agent's project.
   It must pass before the setup is called done.
8. Never invent a price, a limit, or a quota. If a number is
   not in the references or in the provider's current
   documentation, check the provider's pricing page first or say
   you do not know. Prices change; the numbers in this skill
   are as published in October and November 2026.

## Procedure

Work through the steps in order. Do not skip step 1. Each step
ends with a check; do not move on until the check passes.

### Step 1 — Audit what the agent actually costs

Before changing anything, find the real numbers:

- **API spend.** Open the provider's billing page (for Claude,
  the Anthropic Console) and record the last 30 days: total
  spend, spend per model, and spend per API key if there are
  several. Note the single most expensive day and what ran on
  it.
- **Subscription usage.** Run `/usage` in Claude Code and
  record the 5-hour and weekly usage percentages and reset
  times. Note which days of the week the pool runs dry, if any.
- **Per-task cost.** Pick the last five real tasks the agent
  did. For each one, estimate the tokens in and out (from the
  session log, the transcript, or the API usage log) and price
  it at the model's rate from `references/pricing.md`. One
  expensive task usually explains most of the bill.
- **Where the tokens go.** For the most expensive task, split
  the input tokens into: the user's prompt, files the agent
  read, tool output, and repeated context carried across turns.
  Repeated context is usually the biggest slice — and the most
  fixable.
- Write the findings down in the cost record (see step 5). One
  row per task: what it was, which model, tokens in/out,
  estimated cost.

Check: the audit names the real monthly spend (or the real
usage percentages), the most expensive task, and where its
tokens went. If the audit is a guess, stop here — a budget
built on a guess will be wrong in the direction that hurts.

### Step 2 — Set the budget, the alerts, and the kill switch

Read `references/tracking.md`, then decide with the user:

- **Monthly API cap.** A dollar number for the month. Pick it
  from the audit: what the work is worth, not what last month
  happened to cost. Write it in the cost record.
- **Alerts.** At least two: one at 50% of the cap, one at 80%.
  The alert must reach the user where they will see it — the
  provider's billing alert, a daily check, or a script that
  reads the usage log. An alert nobody sees is not an alert.
- **Kill switch.** What happens at 100%: the API key's spend
  limit stops requests, the agent stops taking new tasks, or
  the user is asked before any further spend. Pick one and
  write it down. A cap with no enforcement is a wish.
- **Subscription plan.** For Claude Code, the plan is the
  budget: Pro $20, Max $100, Ultra $200 a month. If the pool
  runs dry every week on Pro, the fix is either a bigger plan
  or less usage — not hoping next week is quieter. If usage
  credits are on, set their monthly cap explicitly; they bill
  at API rates and have no cap unless one is set.
- **Per-task cap.** A single task may not cost more than a
  stated amount (for example, $5 on the API, or 20% of the
  weekly pool on a subscription) without the user saying yes
  first. This one rule stops most surprise bills.

Check: the cap, the two alerts, the kill switch, and the
per-task cap are all written in the cost record. Any one of
them missing means the budget is not yet real.

### Step 3 — Route every task to the cheapest model that can do it

Read `references/routing.md`, then build the routing table for
this agent's actual work:

- List the task types the agent really does: classify and
  triage, search and summarise, edit a small file, refactor a
  module, design a feature, debug a hard failure, review code
  for security.
- Assign each type the cheapest model that does it well. The
  usual shape: Haiku for classification, triage, and routing;
  Sonnet for everyday coding and editing; Opus for hard
  debugging, long-running work, and design decisions; Fable
  only for the most demanding reasoning, and only when the
  user has agreed the cost.
- Make the cheap model the default. The agent must ask, or the
  routing table must say, before it uses a more expensive
  model — never the other way round.
- Price the difference. For a task type, show the cost on the
  cheap model and on the expensive model side by side, using
  the price table. A 20x price gap that buys no better result
  is the whole point of routing.

Check: every task type the agent does has a row in the routing
table with a named model and a reason. No task type may say
"whatever the default is".

### Step 4 — Cut the waste: context, loops, and fleets

Read `references/gotchas.md`, then fix the three usual leaks,
in this order:

1. **Repeated context.** If the agent re-sends the same files
   or the same long prompt every turn, use prompt caching (a
   cache read costs a fraction of a fresh input token — see
   `references/pricing.md`), shrink the context to what the
   task needs, or split the work so each run starts fresh.
   Compact a long session instead of letting it grow.
2. **Loops.** A task that retries, a watch mode, a background
   agent, and a test loop all run the model again and again.
   Put loops on the cheapest model that can do the loop's job,
   cap the number of attempts, and stop on the first repeated
   failure instead of retrying the same thing.
3. **Fleets.** orca and t3code make it easy to run many agents
   at once — and each one bills. A fleet of five agents on
   Opus costs five times one agent on Opus. Run fleets on
   Sonnet or Haiku unless a single agent in the fleet has a
   named reason to be on a bigger model, and cap the fleet
   size in the cost record. See `references/gotchas.md` for
   what orca and t3code actually do.

Check: the cost record names the biggest leak found in the
audit and the fix applied to it, with the expected saving
written down. "We will watch it" is not a fix.

### Step 5 — Write the cost record and verify

Write a cost record at the root of the agent's project
(`agent-cost.json` or `COST.md`). It must contain:

- The audit summary: last month's spend (or usage
  percentages), the most expensive task, and where its tokens
  went.
- The monthly cap, the 50% and 80% alerts, the kill switch,
  and the per-task cap.
- The routing table: task type, model, reason.
- The fleet cap, if the agent runs more than one agent at a
  time.
- The date the record was written and the date the check script
  last passed.

Then run the check script:

```sh
python3 agent-cost-control/scripts/check-cost-control.py <agent-project-dir>
```

It verifies three things: a cost record exists with a monthly
cap and a routing table, a spend guard (a cap, a kill switch,
or an alert) is recorded, and no task type is routed to the
most expensive model without a named reason. It exits 0 on
pass and non-zero with a clear message on fail. Fix every
failure; do not ship a setup the script fails.

Check: the script prints `PASSED: cost control verified` and
the record is committed. The setup is not done until both are
true.

### Step 6 — Estimate before you run, review every week

- **Estimate before a big run.** Before any task expected to
  cost more than the per-task cap, or any fleet run, estimate
  it: tokens in (prompt + files + context), tokens out
  (a rough guess from similar tasks), model price. If the
  estimate is over the per-task cap, ask the user first.
  The worked example is in
  `examples/estimate-before-you-run.md`.
- **Review weekly.** Once a week, compare actual spend against
  the cap: what ran, what it cost, which routing rule saved
  money, which task broke the rule. Adjust the routing table,
  not the cap, when a task keeps costing more than expected —
  the cap is the promise, the routing is the plan.
- **Re-check prices monthly.** Model prices and plan names
  change. Anthropic renamed Max 5x to Max and Max 20x to
  Ultra on October 30, 2026, with no price change — the next
  rename may not be so quiet. Check the provider's pricing
  page once a month and update the cost record.

Check: the user can state the monthly cap, the current
month-to-date spend, and the model their next task will use —
and why.

## Common mistakes

- Setting the expensive model as the default "to be safe".
  The default is where most of the tokens go, so the default
  is where most of the money goes.
- Budgeting per message instead of per task. One task can be
  dozens of turns, each re-sending the context. Price the
  whole task, not one message.
- Forgetting the subscription pool is shared. A long chat in
  the Claude app and a long Claude Code session draw from the
  same 5-hour and weekly limits. One of them can empty the
  pool for the other.
- Turning on usage credits with no cap. Usage credits bill at
  API rates past the plan limit, and there is no cap unless
  one is set. That is how a $20 plan produces a $200 bill.
- Running a fleet on the flagship model. Five agents on Opus
  is five Opus bills. Fleets are for breadth, and breadth is
  cheap-model work.
- Letting a session grow forever. A session that has run for
  hours carries hours of context into every new turn, at full
  input price. Compact it or start fresh.
- Trusting a price from memory. Prices change, and a price
  remembered from six months ago can be wrong by 2x. Check
  the provider's page before quoting a cost.

## References (load on demand)

- `references/pricing.md` — Anthropic API prices as published
  October 2026, Claude Code plan prices, cache and batch
  discounts, and how to price a task
- `references/routing.md` — the routing table: which model for
  which task, and what the price gap buys
- `references/tracking.md` — budgets, alerts, kill switches,
  and the weekly review
- `references/gotchas.md` — context leaks, loops, fleets,
  orca and t3code, usage credits, and what was not verified
- `examples/estimate-before-you-run.md` — a worked cost
  estimate for a real task, with placeholder numbers only
- `scripts/check-cost-control.py` — verifies a cost record
  with a cap and a routing table exists, a spend guard is
  recorded, and no task is routed to the priciest model
  without a reason
