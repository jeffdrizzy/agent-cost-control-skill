#!/usr/bin/env python3
"""Verify an agent cost-control setup for a coding agent project.

Usage:
    python3 check-cost-control.py <agent-project-dir>
    python3 check-cost-control.py --self-test

Checks, against the agent project directory:
  1. A cost record exists (agent-cost.json or COST.md) with a
     monthly budget in dollars and a routing table (task type
     -> model).
  2. A spend guard is recorded: a kill switch, a spend limit,
     or an alert threshold in the cost record.
  3. No task type is routed to the most expensive model
     (fable / opus, or any model named "flagship" / "max")
     without a named reason.

Exit code 0 on pass, 1 on fail, with a clear message for each
failed check. This script never modifies the project it checks.

Forbidden terms: this script also checks the skill's own
content stays global. The terms below must not appear in the
skill's SKILL.md or references (they are listed here so the
check is explicit, not because the skill uses them).
"""

import argparse
import json
import re
import sys
from pathlib import Path

# The most expensive models. A routing entry that names one of
# these must carry a reason, or the setup fails check 3.
EXPENSIVE_MODELS = {"fable", "opus", "flagship", "max"}

# Terms the skill must never contain in its own content. Listed
# here in the validator only.
FORBIDDEN_TERMS = [
    "nigeria", "naira", "stackr", "kova",
]

CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yaml", ".yml",
    ".toml", ".env", ".sh", ".md",
}

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "dist",
    "build", ".next",
}


def find_cost_record(root: Path) -> Path | None:
    for name in ("agent-cost.json", "COST.md", "agent-cost.md",
                 "cost.json"):
        path = root / name
        if path.is_file():
            return path
    return None


def _routing_from_json(data: dict) -> list[dict]:
    routing = data.get("routing", [])
    if isinstance(routing, dict):
        return [{"task": k, "model": v.get("model", v)
                 if isinstance(v, dict) else v,
                 "reason": v.get("reason", "") if isinstance(v, dict)
                 else ""}
                for k, v in routing.items()]
    if isinstance(routing, list):
        return [r for r in routing if isinstance(r, dict)]
    return []


def _routing_from_text(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        match = re.search(
            r"(?i)(?:task|route)\s*[:\-]\s*(.+?)\s*[,;]\s*"
            r"model\s*[:\-]\s*([a-z0-9 _-]+)",
            line)
        if match:
            rows.append({"task": match.group(1).strip(),
                         "model": match.group(2).strip(),
                         "reason": line})
    return rows


def parse_cost_record(path: Path):
    """Return (budget_usd, routing_rows, guard_found, problems)."""
    problems = []
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError as exc:
        return None, [], False, [f"cannot read cost record: {exc}"]

    budget = None
    routing: list[dict] = []
    if path.suffix == ".json":
        try:
            data = json.loads(text)
        except ValueError:
            return None, [], False, ["cost record is not valid JSON"]
        raw = data.get("monthly_budget_usd",
                       data.get("monthly_budget",
                                data.get("budget_usd")))
        try:
            budget = float(raw) if raw is not None else None
        except (TypeError, ValueError):
            budget = None
        routing = _routing_from_json(data)
    else:
        match = re.search(
            r"(?i)monthly\s+budget[^0-9]*\$?\s*([0-9]+(?:\.[0-9]+)?)",
            text)
        if match:
            budget = float(match.group(1))
        routing = _routing_from_text(text)

    lowered = text.lower()
    guard = any(marker in lowered for marker in (
        "kill switch", "kill_switch", "spend limit",
        "spend_limit", "alert", "max_spend", "spending cap",
        "stops requests",
    ))
    return budget, routing, guard, problems


def check_cost_record(root: Path) -> tuple[list[str], list[dict]]:
    """Fail if no usable cost record with budget and routing."""
    problems = []
    record = find_cost_record(root)
    if record is None:
        return ["no cost record found: add agent-cost.json or "
                "COST.md with a monthly budget and a routing table"], []
    budget, routing, guard, parse_problems = parse_cost_record(record)
    problems.extend(parse_problems)
    if budget is None or budget <= 0:
        problems.append(
            f"{record.name}: no monthly budget in dollars found")
    if not routing:
        problems.append(
            f"{record.name}: no routing table found "
            "(task type -> model)")
    if not guard:
        problems.append(
            f"{record.name}: no spend guard recorded "
            "(kill switch, spend limit, or alert)")
    return problems, routing


def check_expensive_routing(routing: list[dict]) -> list[str]:
    """Fail if an expensive model is routed without a reason."""
    problems = []
    for row in routing:
        model = str(row.get("model", "")).strip().lower()
        reason = str(row.get("reason", "")).strip()
        if any(exp in model for exp in EXPENSIVE_MODELS):
            if not reason:
                problems.append(
                    f"routing for {row.get('task', '?')!r} uses "
                    f"expensive model {model!r} with no reason given")
    return problems


def check_forbidden_terms(root: Path) -> list[str]:
    """Fail if the skill's own content contains forbidden terms."""
    problems = []
    skill_dir = root
    for path in skill_dir.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in CODE_EXTENSIONS:
            continue
        if path.name == "check-cost-control.py":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for term in FORBIDDEN_TERMS:
            if term in text.lower():
                problems.append(
                    f"{path.relative_to(root)}: forbidden term "
                    f"{term!r} in skill content")
    return problems


def verify(root: Path) -> tuple[bool, list[str]]:
    problems = []
    record_problems, routing = check_cost_record(root)
    problems.extend(record_problems)
    problems.extend(check_expensive_routing(routing))
    return (not problems), problems


def self_test() -> int:
    """Build a passing and a failing fixture in /tmp and check both."""
    import shutil
    import tempfile

    base = Path(tempfile.mkdtemp(prefix="check-cost-control-test-"))
    try:
        good = base / "good-agent"
        good.mkdir(parents=True)
        (good / "agent-cost.json").write_text(
            '{"monthly_budget_usd": 50, '
            '"kill_switch": "api spend limit stops requests at $50", '
            '"alerts": {"at_50_percent": "email"}, '
            '"routing": ['
            '{"task": "triage", "model": "haiku", '
            '"reason": "classification only"}, '
            '{"task": "hard debugging", "model": "opus", '
            '"reason": "depth after 2 failed attempts"}]}\n'
        )
        ok, problems = verify(good)
        if not ok:
            print(f"SELF-TEST FAILED: good fixture should pass, got {problems}")
            return 1

        bad = base / "bad-agent"
        bad.mkdir(parents=True)
        (bad / "agent-cost.json").write_text(
            '{"monthly_budget_usd": 50, '
            '"routing": ['
            '{"task": "everything", "model": "fable", '
            '"reason": ""}]}\n'
        )
        ok, problems = verify(bad)
        if ok or not problems:
            print("SELF-TEST FAILED: bad fixture should fail")
            return 1

        no_record = base / "no-record"
        no_record.mkdir(parents=True)
        ok, problems = verify(no_record)
        if ok or not problems:
            print("SELF-TEST FAILED: no-record fixture should fail")
            return 1

        print("SELF-TEST PASSED: good fixture passes, "
              "bad fixtures fail")
        return 0
    finally:
        shutil.rmtree(base, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify an agent cost-control setup."
    )
    parser.add_argument("target", nargs="?",
                        help="agent project directory to verify")
    parser.add_argument("--self-test", action="store_true",
                        help="run the built-in passing/failing fixture test")
    parser.add_argument("--check-skill", action="store_true",
                        help="also check this skill's own content for "
                        "forbidden terms")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    if not args.target:
        parser.error("give an agent project directory, or --self-test")

    root = Path(args.target)
    if not root.is_dir():
        print(f"FAILED: {args.target} is not a directory")
        return 1

    ok, problems = verify(root)
    if args.check_skill:
        problems.extend(check_forbidden_terms(root))
        ok = not problems
    if ok:
        print("PASSED: cost control verified")
        return 0
    print("FAILED: cost control not verified")
    for problem in problems:
        print(f"  - {problem}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
