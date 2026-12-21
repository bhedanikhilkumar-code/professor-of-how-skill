# GPU photoreal setup — Professor Of How Skill (v1.7.0)

Complete, ready-to-run Blender GPU setup for renders that can approach a
Professor Of How-style photoreal Short. This setup was finalised on a CPU-only
box, so **no photoreal/sem-to-sem result is claimed here**. On the CPU box that
produced v1.3.0–v1.4.0, Blender Cycles took 53–64 s/frame at 720x1280 with
visible grain and no denoiser. A photoreal match only counts after a GPU render
passes the 3-still check in §7 and a frame-by-frame comparison — and only when
the user confirms it.

The CPU renderer (`scripts/render_3d.py`) stays the deliverable for CPU-only
machines and must be labelled a glossy 3D illustration, never photoreal.

## 1. Hardware

| | Minimum | Recommended |
|---|---|---|
| GPU | NVIDIA RTX 3060 12GB (12GB+ VRAM) | RTX 4070 12GB / 4080 16GB / 4090 24GB |
| RAM | 32GB | 32–64GB |
| Disk | 50GB free NVMe (scene + PNG sequence + cache) | 100GB+ NVMe |
| CPU | any modern 6-core+ (GPU does the rendering) | — |

12GB VRAM is the floor because 1080x1920 Cycles with transmission glass,
volumetrics and 2K textures can exceed 8GB. Lower-VRAM cards may still preview
at 720x1280. AMD/Intel GPUs can render Cycles via HIP/oneAPI but are slower and
less tested with this preset; NVIDIA + OptiX is the reference path.

CPU-only fallback: clearly mark output "CPU illustration — not photoreal" in
the delivery note (see `SKILL.md` §6). Never call CPU output sem-to-sem.

## 2. Software install

1. **Blender 4.2 LTS or newer** (stable 4.x LTS series; check the current LTS
   at https://www.blender.org/download/ when you install — do not use an old
   3.x build, its Cycles GPU/denoiser defaults differ).
2. **NVIDIA driver:** install the latest NVIDIA Studio Driver (Windows/Linux)
   from https://www.nvidia.com/drivers, then reboot.
3. **ffmpeg** (for mux/QA; repo already uses it): https://ffmpeg.org/download.html

### Enable the GPU in Blender (Windows and Linux, same steps)

1. Open Blender → Edit → Preferences → System.
2. Under **Cycles Render Devices**, click **OptiX** (preferred) — if your card
   does not appear under OptiX, click **CUDA** instead.
3. Tick only your discrete NVIDIA GPU. Untick any integrated GPU (Intel/AMD
   iGPU) to avoid crashes and slow mixed-device renders.
4. Restart Blender, then confirm in Render properties: engine **Cycles**,
   Device **GPU Compute**.
5. Render the 1-frame test in §3 before touching a full scene.

On Linux, if no device appears: update the NVIDIA driver, reboot, and make
sure you are not running under a headless/no-DISPLAY session without EGL.
On Windows, if OptiX is greyed out, the driver is the usual cause — reinstall
the Studio Driver (clean install) and reboot.

## 3. First test — one still, before anything else

```bash
blender -b your-scene.blend -o still_test_ -F PNG -f 1
```

Open the PNG. Pass = correct exposure, no black frame, GPU actually used
(check the console line "Device parts …" / render time drops vs CPU).
If this fails, fix §2 first. Then time 5 consecutive frames (§6) before
committing to a full render.

## 4. Cycles photoreal preset (1080x1920)

Apply with `scripts/blender_gpu_preset.py` (headless-safe, see §5) or set by
hand in Render properties:

| Setting | Value |
|---|---|
| Resolution | 1080 x 1920, 100% |
| Frame rate | 30 fps |
| Engine / device | Cycles, GPU Compute (OptiX preferred) |
| Max samples | 256 final (128 for still tests) |
| Adaptive sampling | On, threshold 0.01 (0.005 if still grainy) |
| Denoise | On — **OpenImageDenoise**, quality High |
| Light paths (total bounces) | 6 |
| Diffuse / Glossy bounces | 3 / 4 |
| Transmission bounces | 4 (glass turntable, lenses) |
| Volume bounces | 1 |
| Transparent bounces | 8 |
| Clamp indirect / caustics | Clamp 3.0; reflective + refractive caustics **off** (speed) unless the shot needs them |
| View transform | **AgX** (Filmic only on pre-4.0 builds), Look: None, Exposure 0 |
| Pixel filter | Blackman-Harris, width 1.5 |
| Persistent Data | On (keeps BVH/textures in RAM between frames) |
| Motion blur | Off for explainer beats (adds render time); shutter 0.5 only for fast hero moves |
| Output | PNG sequence, 8-bit RGBA (16-bit only if compositing HDR) |

Eevee Next alternative (preview speed, not final photoreal): Blender 4.2+
Eevee with raytracing on, 64–128 samples. Eevee approximates transmission,
caustics and volumetrics — use it for layout/blocking and clean quick tests,
not for a sem-to-sem claim.

## 5. Scene recipe (POH look)

Build the same storyboard/cutaway/callouts as the CPU scene
(`examples/microwave-scene.json`), then dress it photoreal:

- **Backdrop:** dark cyclorama near `#0a0a0f` (large curved plane or World
  colour in that range) with a warm orange glow behind the hero object —
  the CPU gradient was `#05050A` top → `#220E0A` bottom with `#E45A17` glow;
  keep that family, do not use flat navy or a grid.
- **Lighting:** low-strength studio HDRI for reflections **plus** a 3-point
  area-light rig — warm key (~45° camera-left, large softbox), cool fill
  (camera-right, lower energy), white rim/back light. Soft contact shadows
  come from the large key; keep light sizes large for film-soft edges.
- **Materials (Principled BSDF):**
  - brushed metal cavity/body: Metallic 1.0, Roughness ~0.3–0.4 with a
    roughness/normal map (brushed anisotropy reads photoreal; flat grey does not);
  - glass turntable/lens: Transmission 1.0, Roughness ~0.05, IOR 1.5;
  - glossy plastic shell: Roughness ~0.25, Clearcoat 0.3–0.5 if available;
  - fabric layers (jacket-type topics): Roughness ~0.9, Sheen on, woven
    normal/roughness maps (2K tiling) — flat colour fabric is the biggest
    CPU-illustration tell.
- **Cutaway:** Boolean modifier (Exact solver) with a hidden cutter object,
  or a clipping plane, so the interior stays visible (oven cavity, jacket
  layers, organ). Exterior beats keep the shell solid — mirror the CPU
  `cutaway: true` trigger rule.
- **Models:** sculpted/high-poly hero objects with bevels and weighted
  normals. Raw primitives read as student tests even at 256 samples — this
  is a modelling gap, not a render-setting gap.
- **Labels/captions:** anchor callout points in Blender, but typeset the
  text crisply in post (compositor or the ffmpeg/Pillow caption style in
  `scripts/render_3d.py`): uppercase bold labels in dark boxes with leader
  lines and yellow anchor dots; captions bold white with the key word in
  yellow (`#FFD23F`). 3D text objects blur under DOF/denoise — keep text in
  post for legibility.
- **Camera:** slow dolly 10–15% and orbits ~15–25° within a beat; hard cuts
  between scale contexts (room → organ → cell). No Ken Burns.
- **Animation:** keyframe every moving part per frame (turntable rotation,
  particle flow, dipole oscillation, camera path). Baked cloth/hair/fabric
  sims must be baked before rendering — budget hours for sims even on GPU.

## 6. Headless render commands (chunked, resumable)

Single still:

```bash
blender -b scene.blend -o still_test_ -F PNG -f 1
```

Frame chunks of 100 (1–100, 101–200, …) — PNGs already on disk are kept, so a
crashed chunk resumes by re-running it:

```bash
blender -b scene.blend -o frames/frame_ -F PNG -s 1   -e 100 -a
blender -b scene.blend -o frames/frame_ -F PNG -s 101 -e 200 -a
```

Or use the repo wrapper (prints commands with `--dry-run`, times each chunk,
skips complete chunks):

```bash
python3 scripts/render_blender_chunks.py --blend scene.blend --start 1 --end 780 --chunk 100 --samples 256
```

Windows PowerShell uses the same Blender arguments; only the shell differs:

```powershell
blender -b scene.blend -o still_test_ -F PNG -f 1
python scripts\render_blender_chunks.py --blend scene.blend --start 1 --end 780 --chunk 100 --samples 256
```

Ready-to-run microwave scene builder (v1.6.0) — builds the scene and renders one beat (hook/mechanism/payoff) per run; `--hide-text` skips the 3D text objects so captions/labels are typeset crisply in post (§5), and `--animate` keyframes real per-frame motion (turntable/mug rotation, molecule oscillation, wave pulse, heat growth, camera dolly):

```bash
# GPU machine — real photoreal gate stills (Cycles + preset):
blender -b --factory-startup --python scripts/blender_microwave_scene.py -- \
  --beat mechanism --engine cycles --samples 128 --width 1080 --height 1920 \
  --device optix --preset --hide-text --out stills/mechanism.png

# CPU box — script-execution proof only (Eevee, low res; NOT photoreal):
blender -b --factory-startup --python scripts/blender_microwave_scene.py -- \
  --beat hook --engine eevee --width 360 --height 640 --out /dev/shm/poh-proof/hook.png
```

All 3 gate stills in one resumable pass (existing PNGs are skipped; `--force` re-renders), then score them with the 7-parameter CLI (materials/light < 7 → GATE FAIL, exit 2 — do not start a full render):

```bash
python3 scripts/render_blender_stills.py --engine cycles --samples 128 --width 1080 --height 1920 --out-dir stills
python3 scripts/score_poh_stills.py --label "GPU stills" --hook 0 --materials-light 0 --camera 0 --labels 0 --captions 0 --pacing 0 --colour 0  # replace with your honest 0-10 scores
```

Apply the §4 preset inside the same headless run:

```bash
blender -b scene.blend --python scripts/blender_gpu_preset.py -- --samples 256 --width 1080 --height 1920
```

### Time estimates — measure before committing

Do not trust any table (including this one) over your own 5-frame measurement:
render frames 1–5, divide elapsed seconds by 5, then
`total ≈ sec_per_frame × total_frames` (780 frames for a 26 s / 30 fps Short).

Rough planning ranges at 1080x1920 / 128 samples, simple dark-studio scene
(not measured on this CPU box — treat as estimates to verify):

| GPU | sec/frame (planning range) | 780 frames |
|---|---|---|
| RTX 3060 12GB | ~10–45 s | ~2–10 h |
| RTX 4070 | ~6–25 s | ~1.3–5.5 h |
| RTX 4090 | ~3–12 s | ~0.7–2.6 h |

Complex scenes (transmission stacks, volumetrics, cloth sims, 256 samples)
multiply these several-fold. The CPU-box measurement for reference: 53–64
s/frame at only 720x1280 / 48–64 samples, grainy, no denoiser.

### Mux + post (existing repo steps, unchanged)

```bash
ffmpeg -y -framerate 30 -i frames/frame_%04d.png -i narration.mp3 \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest microwave-final.mp4
python3 scripts/qa_video.py microwave-final.mp4 --out qa_report.md
```

Narration: `scripts/tts.py` already loudnorms to -16 LUFS. Captions/labels
composited in post per §5. Run `qa_video.py` (motion + black-frame gate) and
the 7-parameter match check in `SKILL.md` before delivery.

## 7. Pre-render checklist — 3 stills first

Before any full render, render exactly three stills with the final preset:

1. **Hook** (first frame / title beat)
2. **Mechanism close-up** (mid-video, cutaway or hero action)
3. **Payoff** (final beat)

Compare each frame-by-frame to the POH reference Short on the 7 parameters
already in `SKILL.md` §6 (record them with `scripts/score_poh_stills.py` or `examples/poh-match-score-sheet.md`): (a) hook/first frame, (b) materials/light,
(c) camera, (d) labels/callouts, (e) captions/typography, (f) pacing,
(g) colour/background. Score 0–10 honestly.

- If (b) materials/light < 7, fix models/textures/lighting and re-render the
  3 stills. Do **not** start a 780-frame render on failing stills.
- Only claim a POH-style photoreal/sem-to-sem match after the finished
 video passes the same 7-parameter check frame-by-frame **and** the user
 confirms it. Until then, report the scores and the remaining gap honestly.

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| Grain/noise in still | Confirm OpenImageDenoise is actually On (Render → Denoise). Raise samples (128 → 256), lower adaptive threshold to 0.005, raise light/HDRI strength instead of only samples, check clamp indirect ≈ 3.0. Large soft area lights denoise better than tiny point lights. |
| Out of memory (OOM) | 12GB+ VRAM card, close other GPU apps, test at 720x1280, reduce bounces/transmission, use 2K (not 4K) textures, turn Persistent Data off if RAM swaps, simplify volumetrics. |
| GPU/OptiX not detected | Reinstall latest NVIDIA Studio Driver (clean install), reboot, Blender → Preferences → System → OptiX/CUDA → tick only the discrete GPU → restart Blender. On Linux, verify the driver with `nvidia-smi`. Fall back to CUDA if OptiX stays greyed out. |
| Still renders on CPU | `scene.cycles.device` must be `GPU` — `scripts/blender_gpu_preset.py` sets this; also confirm the device checkbox in Preferences (§2). |
| Text blurry after denoise | Typeset captions/labels in post (§5), not as 3D text. |
| Chunk crashed mid-render | Re-run the same chunk command; Blender overwrites only missing frames in the range when using the wrapper's skip-complete logic. |

## 9. Cloud GPU alternative (no purchase needed to try)

Renting beats buying for a first test: services such as RunPod or Vast.ai rent
per-hour NVIDIA instances (RTX 4090 / A4000-class cards are typical). Upload
the `.blend` + `scripts/blender_gpu_preset.py`, run the exact headless chunk
commands in §6 on the instance (Linux), then download the PNG sequence and mux
locally with the ffmpeg/QA steps above. The preset and commands are identical
to a local GPU machine. No purchasing instructions are given here — create the
account and balance on the provider yourself.

## 10. Honest status

- v1.7.0 (22 Dec 2026) refines CPU Eevee framing/leader lines, wave curves, turntable rim, brushed-steel roughness, cavity warmth and steam puffs; `scripts/render_microwave_arc.py` makes a resumable complete hook → mechanism → payoff test with ASS captions and optional narration. Verified test: 24.0 s, 360×640, 6 fps, 2 Eevee samples, Hinglish VO (-16.1 LUFS, -1.4 dBTP). Limited frame recheck at 0.5/6/12/18/23s: the molecule/captions remain in frame and readable, but the outer magnetron hardware is clipped at the right edge in wide shots and graphics still crowd the mug and materials/geometry are crude. Manual 7-parameter re-score: hook 5, materials/light 3, camera 4, labels 4, captions 6, pacing 4, colour 5 = 4.4/10; historical v1.6 video average was 4.1/10 (materials/light 3), but its category subscores are unavailable, so the small aggregate difference is not a reliable paired comparison. Earlier 3-still mean remains 4.4/10 with materials/light 3. **GATE FAIL**. This is not professional, photoreal or sem-to-sem. Geometry, reflections, label/wave clutter, artificial particles and 6fps choppiness remain. 720×1280/30fps was not achieved; the RTX 3060 12GB+ Cycles 3-still check remains pending.

- Finalised in v1.5.0 (14 Dec 2026) as setup + scripts + checklist.
- v1.6.0 (16 Dec 2026) adds the ready-to-run scene builder `scripts/blender_microwave_scene.py`, the 3-still runner `scripts/render_blender_stills.py` and the scoring CLI `scripts/score_poh_stills.py`. The builder was executed headless on the CPU-only finalising box in Eevee at 360x640 (16 samples) as a script-execution proof only — all 3 stills rendered and inspected, plus a 30-frame animate smoke test with whole-frame difference (real per-frame motion). Honest scores vs the Professor Of How Bulletproof Jacket Short: hook 5, materials/light 3, camera 4, labels 6, captions 5, pacing 3, colour 5 — **average 4.4/10, GATE FAIL** (materials/light < 7). Historical v1.6 defects addressed in v1.7 code: molecule crop and leader endpoint framing, grey-X steam ribbons, low-contrast dark turntable, flat cavity/mug response, crude wave zigzag, and unsafe caption layout. The low-res v1.7 render still shows crude geometry/materials and some particle-shadow artifacts; this is not a polished or photoreal output.
- Photoreal/sem-to-sem status is unchanged: **pending** the GPU 3-still render (§7) with the Cycles preset on an RTX 3060 12GB+ machine, scored frame-by-frame, with user confirmation. The CPU Eevee proof must never be described as photoreal.
- The machine that finalised this (2 CPU, 3.8GB RAM, no GPU) cannot validate
  photoreal output: its Blender stills were grainy and slow (53–64 s/frame).
- Photoreal/sem-to-sem POH match: **pending** a GPU render + the §7 3-still
  check + frame-by-frame comparison + user confirmation. Do not claim it
  before then.
