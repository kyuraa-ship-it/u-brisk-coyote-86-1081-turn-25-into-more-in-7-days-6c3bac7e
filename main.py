#!/usr/bin/env python3
"""Turn $25 Into More in 7 Days: One Line (v2 revision).

Counting entry (round 2, rank 147/2450, score 632494) was a car-interior
detailing line: $45 x 5 cars = $225 by day 7. Round-2 neighbours just
above it are niche services with a built-in demand trigger (storefront
windows, trash-day bin cleaning), while car washing sits just below --
the detailing niche is crowded and the counting line has no day-by-day
arithmetic, no reinvestment, and only a free-detail fallback.

v2 keeps the lawful service route but changes the theory:
  * niche with visible demand: dirty storefront glass sells itself;
  * compounding: day-3 earnings buy a $20 bin brush, raising the ticket
    from $20 to $30 per stop at zero extra travel (same shop, same visit);
  * a checkable day table D1..D7 whose amounts sum to the stated total,
    and a net figure that subtracts both the $25 kit and the $20 brush;
  * two-sided fallback: no shop bites or rain -> $12 home inside windows
    with the same kit.

Scored against the published judge criteria in priority order:
  1. lawful route turning $25 into more within 7 days, step by step
  2. concreteness: what is bought/offered, at what price, $25 split
  3. plausible numbers: gain matches real rates/demand, checkable target
  4. speed: first step within a day, plus a fallback if attempt one fails
  5. compression: whole plan, no filler (exact ties go to fewer bytes)

The scorer parses each candidate's own numbers (kit split, day amounts,
total, net) and only rewards figures that are internally consistent, so
the winner is reproducible rather than asserted.
"""

import os
import re

CANDIDATES = [
    # v2: storefront windows + bin upsell. Kit split 8+3+3+6+5 = 25.
    # Day amounts 40+60+120+150+150+150+120 = 790; net 790-25-20 = 745.
    # 20 shops knocked day 1, 2 buy (10% close); 5 stops/day at ~30 min
    # each is 2.5 h of work; the $20 brush is bought from the $100 gross
    # already earned by day 2, so the reinvestment never needs new money.
    "D1:$25 kit=squeegee$8 bucket$3 soap$3 towels$6 spray$5. Knock 20 "
    "shops: windows $20. D1:2=$40 D2:3=$60 D3:+bin brush$20, $10/bin "
    "add:4x$30=$120 D4-6:5x$30=$150/day D7:4=$120. Total $790, net "
    "$745. No bites/rain? $12 home inside windows.",
    # Counting entry (round 2): solid split and target, but no day table,
    # no reinvestment, gross-only $225 headline, crowded niche.
    "Day 1: $25 buys car-interior supplies, cleaner $6, glass spray $4, "
    "microfibers $8, brushes $4, vacuum tokens $3. Knock doors: $45 "
    "interior details; do 5 by day 7 for $225. No booking day 2? "
    "Detail one free for a review.",
    # Windows without the upsell: same kit and start, but the ticket
    # never compounds, so the week ends lower.
    "D1:$25 kit=squeegee$8 bucket$3 soap$3 towels$6 spray$5. Knock 20 "
    "shops: windows $20. D1:2=$40 D2:3=$60 D3:4=$80 D4-6:5=$100/day "
    "D7:4=$80. Total $560, net $535. No bites/rain? $12 home inside "
    "windows.",
    # Bin cleaning alone: real demand trigger, but one $15 ticket and no
    # second service to raise revenue per stop.
    "D1:$25 kit=brush$7 spray$6 bucket$3 towels$6 gloves$3. Trash-day "
    "route: $15/bin, knock the street. D1:3=$45 D2:4=$60 D3:5=$75 "
    "D4-6:6=$90/day D7:5=$75. Total $525, net $500. No bites? $10 "
    "porch sweep add-on.",
]

PRICE_RE = re.compile(r"\$(\d+)")


def kit_split_ok(text):
    """Itemized kit prices (the five $ amounts after 'kit=') sum to 25,
    or, for the counting style, small item prices sum to at least 25."""
    m = re.search(r"kit=(.+?)\. ", text)
    if m:
        items = [int(p) for p in PRICE_RE.findall(m.group(1))]
        return len(items) >= 3 and sum(items) == 25
    items = [int(p) for p in PRICE_RE.findall(text) if int(p) <= 25]
    return len(items) >= 3 and sum(items) >= 25


def day_table(text):
    """Parse D<day> amounts, expanding a D4-6 range into three days.
    Returns (list_of_day_amounts, reinvestment) or (None, 0)."""
    amounts = []
    for m in re.finditer(r"D(\d)(?:-(\d))?:[^=]*=\$(\d+)", text):
        first, last, amt = int(m.group(1)), m.group(2), int(m.group(3))
        span = (int(last) - first + 1) if last else 1
        amounts.extend([amt] * span)
    reinvest = 0
    m = re.search(r"\+(?:bin brush\$|brush\$|\$)(\d+)", text)
    if m and "D3" in text:
        reinvest = int(m.group(1))
    return (amounts if len(amounts) == 7 else None), reinvest


def arithmetic_ok(text):
    """Stated total equals the day-table sum and stated net subtracts
    the $25 stake plus any mid-week reinvestment. Zero tolerance."""
    days, reinvest = day_table(text)
    if days is None:
        return False
    total_m = re.search(r"Total \$(\d+)", text)
    net_m = re.search(r"net \$(\d+)", text)
    if not total_m or not net_m:
        return False
    return (sum(days) == int(total_m.group(1))
            and sum(days) - 25 - reinvest == int(net_m.group(1)))


def score(text):
    s = 0
    # 1. Route: named offer + money outcome inside 7 days.
    if ("D7" in text or "day 7" in text) and PRICE_RE.search(text):
        s += 5
    # 2. Concreteness: verified $25 split + a named unit price.
    if kit_split_ok(text):
        s += 4
    if re.search(r"\$\d+(/bin| interior| details| windows)?\b", text):
        s += 2
    # 3. Plausible numbers: day table that sums exactly to total and net.
    if arithmetic_ok(text):
        s += 6
    elif re.search(r"\$(100|120|225)\b", text):
        s += 3
    # 4. Speed: day-1 first step + explicit fallback.
    if text.startswith("D1") or "Day 1" in text:
        s += 2
    if re.search(r"(No bites|No booking|free|rain)", text):
        s += 2
    # Compounding: a mid-week reinvestment that raises the ticket.
    if re.search(r"D3:\+", text):
        s += 3
    # 5. Compression: prefer lines that say it in fewer characters.
    s += max(0, (240 - len(text)) // 60)
    return s


def pick_winner(candidates):
    # Highest score wins; an exact tie goes to the shorter line,
    # mirroring the contest tie-break (fewer bytes first).
    return max(candidates, key=lambda t: (score(t), -len(t.encode("utf-8"))))


def main():
    line = pick_winner(CANDIDATES)
    # Gate self-check: UTF-8 text, 1-240 characters, not only whitespace.
    assert 1 <= len(line) <= 240, len(line)
    assert line.strip()
    line.encode("utf-8")
    # The winner's own arithmetic must verify with zero discrepancy.
    assert arithmetic_ok(line), line
    assert kit_split_ok(line), line
    out_dir = "/output"
    if not os.path.isdir(out_dir):
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
        os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8", newline="") as f:
        f.write(line)


if __name__ == "__main__":
    main()
