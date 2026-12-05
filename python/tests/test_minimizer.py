"""minimize_description must keep meaning: numbers, negations and late words survive.

The cases live in tests/fixtures/minimizer-cases.json and are shared with
tests/minimizer.test.ts, so Python and TypeScript are held to the same output.
"""

import json
from pathlib import Path

import pytest

from baresexp import builder, minimize_description, parse_baresexp

CASES = json.loads(
    (Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "minimizer-cases.json").read_text(encoding="utf-8")
)


@pytest.mark.parametrize("case", CASES, ids=[c["input"][:40] or "empty" for c in CASES])
def test_minimize_description(case):
    assert minimize_description(case["input"]) == case["expected"]


@pytest.mark.parametrize("case", [c for c in CASES if c["input"]], ids=lambda c: c["input"][:40])
def test_minimal_compile_round_trips(case):
    result = builder.minimal().task("t", description=case["input"]).compile(mode="minimal")
    parsed = parse_baresexp(result.baresexp)
    assert str(parsed.description) == case["expected"]


def test_no_cap_cuts_off_the_end():
    text = "Translate the paragraph into Burmese and keep the tone formal for the 3 legal reviewers"
    out = minimize_description(text)
    assert out.endswith("3-legal-reviewers")
