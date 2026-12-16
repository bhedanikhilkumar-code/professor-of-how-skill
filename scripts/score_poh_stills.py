#!/usr/bin/env python3
"""Score 3-still renders on the 7 POH parameters and apply the gate rule.

Example (CPU Eevee proof scores must stay honest -- low numbers are fine):

    python3 scripts/score_poh_stills.py --label "CPU Eevee proof 360x640" \
        --hook 4 --materials-light 3 --camera 5 --labels 4 --captions 4 \
        --pacing 3 --colour 5 --out /dev/shm/poh-proof/scores.md

Gate: if materials/light < 7, print GATE FAIL and exit 2 -- fix the
scene/materials and re-render stills; do NOT start a full render.
Exit 0 = gate pass. Exit 3 = incomplete scores. Scores must be 0-10.
"""
from __future__ import annotations

import argparse
import sys

PARAMS = [
    ("hook", "(a) Hook / first frame"),
    ("materials-light", "(b) Materials / light"),
    ("camera", "(c) Camera"),
    ("labels", "(d) Labels / callouts"),
    ("captions", "(e) Captions / typography"),
    ("pacing", "(f) Pacing / cuts / transitions"),
    ("colour", "(g) Colour / contrast / background"),
]


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--label", default="render under test")
    p.add_argument("--out", default=None, help="also write a filled Markdown sheet here")
    p.add_argument("--notes", default="")
    for key, _label in PARAMS:
        p.add_argument("--" + key, type=int, default=None,
                       help="0-10 score for " + key)
    return p.parse_args()


def main():
    args = parse_args()
    scores = {}
    for key, _label in PARAMS:
        value = getattr(args, key.replace("-", "_"))
        if value is not None and not 0 <= value <= 10:
            print("score out of range 0-10:", key, value, file=sys.stderr)
            return 3
        scores[key] = value
    missing = [key for key, value in scores.items() if value is None]
    lines = ["# POH 3-still score sheet", "",
             "Render under test: " + args.label, "",
             "| Parameter | Score (0-10) |", "|---|---:|"]
    for key, label in PARAMS:
        lines.append("| %s | %s |" % (label, scores[key] if scores[key] is not None else ""))
    if args.notes:
        lines += ["", "Notes: " + args.notes]
    if missing:
        lines += ["", "Incomplete: missing " + ", ".join(missing)]
        print("\n".join(lines))
        print("INCOMPLETE: give all 7 scores (0-10).")
        return 3
    avg = sum(scores.values()) / len(scores)
    lines += ["", "Average: %.1f / 10" % avg]
    gate_pass = scores["materials-light"] >= 7
    if gate_pass:
        lines.append("GATE PASS: materials/light >= 7 -- a full render may be considered.")
    else:
        lines.append("GATE FAIL: materials/light < 7 -- fix scene/materials/lighting "
                     "and re-render the 3 stills. Do NOT start a full render.")
    lines.append("A photoreal/sem-to-sem claim additionally needs the finished video "
                 "to pass the same check frame-by-frame plus user confirmation.")
    text = "\n".join(lines) + "\n"
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote", args.out)
    return 0 if gate_pass else 2


if __name__ == "__main__":
    sys.exit(main())
