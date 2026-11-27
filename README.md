# Agent Cost Control Skill

An agent skill for keeping an AI coding agent's token spend
under control: audit what it actually costs, set a monthly
budget with alerts and a kill switch, route cheap work to
cheap models and save the expensive models for work that
needs them, and stay inside the subscription usage limits.

It is global: it works for any coding agent, in any country,
with any currency. Prices in this skill are in USD, as the
providers publish them, and the skill never assumes a
country, a currency, or a region.

## Why this exists

On the Anthropic API, as published in October 2026, the
price spread between the cheapest and the most expensive
Claude model is 100x on input tokens: Haiku 5.5 at $0.10 per
million input tokens, Sonnet 5.5 at $2, Opus 5.5 at $4, and
Fable 5.1 at $10. The same task can cost $0.02 or $1.11
depending on the model — and the default model is where most
of the tokens go.

At the same time, the tools for running many agents at once
are the fastest-growing projects on GitHub: orca gained
2,231 stars on November 25, 2026 and t3code gained 1,809
the same day. Both run agents; neither decides what those
agents should cost. A fleet of five agents on the flagship
model is five flagship bills. This skill is the missing
piece: the budget, the routing table, and the kill switch
that sit around whatever agent — or fleet of agents — you
run.

## Who it is for

- Developers whose AI agent bill surprised them
- Developers running several agents at once with orca,
  t3code, or plain parallel sessions
- Anyone whose agent keeps hitting rate limits or usage
  limits, or who wants a cheaper model for routine work
  without losing quality where it matters
- Teams that need a cost estimate before a big agent run

## What is inside

- `agent-cost-control/SKILL.md` — the skill itself: audit,
  budget, route, cut waste, verify, estimate
- `agent-cost-control/references/` — short files loaded on
  demand: pricing and quotas, routing, tracking, gotchas
- `agent-cost-control/examples/estimate-before-you-run.md` —
  a worked cost estimate for a real task, with placeholder
  numbers only
- `agent-cost-control/scripts/check-cost-control.py` —
  verifies a cost record with a cap and a routing table
  exists, a spend guard is recorded, and no task is routed
  to the priciest model without a reason

## Install

### Claude Code

Personal, available in every project:

```sh
mkdir -p ~/.claude/skills
cp -r agent-cost-control ~/.claude/skills/
```

Project only, shared with the team:

```sh
mkdir -p .claude/skills
cp -r agent-cost-control .claude/skills/
```

Restart Claude Code, then ask it to control your agent's
costs. It will load the skill when the request matches the
description.

### Codex

Codex supports the same Agent Skills open standard. Copy the
`agent-cost-control` folder into the skills directory Codex
reads for your setup, then restart Codex.

### Copilot

Copilot supports Agent Skills in the same format. Copy the
`agent-cost-control` folder into the skills directory for your
Copilot setup, then restart Copilot.

### Verify the install

```sh
python3 agent-cost-control/scripts/check-cost-control.py --self-test
```

It should print `SELF-TEST PASSED`.

To verify a real setup, point the script at the agent's
project directory:

```sh
python3 agent-cost-control/scripts/check-cost-control.py <agent-project-dir>
```

It should print `PASSED: cost control verified`.

## Example prompts

Try these after installing:

- "Audit what my coding agent is costing me and set a monthly budget."
- "Which model should I use for this task, and what will it cost?"
- "My agent keeps hitting the 5-hour usage limit — how do I stop burning the pool?"
- "Estimate what this refactor will cost before I run it."
- "I'm running five agents at once with orca — how do I keep the bill down?"
- "Check my cost-control setup: do I have a budget, a routing table, and a kill switch?"

## Rules the skill enforces

- Measure first, optimise second — find the real spend
  before changing any model or setting
- Write the budget down — a monthly cap, two alerts, a kill
  switch, and a per-task cap, all in the cost record
- Route by task, not by habit — cheap model by default,
  expensive model only for a named reason
- Never run an expensive model on a loop or a fleet
- Cache what repeats, batch what can wait
- Every run has a stop condition, written down before the
  run starts
- Verify with the check script, not by reading code
- Never invent a price, a limit, or a quota — check the
  provider's current pricing page

## Sponsor

If this skill saves you money, you can sponsor the maintainer:

https://github.com/sponsors/jeffdrizzy

## License

MIT. See `LICENSE`.
