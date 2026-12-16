#!/usr/bin/env python3
"""Render the 3 gate stills (hook / mechanism / payoff) with the scene builder.

GPU machine (the real photoreal check, GPU_SETUP.md S.7):

    python3 scripts/render_blender_stills.py --engine cycles --samples 128 \
        --width 1080 --height 1920 --out-dir stills

CPU script-execution proof only (NOT photoreal, NOT sem-to-sem):

    python3 scripts/render_blender_stills.py --engine eevee --samples 16 \
        --width 360 --height 640 --device cpu --out-dir /dev/shm/poh-proof

Resumable: a beat whose PNG already exists (non-empty) is skipped unless
--force. --dry-run prints the exact Blender commands and renders nothing.
Each still is timed. After rendering, score the stills frame-by-frame vs a
Professor Of How reference with scripts/score_poh_stills.py (or
examples/poh-match-score-sheet.md); if materials/light score < 7
do NOT start a full render. This runner renders stills only; it claims no
photoreal result.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time

BEATS = ("hook", "mechanism", "payoff")
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENE_SCRIPT = os.path.join(REPO_ROOT, "scripts", "blender_microwave_scene.py")


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine", choices=("eevee", "cycles"), default="cycles")
    p.add_argument("--samples", type=int, default=None,
                   help="default: 128 for cycles, 32 for eevee")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--device", choices=("optix", "cuda", "cpu"), default="optix")
    p.add_argument("--beats", nargs="+", choices=BEATS, default=list(BEATS))
    p.add_argument("--out-dir", default="stills")
    p.add_argument("--blender", default="blender")
    p.add_argument("--blend-out-dir", default=None,
                   help="also save one .blend per beat into this directory")
    p.add_argument("--hide-text", action="store_true",
                   help="hide 3D text objects (typeset in post instead)")
    p.add_argument("--force", action="store_true", help="re-render existing stills")
    p.add_argument("--dry-run", action="store_true", help="print commands; render nothing")
    return p.parse_args()


def build_command(args, beat, out_png):
    samples = args.samples
    if samples is None:
        samples = 128 if args.engine == "cycles" else 32
    cmd = [args.blender, "-b", "--factory-startup",
           "--python", SCENE_SCRIPT, "--",
           "--beat", beat, "--engine", args.engine,
           "--samples", str(samples),
           "--width", str(args.width), "--height", str(args.height),
           "--out", out_png]
    if args.engine == "cycles":
        cmd += ["--preset", "--device", args.device]
    if args.blend_out_dir:
        cmd += ["--blend-out", os.path.join(args.blend_out_dir, beat + ".blend")]
    if args.hide_text:
        cmd.append("--hide-text")
    return cmd


def main():
    args = parse_args()
    if not os.path.exists(SCENE_SCRIPT):
        print("scene builder not found:", SCENE_SCRIPT, file=sys.stderr)
        return 2
    if not args.dry_run and shutil.which(args.blender) is None:
        print("blender executable not found on PATH:", args.blender, file=sys.stderr)
        return 2
    os.makedirs(args.out_dir, exist_ok=True)
    if args.blend_out_dir:
        os.makedirs(args.blend_out_dir, exist_ok=True)
    failures = []
    for beat in args.beats:
        out_png = os.path.join(args.out_dir, beat + ".png")
        if (not args.force and os.path.exists(out_png)
                and os.path.getsize(out_png) > 0):
            print("skip (exists):", out_png)
            continue
        cmd = build_command(args, beat, out_png)
        print("+", " ".join(cmd))
        if args.dry_run:
            continue
        started = time.time()
        proc = subprocess.run(cmd)
        elapsed = time.time() - started
        ok = (proc.returncode == 0 and os.path.exists(out_png)
              and os.path.getsize(out_png) > 0)
        print("%s %s (%.1fs)" % ("OK " if ok else "FAIL", beat, elapsed))
        if not ok:
            failures.append(beat)
    if args.dry_run:
        print("dry-run: nothing rendered")
        return 0
    if failures:
        print("failed beats:", ", ".join(failures))
        return 1
    print("all stills rendered into", args.out_dir)
    print("next: score them with scripts/score_poh_stills.py "
          "(materials/light < 7 = do not start a full render)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
