# Mini Detector (v0.1)

A minimal, local **Detection-as-Code** prototype that demonstrates core security telemetry concepts—**ingestion, validation, dead-letter queue (DLQ) routing, deterministic rule evaluation, and unit testing**—without cloud infrastructure or heavy dependencies.

## What It Does

* **Validates & parses** JSONL login events (`events.jsonl`).
* **Routes malformed records** (invalid JSON, missing fields, bad timestamps) to a DLQ file (`bad_events.jsonl`) instead of crashing.
* **Detects impossible travel:** Flags a user who logs in from two different countries within a configurable time window (default: 10 minutes).
* **Sorts events by timestamp** before evaluation so out-of-order logs do not break window checks.

## Project Structure

```text
mini-detector/
├── events.jsonl     # Sample login events (normal, suspicious, and malformed)
├── detect.py        # Event parser, DLQ writer, and impossible-travel rule
├── test_detect.py   # Unit tests covering detection logic and DLQ behavior
├── requirements.txt # Optional Python dependencies (e.g., pytest)
├── .gitignore       # Ignores caches, virtualenvs, secrets, and local DLQ outputs
└── README.md
```

## Quick Start

### 1. Run the Detector
```powershell
python detect.py
```

Example output:
```text
Alerts (1):
  - alice: RO -> DE in 2.0m
DLQ bad events: 2
```

### 2. Run the Tests

Using Python's built-in `unittest` (no extra installs required):
```powershell
python -m unittest discover -v
```

Or, if using a virtual environment with `pytest`:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
pytest -q
```

## Known Edge Cases (v0.1)

* **State overwrite:** `last_by_user` currently stores only the most recent event per user, so rapid back-and-forth logins (`RO -> DE -> RO`) can trigger repeated or unexpected transitions depending on windowing rules.
* **Exact duplicate events:** Replayed/retried lines with identical payloads are not yet deduplicated via an idempotency key.

## Next Steps

1. Add a second rule (e.g., repeated failed logins or anomalous URL bursts).
2. Move rule thresholds into a YAML configuration file.
3. Add a simple enrichment cache (e.g., known-bad domains or IP/ASN metadata).
4. Add a replay report comparing precision, recall, and false positives across rule edits.