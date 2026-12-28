from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

@dataclass(frozen=True)
class Alert:
    user: str
    from_country: str
    to_country: str
    minutes_apart: float


def _parse_ts(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ValueError("ts must be ISO-8601 string")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def run_detection(events_path: Path, bad_events_path: Path, window_minutes: int = 10) -> list[Alert]:
    valid_events: list[tuple[datetime, str, str]] = []
    bad_lines: list[str] = []

    for raw_line in events_path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue

        try:
            obj = json.loads(raw_line)
            if not isinstance(obj, dict):
                raise ValueError("event must be JSON object")

            user = obj["user"]
            country = obj["country"]

            if not (isinstance(user, str) and isinstance(country, str) and user and country):
                raise ValueError("missing user or country")

            ts = _parse_ts(obj["ts"])
            valid_events.append((ts, user, country))
        except Exception:
            bad_lines.append(raw_line)

    bad_events_path.write_text("\n".join(bad_lines) + ("\n" if bad_lines else ""), encoding="utf-8")

    valid_events.sort(key=lambda item: item[0])

    last_by_user: dict[str, tuple[datetime, str]] = {}
    alerts: list[Alert] = []

    for ts, user, country in valid_events:
        prev = last_by_user.get(user)
        if prev is not None:
            prev_ts, prev_country = prev
            delta_minutes = (ts - prev_ts).total_seconds() / 60.0

            if country != prev_country and 0 <= delta_minutes <= window_minutes:
                alerts.append(
                    Alert(
                        user=user,
                        from_country=prev_country,
                        to_country=country,
                        minutes_apart=round(delta_minutes, 2)
                    )
                )
        last_by_user[user] = (ts, country)

    return alerts

if __name__ == "__main__":
    base = Path(__file__).parent
    alerts = run_detection(base / "events.jsonl", base / "bad_events.jsonl")
    print(f"Alerts ({len(alerts)}):")
    for alert in alerts:
        print(f"    - {alert.user}: {alert.from_country} -> {alert.to_country} in {alert.minutes_apart}")

    bad_count = sum(1 for line in (base / "bad_events.jsonl").read_text(encoding="utf-8").splitlines() if line.strip())
    print(f"DLQ bad events: {bad_count}")
