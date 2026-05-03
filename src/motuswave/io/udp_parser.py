"""Parser for legacy DAS UDP frames."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UDPFrame:
    """Parsed legacy UDP frame: channel, timestamp and integer counts."""

    channel: str
    timestamp: float | None
    values: list[int]


def parse_legacy_udp_frame(payload: bytes | str) -> UDPFrame:
    """Parse frames like ``{'EHZ', timestamp, v1, v2, ...}``."""

    text = payload.decode("utf-8").strip() if isinstance(payload, bytes) else payload.strip()
    if not (text.startswith("{") and text.endswith("}")):
        raise ValueError("UDP frame must be enclosed in braces")
    parts = [part.strip().strip("'\"") for part in text[1:-1].split(",")]
    if len(parts) < 3:
        raise ValueError("UDP frame requires channel, timestamp and at least one value")
    timestamp: float | None
    try:
        timestamp = float(parts[1])
    except ValueError:
        timestamp = None
    return UDPFrame(channel=parts[0], timestamp=timestamp, values=[int(value) for value in parts[2:]])
