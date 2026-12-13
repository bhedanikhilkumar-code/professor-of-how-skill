#!/usr/bin/env python3
"""Apply the v1.5.0 GPU Cycles preset to the scene Blender opened.

Run inside Blender (headless or GUI scripting), *after* the .blend loads:

    blender -b scene.blend --python scripts/blender_gpu_preset.py -- --samples 256

Options (after `--`):
    --samples N        Cycles max samples (default 256; use 128 for still tests)
    --width N          render width  (default 1080)
    --height N         render height (default 1920)
    --fps N            frame rate    (default 30)
    --adaptive-threshold F  (default 0.01)
    --device {optix,cuda,cpu}  preferred GPU backend (default optix, falls back)

What it sets (see GPU_SETUP.md §4): Cycles GPU device (OptiX preferred),
adaptive sampling, OpenImageDenoise, sane light-path bounces, caustics off,
AgX view transform (Filmic fallback), Blackman-Harris pixel filter,
persistent data on, PNG output. Every property is set defensively so older
or newer Blender builds degrade gracefully instead of crashing.
No photoreal result is claimed by this script — it only configures settings.
"""
from __future__ import annotations

import argparse
import sys


def _parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--samples", type=int, default=256)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--adaptive-threshold", type=float, default=0.01)
    p.add_argument("--device", choices=("optix", "cuda", "cpu"), default="optix")
    return p.parse_args(argv)


def _set(obj, name, value) -> bool:
    """Set attribute/enum if it exists on this Blender build; report success."""
    try:
        setattr(obj, name, value)
        return True
    except Exception:
        return False


def main() -> None:
    import bpy  # only available inside Blender

    args = _parse_args()
    scene = bpy.context.scene
    cycles = scene.cycles

    # --- GPU device: prefer the requested backend, fall back gracefully ---
    prefs = bpy.context.preferences
    addons = getattr(prefs, "addons", None)
    cyc_prefs = None
    if addons is not None and "cycles" in addons:
        cyc_prefs = addons["cycles"].preferences
    if cyc_prefs is not None and args.device != "cpu":
        order = ["OPTIX", "CUDA"] if args.device == "optix" else ["CUDA", "OPTIX"]
        enabled = False
        for backend in order:
            try:
                _set(cyc_prefs, "compute_device_type", backend)
                cyc_prefs.get_devices()
                devices = [d for d in cyc_prefs.devices if d.type == backend]
                for dev in devices:
                    dev.use = True
                if devices:
                    enabled = True
                    print(f"[gpu_preset] {backend} device(s) enabled: "
                          f"{[d.name for d in devices]}")
                    break
            except Exception as exc:  # pragma: no cover - depends on driver
                print(f"[gpu_preset] {backend} unavailable ({exc}); trying next")
        if not enabled:
            print("[gpu_preset] WARNING: no GPU device enabled — "
                  "check driver + Preferences > System (GPU_SETUP.md §2)")
    _set(cycles, "device", "CPU" if args.device == "cpu" else "GPU")

    # --- Cycles quality preset (GPU_SETUP.md §4) ---
    _set(cycles, "samples", args.samples)
    _set(cycles, "use_adaptive_sampling", True)
    _set(cycles, "adaptive_threshold", args.adaptive_threshold)
    _set(cycles, "use_denoising", True)
    _set(cycles, "denoiser", "OPENIMAGEDENOISE")
    _set(cycles, "denoising_input_passes", "RGB_ALBEDO_NORMAL")
    _set(cycles, "denoising_quality", "HIGH")
    _set(cycles, "denoising_prefilter", "ACCURATE")
    _set(cycles, "max_bounces", 6)
    _set(cycles, "diffuse_bounces", 3)
    _set(cycles, "glossy_bounces", 4)
    _set(cycles, "transmission_bounces", 4)
    _set(cycles, "volume_bounces", 1)
    _set(cycles, "transparent_max_bounces", 8)
    _set(cycles, "use_fast_gi", False)
    _set(cycles, "caustics_reflective", False)
    _set(cycles, "caustics_refractive", False)
    try:
        cycles.clamp_indirect = 3.0
    except Exception:
        pass
    _set(cycles, "use_persistent_data", True)
    _set(scene.render, "use_persistent_data", True)
    _set(cycles, "pixel_filter_type", "BLACKMAN_HARRIS")
    _set(cycles, "filter_width", 1.5)

    # --- Output: portrait 30 fps PNG sequence ---
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.fps = args.fps
    scene.render.image_settings.file_format = "PNG"
    _set(scene.render.image_settings, "color_mode", "RGBA")
    _set(scene.render.image_settings, "color_depth", "8")

    # --- Colour management: AgX on 4.x, Filmic fallback ---
    vs = scene.view_settings
    if not _set(vs, "view_transform", "AgX"):
        _set(vs, "view_transform", "Filmic")
    _set(vs, "look", "None")

    print(f"[gpu_preset] samples={args.samples} adaptive={args.adaptive_threshold} "
          f"size={args.width}x{args.height} fps={args.fps} "
          f"device={getattr(cycles, 'device', '?')} "
          f"view={getattr(vs, 'view_transform', '?')}")


if __name__ == "__main__":
    main()
