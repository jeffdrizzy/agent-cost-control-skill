# Tracking: budgets, alerts, kill switches, weekly review

A budget nobody wrote down is a budget nobody keeps. This
file is the mechanics: the cap, the alerts, the kill switch,
and the weekly review that keeps them honest.

## The cost record

One file at the project root, `agent-cost.json` or `COST.md`.
It holds:

- Last month's actual spend (API) or usage percentages
  (subscription), from the audit.
- The monthly cap in dollars (API), or the plan and its
  weekly usage plan (subscription).
- The 50% and 80% alerts, and where each one goes.
- The kill switch: what stops the spend at 100%.
- The per-task cap: the most one task may cost without the
  user saying yes first.
- The routing table (task type, model, reason).
- The fleet cap, if more than one agent runs at a time.
- The date the record was written and the date the check
  script last passed.

Example `agent-cost.json` (placeholder numbers only):

```json
{
  "monthly_budget_usd": 50,
  "alerts": {"at_50_percent": "email", "at_80_percent": "email"},
  "kill_switch": "api spend limit stops requests at $50",
  "per_task_cap_usd": 5,
  "fleet_cap": 3,
  "routing": [
    {"task": "triage", "model": "haiku", "reason": "classification only"},
    {"task": "everyday coding", "model": "sonnet", "reason": "workhorse"},
    {"task": "hard debugging", "model": "opus", "reason": "depth after 2 failed attempts"}
  ]
}
```

## Setting the cap

Pick the cap from what the work is worth, not from what last
month happened to cost. A good starting point: last month's
actual spend, rounded down to a number that would have forced
one routing decision. If last month cost $80 and $50 would
have forced the expensive tasks onto cheaper models, $50 is
the right cap — it makes the routing table do work.

For a subscription, the "cap" is the plan: Pro $20, Max $100,
Ultra $200 a month. If the pool runs dry every week, the fix
is a bigger plan or less usage. Do not raise the plan to
accommodate waste — fix the waste first (see `gotchas.md`),
then raise the plan only if the real work still does not fit.

## Alerts

At least two, at 50% and 80% of the cap. The alert must reach
the user where they will see it:

- The provider's own billing alert (Anthropic Console billing
  alerts, or the equivalent on another provider).
- A daily check: a script or a manual look at the usage page.
- A check inside the agent's workflow that reads the usage
  log before starting a big run.

An alert nobody sees is not an alert. When an alert fires,
the response is written down in advance: at 50%, switch new
tasks to cheaper models; at 80%, stop starting new tasks
until the user says go.

## The kill switch

What happens at 100% must be automatic, not a decision made
in the moment:

- **API:** a spend limit on the API key or account that stops
  requests. Set it in the provider's console, not in a note.
- **Subscription:** usage credits off, or capped at a stated
  monthly number. Usage credits bill at API rates past the
  plan limit and have no cap unless one is set — a $20 plan
  with uncapped usage credits can produce a $200 bill.
- **Fleet:** the fleet stops spawning new agents at the cap,
  and running agents finish their current task and stop.

If the kill switch needs a human to act, it is not a kill
switch — it is a hope.

## The per-task cap

One task may not cost more than a stated amount without the
user saying yes first. A reasonable starting point is 10% of
the monthly cap, or $5, whichever is smaller. This one rule
stops most surprise bills: a runaway task hits the cap and
waits for a human instead of running until the month's budget
is gone.

## The weekly review

Once a week, same time, fifteen minutes:

1. Actual spend (or usage percentages) against the cap.
2. What ran, what it cost, which routing rule saved money.
3. Which task broke the routing rule, and why.
4. Adjust the routing table, not the cap, when a task keeps
   costing more than expected. The cap is the promise; the
   routing is the plan.
5. Update the cost record with the new numbers and the date.

If the review keeps finding the same leak, the fix belongs
in the routing table or in the agent's workflow — not in a
bigger cap.
