"""
Test suite for the LLM Mini-Pipeline.

Run with:  python -m pytest tests/ -v

These tests validate your implementation against the requirements.
They should all pass when your pipeline is complete.
"""

import json
import pytest
from pathlib import Path

from src.pipeline import (
    compute_ticket_stats,
    prepare_text,
    enrich_ticket,
    validate_output,
    process_ticket,
    run_pipeline,
    generate_report,
    VALID_INTENTS,
    MAX_SUMMARY_WORDS,
)


# ──────────────────────────────────────────────────────────────
# 0) compute_ticket_stats
# ──────────────────────────────────────────────────────────────

class TestComputeTicketStats:
    @pytest.fixture
    def sample_tickets(self):
        data_path = Path(__file__).resolve().parent.parent / "data" / "tickets.json"
        with open(data_path) as f:
            return json.load(f)

    def test_returns_dict(self, sample_tickets):
        result = compute_ticket_stats(sample_tickets)
        assert isinstance(result, dict)

    def test_contains_keyword_data(self, sample_tickets):
        result = compute_ticket_stats(sample_tickets)
        # Should expose some form of keyword/frequency data
        assert len(result) > 0

    def test_keyword_frequencies_are_counts(self, sample_tickets):
        result = compute_ticket_stats(sample_tickets)
        # Whichever key holds frequencies, values should be numeric
        freq_data = result.get("top_keywords") or result.get("keyword_frequencies") or {}
        assert all(isinstance(v, (int, float)) for v in freq_data.values())

    def test_handles_empty_list(self):
        result = compute_ticket_stats([])
        assert isinstance(result, dict)


# ──────────────────────────────────────────────────────────────
# 1) prepare_text
# ──────────────────────────────────────────────────────────────

class TestPrepareText:
    def test_combines_subject_and_body(self):
        result = prepare_text("Login issue", "I can't log in.")
        assert "Login issue" in result
        assert "I can't log in." in result

    def test_handles_null_subject(self):
        result = prepare_text(None, "Some body text")
        assert isinstance(result, str)
        assert len(result.strip()) > 0

    def test_handles_null_body(self):
        result = prepare_text("Just a subject", None)
        assert isinstance(result, str)
        assert len(result.strip()) > 0

    def test_handles_both_null(self):
        result = prepare_text(None, None)
        assert isinstance(result, str)
        # May be empty string — that's acceptable

    def test_handles_empty_strings(self):
        result = prepare_text("", "")
        assert isinstance(result, str)

    def test_strips_whitespace(self):
        result = prepare_text("  Hello  ", "  World  ")
        assert not result.startswith(" ")
        assert not result.endswith(" ")
        assert "  " not in result  # no double spaces in output

    def test_collapses_internal_whitespace(self):
        result = prepare_text("Test", "Lots   of    spaces   here")
        assert "   " not in result

    def test_long_input_is_bounded(self):
        long_body = "word " * 5000
        result = prepare_text("Subject", long_body)
        # Should be handled somehow — not necessarily truncated, but bounded
        assert isinstance(result, str)
        assert len(result) <= 10_000  # generous upper bound


# ──────────────────────────────────────────────────────────────
# 2) enrich_ticket
# ──────────────────────────────────────────────────────────────

class TestEnrichTicket:
    def test_returns_dict_with_required_keys(self):
        result = enrich_ticket("I can't log into my account")
        assert isinstance(result, dict)
        assert "intent" in result
        assert "summary" in result

    def test_intent_is_valid(self):
        result = enrich_ticket("I was overcharged on my bill")
        assert result["intent"] in VALID_INTENTS

    def test_summary_within_word_limit(self):
        result = enrich_ticket("The dashboard is showing a blank screen.")
        word_count = len(result["summary"].split())
        assert word_count <= MAX_SUMMARY_WORDS

    def test_summary_is_non_empty(self):
        result = enrich_ticket("Please cancel my subscription.")
        assert len(result["summary"].strip()) > 0

    def test_handles_empty_input(self):
        # Should not crash — may return "Other" or a fallback
        result = enrich_ticket("")
        assert isinstance(result, dict)
        assert "intent" in result
        assert "summary" in result


# ──────────────────────────────────────────────────────────────
# 3) validate_output
# ──────────────────────────────────────────────────────────────

class TestValidateOutput:
    def test_valid_output_passes(self):
        output = {"intent": "Billing", "summary": "Customer was overcharged."}
        result = validate_output(output)
        assert result["intent"] == "Billing"

    def test_rejects_invalid_intent(self):
        output = {"intent": "Refund", "summary": "Wants a refund."}
        with pytest.raises(ValueError, match="intent"):
            validate_output(output)

    def test_rejects_long_summary(self):
        long_summary = " ".join(["word"] * 35)
        output = {"intent": "Other", "summary": long_summary}
        with pytest.raises(ValueError, match="summary"):
            validate_output(output)

    def test_rejects_missing_keys(self):
        with pytest.raises(ValueError):
            validate_output({"intent": "Billing"})

    def test_rejects_non_dict(self):
        with pytest.raises(ValueError):
            validate_output("not a dict")

    def test_rejects_none(self):
        with pytest.raises(ValueError):
            validate_output(None)


# ──────────────────────────────────────────────────────────────
# 4) process_ticket (integration)
# ──────────────────────────────────────────────────────────────

class TestProcessTicket:
    def test_success_record_schema(self):
        ticket = {
            "id": "TKT-TEST",
            "subject": "Billing question",
            "body": "I was charged twice.",
            "created_at": "2025-01-15T10:00:00Z",
        }
        result = process_ticket(ticket)
        assert result["id"] == "TKT-TEST"
        assert result["status"] in ("success", "fail")
        assert "intent" in result
        assert "summary" in result
        assert "error_reason" in result

    def test_fail_record_does_not_crash(self):
        # Edge case: completely empty ticket
        ticket = {
            "id": "TKT-EMPTY",
            "subject": "",
            "body": "",
            "created_at": "2025-01-15T10:00:00Z",
        }
        result = process_ticket(ticket)
        # Should not raise — returns a result with status
        assert result["id"] == "TKT-EMPTY"
        assert result["status"] in ("success", "fail")


# ──────────────────────────────────────────────────────────────
# 5) run_pipeline + generate_report
# ──────────────────────────────────────────────────────────────

class TestPipeline:
    @pytest.fixture
    def sample_tickets(self):
        data_path = Path(__file__).resolve().parent.parent / "data" / "tickets.json"
        with open(data_path) as f:
            return json.load(f)

    def test_pipeline_returns_list(self, sample_tickets):
        results = run_pipeline(sample_tickets)
        assert isinstance(results, list)
        assert len(results) == len(sample_tickets)

    def test_all_results_have_required_keys(self, sample_tickets):
        results = run_pipeline(sample_tickets)
        required_keys = {"id", "created_at", "intent", "summary", "status", "error_reason"}
        for r in results:
            assert required_keys.issubset(r.keys()), f"Missing keys in {r['id']}"

    def test_report_is_non_empty_string(self, sample_tickets):
        results = run_pipeline(sample_tickets)
        report = generate_report(results)
        assert isinstance(report, str)
        assert len(report) > 50  # should contain meaningful content
