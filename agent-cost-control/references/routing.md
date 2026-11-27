# Routing: which model for which task

The rule: the cheapest model that can do the task well. The
default is the cheap model; the expensive model is the
exception, chosen on purpose for a named reason.

Prices below are Anthropic API rates as published in October
2026 (see `pricing.md`). The ratios are what matter: Haiku
5.5 is 20x cheaper than Sonnet 5.5 on input, Sonnet is half
the price of Opus, and Fable is 2.5x Opus and 5x Sonnet.

## The routing table

| Task type | Model | Why | Price vs Sonnet |
| --- | --- | --- | --- |
| Classify, triage, route a request | Haiku 5.5 | Short in, short out, no reasoning depth needed | 20x cheaper |
| Search a codebase and summarise what is there | Haiku 5.5 | Reading and summarising, not writing or deciding | 20x cheaper |
| Extract structured data from text or logs | Haiku 5.5 | Pattern matching at volume | 20x cheaper |
| Small, well-specified edit in one file | Sonnet 5.5 | Everyday coding; the workhorse | Baseline |
| Refactor a module, write a feature | Sonnet 5.5 | Needs real coding judgement, not flagship reasoning | Baseline |
| Review code for bugs or style | Sonnet 5.5 | Thorough, fast, cheap enough to run often | Baseline |
| Debug a hard failure after two failed attempts | Opus 5.5 | Depth matters more than price once cheap attempts failed | 2x Sonnet |
| Long-running agentic work, multi-step planning | Opus 5.5 | Sustained reasoning over a long task | 2x Sonnet |
| Design decision with lasting consequences | Opus 5.5 | Worth the price once; the decision outlives the bill | 2x Sonnet |
| Security review of auth, payments, or crypto | Opus 5.5 | A missed flaw costs far more than the model | 2x Sonnet |
| Demanding reasoning, long-horizon planning | Fable 5.1 | Only when the task genuinely needs the strongest model | 5x Sonnet |

## The escalation rule

A task starts on the cheapest model in its row. It moves up
one step only when:

- the cheap model failed twice on the same task, or
- the task's row says the bigger model is the starting point,
  or
- the user explicitly asked for the bigger model.

Never escalate silently. When a task moves up a model, the
reason goes in the session log or the cost record: "Haiku
failed twice on the auth bug, escalated to Opus." An
escalation with no reason is a leak.

## What the price gap buys — and what it does not

- Haiku to Sonnet is a 20x price jump. It buys better coding
  and better judgement on ambiguous work. It does not buy a
  better summary of a file, or a better classification.
- Sonnet to Opus is a 2x price jump. It buys deeper reasoning
  on hard problems. It does not buy a faster answer, and it
  does not buy better results on routine edits.
- Opus to Fable is a 2.5x price jump. It buys the strongest
  reasoning Anthropic sells. For most coding work it buys
  nothing measurable over Opus — reserve it for the tasks
  that genuinely need it, and agree the cost with the user
  first.

## Routing for loops and background work

Loops and background agents always run one step cheaper than
the equivalent one-off task, because they run many times:

- A test loop, a watch mode, and a retry loop run on Haiku
  unless the loop's job needs Sonnet.
- A background agent that triages, files, or summarises runs
  on Haiku.
- A fleet of parallel agents runs on Sonnet or Haiku (see
  `gotchas.md`). Only a single agent in the fleet with a named
  reason runs on Opus or Fable.

## Routing for other providers

The table above is Claude models. The method transfers: sort
the provider's models by price, assign each task type the
cheapest model that does it well, and write the table down.
Never apply Claude's prices or model names to another
provider's models. If the provider publishes a small, fast,
cheap model and a large flagship model, the same shape
applies — cheap default, expensive exception, escalation
with a reason.
