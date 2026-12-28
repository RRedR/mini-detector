from pathlib import Path
from detect import run_detection


def test_impossible_travel_and_dlq(tmp_path: Path) -> None:
    events = tmp_path / "events.jsonl"
    dlq = tmp_path / "bad_events.jsonl"
    events.write_text(
        "\n".join([
            '{"user": "alice", "country": "RO", "ts": "2026-12-27T10:00:00Z"}',
            '{"user": "alice", "country": "DE", "ts": "2026-12-27T10:06:00Z"}',
            '{"user": "bob", "country": "US", "ts": "2026-12-27T10:01:00Z"}',
            '{"user": "bob", "country": "GB", "ts": "2026-12-27T10:45:00Z"}',
            '{"user": "bad"}',
        ]) + "\n",
        encoding="utf-8",
    )

    alerts = run_detection(events, dlq, window_minutes=10)

    assert len(alerts) == 1
    assert alerts[0].user == "alice"
    assert alerts[0].from_country == "RO"
    assert alerts[0].to_country == "DE"

    bad_lines = dlq.read_text(encoding="utf-8").splitlines()
    assert bad_lines == ['{"user": "bad"}']
