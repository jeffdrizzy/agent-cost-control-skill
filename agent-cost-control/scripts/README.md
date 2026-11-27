# Scripts

## `check-cost-control.py`

Verifies an agent cost-control setup. Run it against the
agent's project directory — not against this skill's folder:

```sh
python3 agent-cost-control/scripts/check-cost-control.py <agent-project-dir>
```

It checks three things:

1. **A cost record exists** — `agent-cost.json` or `COST.md`
   in the project root, with a monthly budget in dollars and
   a routing table (task type -> model).
2. **A spend guard is recorded** — a kill switch, a spend
   limit, or an alert threshold in the cost record.
3. **No expensive model without a reason** — no task type is
   routed to Fable, Opus, or another flagship model without
   a named reason in the routing table.

Exit code 0 and `PASSED: cost control verified` on pass;
exit code 1 and a list of problems on fail. The script never
modifies the project it checks.

### Self-test

```sh
python3 agent-cost-control/scripts/check-cost-control.py --self-test
```

Builds a passing fixture and two failing fixtures in a
temporary directory, checks all three, and prints
`SELF-TEST PASSED` if the good one passes and the bad ones
fail. Use it to confirm the script itself works before
trusting it on a real setup.

### Checking the skill's own content

```sh
python3 agent-cost-control/scripts/check-cost-control.py --check-skill <skill-dir>
```

Also checks the skill's own files for forbidden terms (the
skill is global — it must not contain country-specific
content). The forbidden terms are listed in the script
itself, so the check is explicit.

### What the script does not check

- Whether the budget is the right size — that is a judgement
  call from the audit, in `references/tracking.md`.
- Whether the routing table's model choices are good — the
  script checks that a reason exists, not that the reason
  is sound.
- Whether the kill switch actually works — test it: set a
  tiny cap, run a task, confirm spending stops.
- Whether the prices in the references are still current —
  check the provider's pricing page once a month.
