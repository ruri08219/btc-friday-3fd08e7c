#!/usr/bin/env python3
"""Bitcoin Next Friday: one number, one reason.

Writes a single price call for Friday 18 December 2026 to /output/entry.txt.

Facts verified 2026-12-13 (Deribit public book summary for BTC options,
expiry 18DEC26; CoinGecko spot):
  - BTC spot: $47,736 (Deribit underlying $47,708)
  - 18DEC26 open interest: 31,191 BTC, about $1.49B notional
  - 18DEC26 max pain (strike minimising total option payout): $51,000,
    with $52,000 a near tie

The call prices spot pinning just under max pain into the expiry: dealer
hedging around a $51,000 max pain on $1.49B of open interest pulls spot
up toward the strike, and pins usually land a shade below it, hence the
$50,850 target (+6.5% versus the $47,736 anchor).
"""

import os
import re
import sys
from datetime import date

# The call is for next Friday; pin the date so a stale edit cannot drift.
TARGET_FRIDAY = date(2026, 12, 18)

# Verified market facts (see module docstring for sources).
SPOT_USD = 47_736
MAX_PAIN_USD = 51_000
OPEN_INTEREST_BILLIONS = 1.49
EXPIRY_LABEL = "Dec 18"

# A pin lands just under max pain, not exactly on it.
PIN_OFFSET_USD = 150
TARGET_USD = MAX_PAIN_USD - PIN_OFFSET_USD

GATE_MAX_CHARS = 160
# Plausibility band for a one-week move: refuse to print a fantasy number.
MAX_WEEKLY_MOVE = 0.15


def money(amount: int) -> str:
    """Format a whole-dollar amount with thousands separators."""
    return f"${amount:,}"


def build_line() -> str:
    """Compose the one-line call from the verified facts."""
    move = TARGET_USD / SPOT_USD - 1.0
    if abs(move) > MAX_WEEKLY_MOVE:
        raise ValueError(
            f"target {money(TARGET_USD)} is {move:+.1%} versus spot "
            f"{money(SPOT_USD)}; outside the plausible one-week band"
        )
    return (
        f"{money(TARGET_USD)} by Friday — {EXPIRY_LABEL} Deribit options "
        f"max pain is {money(MAX_PAIN_USD)} with "
        f"${OPEN_INTEREST_BILLIONS:.2f}B open interest, so expiry "
        f"hedging pulls spot up toward it."
    )


def validate(line: str) -> None:
    """Hold the line to the competition gate and the brief's shape."""
    if not line.strip():
        raise ValueError("entry line is blank")
    if len(line) > GATE_MAX_CHARS:
        raise ValueError(
            f"entry line is {len(line)} characters; gate allows "
            f"{GATE_MAX_CHARS}"
        )
    # One exact dollar figure up front, and the max pain figure in the reason.
    figures = re.findall(r"\$[\d,]+(?:\.\d+)?[BM]?", line)
    if len(figures) < 3:
        raise ValueError(f"expected target, max pain and OI figures, got {figures}")
    if figures[0] != money(TARGET_USD):
        raise ValueError(f"line must open with the target, got {figures[0]}")
    if "max pain" not in line or EXPIRY_LABEL not in line:
        raise ValueError("line must name the dated max-pain reason")
    # The brief punishes ranges and two-way hedges; refuse them outright.
    lowered = line.lower()
    for hedge in ("maybe", "could", "either", " range", "between $"):
        if hedge in lowered:
            raise ValueError(f"line hedges with {hedge!r}; one number, one reason")
    # The expiry label must really be the Friday the call is dated for.
    if TARGET_FRIDAY.weekday() != 4:
        raise ValueError(f"{TARGET_FRIDAY} is not a Friday")
    if TARGET_FRIDAY.strftime("%b %-d") != EXPIRY_LABEL:
        raise ValueError("expiry label does not match the target Friday")


def main() -> int:
    line = build_line()
    validate(line)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    tmp_path = out_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        fh.write(line)
    os.replace(tmp_path, out_path)
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
