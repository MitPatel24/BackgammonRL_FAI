"""Tests for the rule checklist."""

import re
from pathlib import Path

import bgrl.rulebook as rulebook
from bgrl.rulebook import CHECKLIST, NOT_USED, RULE_BOOK, run_check, run_checks

TESTS_DIR = Path(__file__).parent


def test_every_rule_check_passes():
    for result in run_checks():
        if result.rule.check is not None:
            assert result.passed, f"{result.rule.title}: {result.detail}"


def test_unused_rules_are_reported_as_not_used():
    results = run_checks()
    assert [r.passed for r in results[len(CHECKLIST):]] == [None] * len(NOT_USED)


def test_a_broken_rule_is_reported_as_failed(monkeypatch):
    monkeypatch.setattr(rulebook, "win_points", lambda board: 1)    # break gammon scoring
    gammon = next(rule for rule in CHECKLIST if rule.title.startswith("Gammon"))
    result = run_check(gammon)
    assert result.passed is False and result.detail.startswith("FAILED")


def test_listed_pytest_tests_exist():
    defined = set()
    for path in TESTS_DIR.glob("test_*.py"):
        defined |= set(re.findall(r"^def (test_\w+)", path.read_text(encoding="utf-8"), re.M))
    for rule in CHECKLIST:
        for name in rule.tests:
            assert name in defined, f"{rule.title}: unknown test {name}"


def test_every_checklist_section_is_in_the_rule_book():
    headings = {heading for heading, _ in RULE_BOOK} | {"Whole game"}
    assert {rule.section for rule in CHECKLIST + NOT_USED} <= headings
