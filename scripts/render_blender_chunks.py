#!/usr/bin/env python3
"""Chunked, resumable headless Blender renders for one Short (v1.5.0).

Renders a .blend to a PNG sequence in frame chunks (default 100 frames per
chunk) by calling Blender headless. A chunk whose expected PNGs all exist
is skipped, so a crashed/overnight render resumes by re-running the command.
Each chunk is timed; the run prints sec/frame and a total estimate.

Examples:
    # plan + print commands only (safe on CPU-only machines):
    python3 scripts/render_blender_chunks.py --blend scene.blend \
        --start 1 --end 780 --chunk 100 --samples 256 --dry-run

    # real run (also applies scripts/blender_gpu_preset.py):
    python3 scripts/render_blender_chunks.py --blend scene.blend \
        --start 1 --end 780 --chunk 100 --samples 256 --out-dir frames

    # single still test first (GPU_SETUP.md §3/§7):
    python3 scripts/render_blender_chunks.py --blend scene.blend \
        --start 1 --end 5 --chunk 5 --samples 128 --out-dir stills

After rendering, mux with the existing repo steps:
    ffmpeg -y -framerate 30 -i frames/frame_%04d.png -i narration.mp3 \\
      -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest final.mp4
    python3 scripts/qa_video.py final.mp4 --out qa_report.md

This wrapper does not render anything itself and claims no photoreal result.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PRESET = ROOT / "scripts" / "blender_gpu_preset.py"


def chunk_ranges(start: int, end: int, size: int) -> list[tuple[int, int]]:
    return [(s, min(s + size - 1, end)) for s in range(start, end + 1, size)]


def expected_frames(out_dir: Path, start: int, end: int) -> list[Path]:
    return [out_dir / f"frame_{n:04d}.png" for n in range(start, end + 1)]


def chunk_complete(out_dir: Path, start: int, end: int) -> bool:
    return all(p.is_file() and p.stat().st_size > 0
               for p in expected_frames(out_dir, start, end))


def build_command(blender: str, blend: Path, out_dir: Path,
                  start: int, end: int, samples: int | None,
                  width: int, height: int, no_preset: bool) -> list[str]:
    cmd = [blender, "-b", str(blend)]
    if not no_preset and DEFAULT_PRESET.is_file():
        cmd += ["--python", str(DEFAULT_PRESET), "--",
                "--samples", str(samples or 256),
                "--width", str(width), "--height", str(height)]
    cmd += ["-o", str(out_dir / "frame_"), "-F", "PNG",
            "-s", str(start), "-e", str(end), "-a"]
    return cmd


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--blend", required=True, type=Path, help=".blend scene file")
    p.add_argument("--blender", default=None,
                   help="blender executable (default: blender on PATH)")
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, default=780,
                   help="last frame (780 = 26s at 30fps)")
    p.add_argument("--chunk", type=int, default=100, help="frames per chunk")
    p.add_argument("--out-dir", type=Path, default=Path("frames"))
    p.add_argument("--samples", type=int, default=256,
                   help="Cycles samples via blender_gpu_preset.py")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--no-preset", action="store_true",
                   help="do not apply blender_gpu_preset.py (scene keeps its own settings)")
    p.add_argument("--dry-run", action="store_true",
                   help="print commands and chunk plan; render nothing")
    p.add_argument("--force", action="store_true",
                   help="re-render even complete chunks")
    args = p.parse_args(argv)

    if args.start < 1 or args.end < args.start or args.chunk < 1:
        p.error("--start/--end/--chunk must satisfy 1 <= start <= end and chunk >= 1")
    if not args.blend.is_file():
        p.error(f"blend file not found: {args.blend}")

    blender = args.blender or shutil.which("blender") or "blender"
    chunks = chunk_ranges(args.start, args.end, args.chunk)
    total = args.end - args.start + 1
    print(f"blend={args.blend} frames={args.start}-{args.end} ({total} frames) "
          f"chunks={len(chunks)} size={args.chunk} out={args.out_dir} "
          f"samples={args.samples} blender={blender}")

    for i, (s, e) in enumerate(chunks, 1):
        cmd = build_command(blender, args.blend, args.out_dir, s, e,
                            args.samples, args.width, args.height, args.no_preset)
        done = chunk_complete(args.out_dir, s, e)
        print(f"[{i}/{len(chunks)}] frames {s}-{e}: "
              f"{'COMPLETE (skip; --force to redo)' if done and not args.force else 'queued'}")
        print("  " + " ".join(cmd))
        if args.dry_run:
            continue
        if done and not args.force:
            continue
        if shutil.which(blender) is None and not Path(blender).is_file():
            print(f"ERROR: blender executable not found: {blender} "
                  "(install Blender 4.2 LTS+ — see GPU_SETUP.md §2)", file=sys.stderr)
            return 2
        args.out_dir.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        proc = subprocess.run(cmd)
        elapsed = time.time() - t0
        n = e - s + 1
        print(f"  chunk done in {elapsed:.1f}s ({elapsed / n:.1f}s/frame, exit={proc.returncode})")
        if proc.returncode != 0:
            print(f"ERROR: chunk {s}-{e} failed (exit {proc.returncode}). "
                  "Fix GPU_SETUP.md issues, then re-run — complete chunks are skipped.",
                  file=sys.stderr)
            return proc.returncode or 1
        print(f"  est. total for {total} frames at this rate: "
              f"{elapsed / n * total / 60:.1f} min")

    if args.dry_run:
        print("dry-run: nothing rendered.")
    else:
        missing = [n for n in range(args.start, args.end + 1)
                   if not (args.out_dir / f"frame_{n:04d}.png").is_file()]
        print(f"done. missing frames: {len(missing)}"
              + (f" (first: {missing[:5]})" if missing else " — sequence complete"))
        print("mux: ffmpeg -y -framerate 30 -i "
              f"{args.out_dir}/frame_%04d.png -i narration.mp3 "
              "-c:v libx264 -pix_fmt yuv420p -c:a aac -shortest final.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
