# Changelog

## 1.5.0 — 2026-12-14

- **GPU photoreal setup finalised (user chose “GPU setup final karo”).** New `GPU_SETUP.md`: minimum RTX 3060 12GB (32GB RAM, NVMe), recommended RTX 4070/4080/4090; Blender 4.2 LTS+ + NVIDIA driver + OptiX/CUDA enable steps for Windows/Linux; 1-frame still test; Cycles preset (1080x1920, 30 fps, 128–256 adaptive samples, OpenImageDenoise, ≤6 bounces, AgX, persistent data) and Eevee Next preview limits; POH scene recipe (dark cyclorama `#0a0a0f` + warm glow, HDRI + 3-point area rig, Principled brushed-metal/glass/fabric materials, Boolean cutaway, post-typeset labels/captions); chunked resumable headless commands; 5-frame timing measurement (780 frames/26 s Short); grain/OOM/OptiX troubleshooting; RunPod/Vast-style cloud-GPU note; mandatory 3-still pre-render gate (hook/mechanism/payoff, 7-parameter scoring). New scripts `scripts/blender_gpu_preset.py` and `scripts/render_blender_chunks.py` (`--dry-run` verified; no GPU render attempted here — this box has no GPU).
- **Honesty unchanged:** CPU proof stills remain grainy (53–64 s/frame, no denoiser); photoreal/sem-to-sem match is **pending** the user's GPU render + frame-by-frame check + user confirmation. CPU renderer stays labelled illustration-only. Tests run for v1.5.0 (see release notes). Zip/release: `professor-of-how-skill-v1.5.0.zip`.

## 1.4.0 — 2026-12-12

- **Blender photoreal attempt — honest measured limit.** User said the v1.3.0 demo is “0.00001%” like POH and asked to try Blender. Blender 3.4.1 was installed on a 2-CPU / 3.8 GB RAM, no-GPU box and two 720x1280 Cycles stills were rendered: 53–64 s/frame, grainy (no OpenImageDenoiser in this build), top wall occluding the camera, ~2/10 on materials — not photoreal. A 26 s / 30 fps Short would be 780 frames ≈ 11–14 h here and still not POH. Repo improved, not removed: CPU glossy-illustration renderer stays the deliverable, and the skill now documents the exact GPU machine + Cycles settings (RTX 3060 12GB+, 128–256 samples + denoiser) required for genuine POH photoreal. See “Blender attempt — measured CPU limit” in `research/creator-patterns.md`. Tests 16/16 pass. Zip/release: `professor-of-how-skill-v1.4.0.zip`.

## 1.3.0 — 2026-12-12

- **Match audit against a real POH Short.** v1.2.0's microwave demo was compared frame-by-frame with Professor Of How's Bulletproof Jacket Short (scores in `research/creator-patterns.md`, "Match audit v1.2 vs POH"). Verdict: **not sem-to-sem** — real motion and camera behaviour were close, but materials, labels, captions, cuts and background were far. The repo was improved, not removed.
- **Renderer visual upgrade (`scripts/render_3d.py`)**: cinematic dark gradient background with warm orange glow (no grid), layered glossy-sphere shading + specular highlights, depth-shaded box faces, cutaway boxes (nearest face → edges-only), large uppercase callout boxes with leader lines and yellow anchor dots, bold captions with a yellow key word, and animated sine-wave objects (phase advances per frame).
- **Scene rebuilt** (`examples/microwave-scene.json`): 1080x1920, 30 fps, 26 s, magnetron→waveguide→cavity wave chain, flipping H2O dipoles with rotating arrows, growing heat glow, staggered heat particles, per-beat callouts and highlighted captions.
- **Skill (`skill/professor-of-how-skill/SKILL.md`)**: new "POH visual spec" section — exact palette, callout/caption templates, camera rules, cutaway trigger rules, the 7-parameter pre-delivery match check, and a Blender/Eevee recipe for photoreal GPU renders (the CPU renderer stays glossy-flat; photoreal remains an honestly stated gap).
- Second demo rendered with the new spec (microwave heating, 1080x1920/30fps/26s, -16.9 LUFS). Renderer regressions cover the gradient, yellow caption highlight and animated wave. Tests 16/16 pass. Zip/release: `professor-of-how-skill-v1.3.0.zip`.

## 1.2.0 — 2026-12-12

- **True 3D motion pipeline (the slideshow fix).** v1.1.0 planned well but rendered as still-image Ken Burns. v1.2.0 adds frame-accurate motion at every layer: new MCP tools `make_motion_timeline` + `make_frame_manifest` (keyframe interpolation with easing, per-frame object/camera transforms, projected screen coordinates) and a self-contained CPU renderer `scripts/render_3d.py` (Pillow only, no GPU/Blender download) that draws 3D primitives per frame with painter's shading, camera orbit and particle flow — then pipes frames straight to H.264. Ken Burns/zoompan on stills is now banned for mechanism beats in the skill text; QA fails near-static renders.
- **TTS + loudness step.** `scripts/tts.py` (edge-tts neural voices incl. hi-IN/hinglish/gu-IN, piper offline fallback, loudnorm to -16 LUFS) replaces the v1.1.0 "no TTS guidance" gap that forced improvised piper + manual tempo hacks.
- **QA gate.** `scripts/qa_video.py` (ffprobe, blackdetect, mean frame-difference motion check, loudness) must pass before delivery; old slideshow scores ~0 and fails.
- **Demo rebuilt with real motion** (microwave heating: rotating magnetron, waveguide particle stream, oscillating H2O dipoles, rotating turntable/plate, pulsing heat glow) + example scene `examples/microwave-scene.json`.
- Tests 10→13 (motion timeline interpolation, id/fps validation, manifest projection). Zip/release: `professor-of-how-skill-v1.2.0.zip`.

## 1.1.0 — 2026-12-11

- Closed the two declared Shorts audit gaps: Rank 6 duration re-measured at 56s (yt-dlp metadata, YouTube page JSON, and audio-stream ffprobe in agreement) and full Shorts audio verification (speech rate 219.8–264.7 WPM, loudness -21.2 to -13.1 LUFS, no silences at -35 dB; music/SFX presence honestly marked uncertain with evidence).
- Added a long-form audit of the ten most-viewed non-Shorts videos in `research/creator-patterns.md` (views/durations snapshot, scrub-sampled visual findings, caption and identity discipline) and lifted a long-form variant of the 5-beat pattern into the skill, with explicit limits (scrub-based, not linear; one video has no Hindi captions; no long-form WPM/loudness claimed).
- Zip and release naming: `professor-of-how-skill-v1.1.0.zip` (previous v1.0.1 remains published).

## 1.0.1 — 2026-12-11

- Renamed for discovery: the GitHub repository, skill, MCP server, and releases are now Professor Of How Skill (`professor-of-how-skill`, `professor-of-how-skill-mcp`), previously released as How It Works 3D (how-it-works-3d-skill v1.0.0). The old repository name redirects to the new one. Core MCP behaviour, geometry conventions, and test coverage are unchanged.
- Added a full repeated motion/audio audit of all ten Professor Of How Shorts in `research/creator-patterns.md`, with per-video evidence, honest gaps (one video's element duration never loaded in the audit browser; audio cadence/SFX not acoustically verified), and five cross-video pattern rules lifted into the skill (caption lockstep, middle-60%-is-mechanism, scale-context hard cuts, illustration-masquerading labels, audio-unverified-by-default).
- Updated zip and release naming to `professor-of-how-skill-v1.0.1.zip`.

## 1.0.0 — 2026-12-11

- Initial public release of the creator-neutral 3D explainer skill.
- Added optional MCP tools for beat planning, 3D point transforms, and perspective projection.
- Added dated channel-pattern research note, examples, installer, documentation, and tests.
