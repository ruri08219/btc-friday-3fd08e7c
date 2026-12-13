#!/usr/bin/env python3
"""Bitcoin Next Friday: One Number, One Reason.

Writes one line to /output/entry.txt: a single exact Bitcoin USD price
for Friday 18 December 2026, with the one concrete reason behind it.

The call, in brief: spot was $47,734 on the morning of Sunday
13 December 2026 (CoinGecko). The Deribit weekly options expiry that
settles at 08:00 UTC on Friday 18 December carries about $1.5B of
open interest with max pain at $52,000, and BlackRock's IBIT monthly
options expire the same day. Expiry hedging tends to pull spot toward
max pain into the print, so the line calls $51,150 for Friday: just
under max pain, about 7% above spot, a strategist-plausible move for
a week that already bounced about 13.6% off the early-December low.
"""

import os

LINE = (
    "$51,150 by Friday \u2014 Dec 18 options max pain sits at $52,000 "
    "on $1.5B of weekly open interest, so expiry hedging pulls spot "
    "up toward it."
)


def main() -> None:
    if not 1 <= len(LINE) <= 160:
        raise ValueError("entry line must be 1-160 characters")
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(LINE)


if __name__ == "__main__":
    main()
