"""
LLM Mini-Pipeline — Support Ticket Enrichment
================================================

Your task: implement the functions below to build a working pipeline that
cleans, enriches, validates, stores, and reports on support tickets.

Read INSTRUCTIONS.md for full details. The test suite in tests/ will help
you verify your implementation as you go.

You may use: Python stdlib, pandas, pydantic, requests, scikit-learn.
"""

from __future__ import annotations

import json
import time
import logging
from pathlib import Path
from typing import Any
from collections import Counter
import numpy as np

# ──────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────

VALID_INTENTS = [
    "Billing",
    "Technical Issue",
    "Account Access",
    "Cancellation",
    "General Inquiry",
    "Other",
]

MAX_SUMMARY_WORDS = 30
MAX_INPUT_CHARS = 2000  # Suggested limit — you decide how to handle overflow
MAX_RETRIES = 1

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────
# 0) Dataset statistics
# ──────────────────────────────────────────────────────────────


def compute_ticket_stats(tickets: list[dict]) -> dict:
    """Analyse the raw ticket dataset and return a stats dict for use as LLM context.

    Requirements:
    - Compute word/phrase frequencies across all ticket subjects and bodies
    - Return a dict summarising the most common signals in the dataset
    - Handle missing / null fields gracefully
    - The returned dict will be passed as `context` to enrich_ticket()

    Example shape (design your own — document your choices):
        {
            "top_keywords": {"login": 12, "invoice": 7, "password": 5, ...},
            "total_tickets": 40,
            "avg_text_length": 145.3,
        }
    """
    # TODO: implement

    full_subjects = []
    full_avg_lengths = []
    total_tickets = len(tickets)
    for i in range(total_tickets):
        df = tickets[i]
        df_length = len(df)
        df_subject = df["subject"]
        

        try:
            df_subject_parsed = str.split(df_subject)
        except:
            continue

        full_subjects.extend(df_subject_parsed)
        full_avg_lengths.append(df_length)

    top_keywords = Counter(full_subjects)

    avg_text_length = sum(full_avg_lengths) / len(full_avg_lengths)

    final_dictionary = {"top_keywords": top_keywords, "total_tickets": total_tickets, "avg_text_length" : avg_text_length}

    print(final_dictionary)

    # raise NotImplementedError


# ──────────────────────────────────────────────────────────────
# 1) Text preparation
# ──────────────────────────────────────────────────────────────


def prepare_text(subject: str | None, body: str | None) -> str:
    """Combine subject + body into a single cleaned text field.

    Requirements:
    - Handle missing / null / empty values for either field
    - Strip leading/trailing whitespace, collapse internal whitespace
    - Handle long inputs (truncate or chunk — document your choice)

    Returns:
        Cleaned text string, ready for LLM inference.
    """

    if subject is None:
        subject_string = ""
    else:
        subject_string = subject.strip()
        

    if body is None:
        body_string = ""
    else:
        body_string = body.strip()

    full_string = np.concatenate(subject_string," ",body_string)
    full_string_truncated = full_string[:50]

    return full_string_truncated

    # TODO: implement
    #raise NotImplementedError


# ──────────────────────────────────────────────────────────────
# 2) LLM inference layer
# ──────────────────────────────────────────────────────────────


def enrich_ticket(text: str, context: dict | None = None) -> dict[str, str]:
    """Call an LLM (or mock) to classify intent and summarise the ticket.

    Args:
        text:    cleaned ticket text from prepare_text()
        context: optional stats dict from compute_ticket_stats(); if provided,
                 inject relevant signals into the prompt to improve classification

    Returns:
        {"intent": <str>, "summary": <str>}

    Options (pick one and document your choice):
      A) Ollama with a local model (e.g. llama3.1:8b, mistral:7b)
         - Endpoint: POST http://localhost:11434/api/generate
      B) OpenAI-compatible API
      C) Mock / deterministic placeholder logic

    The function signature must stay the same regardless of backend.
    """
    # TODO: implement
    raise NotImplementedError


# ──────────────────────────────────────────────────────────────
# 3) Output validation + error handling
# ──────────────────────────────────────────────────────────────


def validate_output(result: Any) -> dict[str, str]:
    """Validate that an enrichment result conforms to the expected schema.

    Checks:
    - result is a dict with keys "intent" and "summary"
    - intent is in VALID_INTENTS
    - summary is <= MAX_SUMMARY_WORDS words

    Returns:
        The validated dict (may be normalised).

    Raises:
        ValueError with a descriptive message if validation fails.
    """
    # TODO: implement
    raise NotImplementedError


# ──────────────────────────────────────────────────────────────
# 4) Pipeline orchestration
# ──────────────────────────────────────────────────────────────


def process_ticket(ticket: dict) -> dict:
    """Process a single ticket end-to-end with retry and error handling.

    Steps:
        1. prepare_text()
        2. enrich_ticket()  (with up to MAX_RETRIES on failure)
        3. validate_output()
        4. Return a result record (see output schema below)

    Output record schema:
        {
            "id":           str,
            "created_at":   str,
            "intent":       str | None,
            "summary":      str | None,
            "status":       "success" | "fail",
            "error_reason": str | None,
            "latency_ms":   float | None,
        }
    """
    # TODO: implement
    raise NotImplementedError


def run_pipeline(tickets: list[dict]) -> list[dict]:
    """Run the full pipeline over a list of tickets.

    Steps:
        1. Call compute_ticket_stats(tickets) once to build the context dict
        2. Pass that context through to enrich_ticket() for each ticket
        3. Return list of result records from process_ticket()
    """

    compute_ticket_stats(tickets)

    # TODO: implement
    # raise NotImplementedError


# ──────────────────────────────────────────────────────────────
# 5) Evaluation report
# ──────────────────────────────────────────────────────────────


def generate_report(results: list[dict]) -> str:
    """Produce a summary report from pipeline results.

    Must include at least:
    - Total tickets processed
    - % successful enrichments
    - Intent distribution (counts)
    - Count of failures with top failure reasons

    Optional:
    - Avg / p95 latency
    - Sample of 5 enriched rows

    Returns:
        A formatted string (printed or logged).
    """
    # TODO: implement
    raise NotImplementedError


# ──────────────────────────────────────────────────────────────
# Entrypoint
# ──────────────────────────────────────────────────────────────


def main() -> None:
    data_path = Path(__file__).resolve().parent.parent / "data" / "tickets.json"
    with open(data_path) as f:
        tickets = json.load(f)

    results = run_pipeline(tickets)

    # Save structured output
    output_path = Path(__file__).resolve().parent.parent / "data" / "results.json"
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)

    # Print report
    report = generate_report(results)
    print(report)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
