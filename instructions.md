# Stage 2 — Technical Exercise: LLM Mini-Pipeline

**Time:** ~60–90 minutes (pair-programming via Live Share)

---

## Context

You are building a lightweight AI capability to help a customer support team process incoming tickets faster. You've been given a dataset of 40 support tickets in `data/tickets.json`.

Your job: implement a pipeline that cleans, enriches, validates, stores, and reports on these tickets.

---

## Getting Started

1. **Open in the devcontainer** — VS Code should prompt you automatically. This gives you Python 3.11 and all dependencies pre-installed.
2. **Run the tests** to see what's expected:
   ```bash
   python -m pytest tests/ -v
   ```
   All tests will fail initially — your goal is to make them pass.
3. **Implement the functions** in `src/pipeline.py` (look for `# TODO` markers).
4. **Run the pipeline** when ready:
   ```bash
   python -m src.pipeline
   ```

---

## What to Implement

All work goes in **`src/pipeline.py`**. The function signatures are already defined — don't change them.

### 0) `compute_ticket_stats(tickets) -> dict`
- Analyse the full list of raw tickets **before** any LLM calls
- Compute word/phrase frequencies across all `subject` and `body` fields
- Return a dict summarising the most common signals — design the shape yourself and document your choices
- Handle missing / null fields gracefully
- This dict will be passed as `context` to `enrich_ticket()` to prime the LLM with dataset-level signals
- Hint: `from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS` gives you a ready-made stopword set

### 1) `prepare_text(subject, body) -> str`
- Combine subject + body into a single text field
- Handle missing / null / empty values
- Strip and collapse whitespace
- Handle long inputs (truncate or chunk — briefly explain your choice)

### 2) `enrich_ticket(text, context=None) -> dict`
- Return `{"intent": str, "summary": str}`
- Intent must be one of: `Billing`, `Technical Issue`, `Account Access`, `Cancellation`, `General Inquiry`, `Other`
- Summary: max 30 words, factual, grounded in the text

- If `context` is provided (the stats dict from `compute_ticket_stats`), inject the relevant signals into the prompt — e.g. *"Common topics in this dataset: login (12), invoice (7)…"*

**LLM backend options (pick one):**

| Option | Details |
|--------|---------|
| **A. Ollama (preferred if hardware allows)** | Install Ollama, pull a small model (`ollama pull llama3.1:8b` or `mistral`), call `POST http://localhost:11434/api/generate` |
| **B. API** | Use any OpenAI-compatible API with your own key |
| **C. Mock** | Deterministic placeholder logic — totally fine, the pipeline design matters more |

### 3) `validate_output(result) -> dict`
- Verify result is a dict with `intent` and `summary` keys
- Intent must be in the allowed list
- Summary must be ≤ 30 words
- Raise `ValueError` with a clear message on failure

### 4) `process_ticket(ticket) -> dict`
- Orchestrate: prepare → enrich → validate
- Retry once on failure (max 1 retry)
- Never crash — return a structured failure record with `error_reason`
- Measure and record `latency_ms`

### 5) `run_pipeline(tickets) -> list[dict]`
- Call `compute_ticket_stats(tickets)` **once** before the per-ticket loop
- Pass the resulting context through to `enrich_ticket()` for every ticket
- Return list of result records

### 6) `generate_report(results) -> str`
- % successful enrichments
- Intent distribution
- Failure count + top reasons
- Optional: latency stats, sample rows

---

## Output Schema

Each result record should look like:

```json
{
  "id": "TKT-001",
  "created_at": "2025-01-15T09:23:00Z",
  "intent": "Account Access",
  "summary": "User unable to log in despite multiple password resets.",
  "status": "success",
  "error_reason": null,
  "latency_ms": 342.5
}
```

---

## What We're Looking For

| Area | What matters |
|------|-------------|
| **Code quality** | Clean functions, readable, well-structured |
| **Robustness** | Null handling, validation, retries, no crashes |
| **Engineering thinking** | Logging, determinism, trade-off awareness |
| **Communication** | Talk through your decisions as you code |

We care about *how you think* more than a perfect solution. Partial is fine — tell us what you'd do next.

---

## Trade-offs to Consider

These are discussion points — address them in code comments or conversation:

- **Truncation vs chunking** for long inputs
- **Batching** — would you batch LLM calls in production? How?
- **Caching** — when would it help?
- **Retry strategy** — exponential backoff? Circuit breaker?
- **Async** — would you make this async in production?
- **Context injection** — does pre-computed keyword context actually improve classification? How would you measure it? What's the risk of overfitting the prompt to this specific dataset?

---

## Optional Extras (if time permits)

- Add `request_id` / trace ID to results
- Implement confidence scoring
- Add structured logging with correlation IDs
- Write additional edge-case tests
- Add a Pydantic model for the output schema

Good luck!
