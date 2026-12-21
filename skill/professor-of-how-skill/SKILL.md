---
name: professor-of-how-skill
description: Plans, animates and renders accurate, engaging short 3D motion explainers in the short-form pattern style studied from Professor Of How's popular Shorts — one teachable question, true per-frame 3D mechanism motion (turntable rotation, particle flow, camera orbit), source-grounded claims, hands-on geometry. Use for science, engineering, maths, technology, and everyday “how does it work?” videos. v1.7.0: framing/leader, steam, turntable and ASS caption refinements; complete-arc CPU Eevee test is 24s at 360x640/6fps with Hinglish VO, manually re-scored 4.4/10 (materials/light 3, GATE FAIL) after limited frame inspection; clutter and synthetic materials remain, not professional/photoreal; v1.6.0: ready-to-run Blender scene builder (scripts/blender_microwave_scene.py, hook/mechanism/payoff beats, --animate real per-frame motion, --hide-text for post captions) + 3-still runner + 7-parameter scoring CLI with materials/light<7 GATE FAIL; CPU Eevee proof scored 4.4/10 GATE FAIL vs POH — NOT photoreal, GPU stills still pending; v1.5.0: final GPU photoreal setup (GPU_SETUP.md + blender_gpu_preset.py + render_blender_chunks.py; RTX 3060 12GB min, 3-still check, photoreal still PENDING GPU verification — CPU output is illustration-only); v1.4.0: Blender CPU measured benchmark (53-64s/frame, still not photoreal) + GPU recipe with exact hardware; v1.3.0: POH visual spec + glossy/callout/caption renderer match audit; v1.2.0: motion timeline MCP tools + CPU renderer scripts/render_3d.py + TTS scripts/tts.py + QA gate scripts/qa_video.py.
---

# Professor Of How Skill

Make the viewer understand one real mechanism—not just watch attractive motion. This is an original, creator-neutral workflow inspired by the pattern study of Professor Of How's short 3D explainers. It borrows broad storytelling lessons from popular explainers, never another creator’s scripts, branding, character, catchphrases, exact designs, or signature edits. No format can guarantee virality.

## 1. Find the teachable question

- Reduce the topic to one question a curious viewer can answer after watching.
- Prefer a specific puzzle, counterintuitive result, or visible cause-and-effect over a sweeping promise.
- Write a one-sentence answer before drafting. If it cannot be stated accurately, research the mechanism first.
- Give the opening a truthful curiosity gap. Avoid fake danger, certainty, “secret” claims, or a hook that promises a different answer from the video.

## 2. Build a source ledger before scripting

Break the explanation into atomic claims. For each one, record a stable ID, the claim in plain language, its source URL and publication date, and what the source actually supports. Prefer primary sources, textbooks, standards, peer-reviewed research, and authoritative public agencies appropriate to the topic. Use a second independent reliable source for consequential, disputed, or health-related claims.

- Distinguish measured fact, accepted model, simplification, estimate, and open question.
- Keep numbers, units, reference frames, and conditions attached to the claim they qualify.
- A 3D render is an illustration, not evidence. Do not turn a hypothetical, not-to-scale diagram, or dramatic simulation into a real event or measurement.
- If credible sources disagree, show the uncertainty or choose a narrower claim; do not hide it in narration or tiny text.
- For medicine and biology, avoid diagnosis, treatment advice, and alarmist causal claims. For crime, use non-graphic, respectful framing; never exploit victims or reproduce private details. A sensational topic is not a license for sensational treatment.
- If sources are unavailable, label the gap and ask for them only when it changes accuracy.

## 3. Turn the mechanism into a model

Make a small mechanism map before choosing camera moves:

1. **Entities:** the parts that matter, with names and units.
2. **State:** what can change (position, speed, pressure, charge, temperature, information, etc.).
3. **Interactions:** the force, transfer, constraint, or rule that causes the change.
4. **Sequence:** what happens first, next, and as a result; keep time order honest.
5. **Scale and frame:** what is enlarged, slowed down, cropped, or not to scale.
6. **Evidence check:** the observation, equation, or source that supports the visual claim.

Choose mathematics only when it explains something. Preserve supplied equations exactly, show variables and units, and state assumptions. For motion, define coordinates and camera direction; use consistent axis colours and label the axes. For vectors, distinguish direction from magnitude. For rotations, state the pivot and order. For perspective, ensure apparent size changes do not masquerade as physical growth. When a simplification changes what the viewer could conclude, label it.

The optional MCP server helps with beat timing, Euler transforms, camera projection, and — v1.2.0 — frame-accurate motion timelines (`make_motion_timeline`, `make_frame_manifest`). It still does not check sources or validate scientific claims. Rendering uses `scripts/render_3d.py` (CPU, Pillow only) with per-frame object transforms — see §6. Motion maths never replaces judgement.

## 4. Plan a compact story, not a montage

Fit pacing to the subject and audience; do not force every story into a fixed runtime. A useful default sequence is:

- **Hook:** a true, concrete question or surprising observation.
- **Model:** name the system and reveal only the parts needed to follow it.
- **Mechanism:** show causal steps in order; spend most time here.
- **Check:** use one comparison, cross-section, measurement, or calculation that makes the explanation testable.
- **Payoff:** answer the opening question and leave one memorable takeaway.

Make each shot earn its time. Cut on a meaningful state change or reveal, not merely to chase a high cuts-per-minute number. Keep narration to one idea per sentence, and align words with the relevant part moving on screen. Short videos still need enough time for labels and diagrams to be read.

## 5. Make the 3D view do explanatory work

Choose the simplest view that makes the relationship understandable: a cutaway for hidden structure, an exploded view for components, a tracked particle for flow, a split screen for comparison, or a diagram for a pure abstraction. Use a single focal action, clear silhouette, purposeful camera path, and enough negative space for labels.

- Keep a stable colour key: one role per colour, high contrast, and a second cue (label, shape, line style) so colour is never the only distinction.
- Attach each arrow and label to the right part. Differentiate material, energy, force, signal, and hypothetical paths.
- Keep physical scale when it matters; otherwise mark “not to scale.” Show a reference object or scale bar if size is part of the claim.
- Use motion to reveal causality, not as decoration. Pause on the result long enough to understand it.
- Design for portrait viewing when the destination is a Short/Reel; protect the subject and essential text from interface overlays and safe-area crops.
- Use captions, readable type, and contrast. Avoid relying on colour or audio alone.
- Inspect generated text and geometry. Correct mislabeled, impossible, or ambiguous details before delivery; use clean plates and typeset verified labels if the generator cannot spell them.

### Patterns proven across the ten audited Shorts (11 Dec 2026)

From the repeated-viewing audit of Professor Of How's ten most-watched Shorts (see `research/creator-patterns.md` for the dated, qualified evidence):

- **Caption lockstep:** carry the sentence in captions synced to narration, and let on-screen labels carry only the key nouns (counts, part names, place names). Never make the caption the only place a correction or qualification lives — put qualifications in narration or visible sized text.
- **Middle 60% is mechanism:** after a title card and a question, hold the mechanism (layer reveal, cutaway, transparent body, particle network, splitting cell) for the majority of the runtime; do not recycle hook imagery in the middle.
- **Scale-context hard cuts:** jump between room → map → organ → cell with hard cuts rather than continuous zooms, and label each scale context so the jump never implies literal size.
- **Illustration-masquerading risk:** big numbers, maps, and readouts look authoritative while remaining illustrations. Label them as illustrative and keep the source ledger beside them.
- **Audio (measured 11 Dec 2026, Shorts only):** narration runs fast and even — about 220–265 Hindi caption-words per minute across the ten Shorts (mean ~243 WPM); integrated loudness varies from -21.2 to -13.1 LUFS so normalising to about -16 LUFS with true-peak under -1 would be closer to the channel median than the extremes are; silencedetect finds no true silences at -35 dB and 3-second levels span only 2–3 dB per video (a continuous speech-dominant bed). Music/SFX presence remains **uncertain**: the filters used cannot separate a music bed from speech, so do not claim either. Never copy SFX timing from any video without actually listening to it.

### Long-form variant (audited 11 Dec 2026, ten most-viewed non-Shorts)

The same channel's long-form videos use the Shorts grammar at longer length; see `research/creator-patterns.md` for the dated evidence and honest method limits (scrub-sampled, not full linear rewatch; one video has no Hindi captions; no long-form loudness numbers were taken). For a runtime of roughly 5–34 minutes:

- **Keep the Shorts beats, stretch the mechanism share:** title/identity card → question → mechanism → place/map context → payoff. At long length the "place/map context" beat becomes a built diorama (compound, hall, temple, police station) the camera moves through, not a single graphic.
- **One hero object per scene:** isolate the object on a plain background and explode or label its parts (grenade, limousine) instead of showing a busy environment first.
- **Route diagrams are scenes:** a top-down dark map with a glowing route line and arrow works as a full narrative beat for distances and journeys.
- **Cutaway teaches, mascot narrates:** a textured organ/plot cutaway carries the mechanism; a simple cartoon figure carries the narration between cuts. Do not make the cutaway do both jobs.
- **Focal-crowd staging:** many simple figures with a few coloured focal ones, plus paper props (newspaper, notebook, wall portraits, headline overlays), is how interiors explain who did what to whom without photoreal characters.
- **Contrast by juxtaposition:** comparison walls (flags + framed photos) and full-frame headline graphics do the comparing; narration should not repeat what the wall already shows.
- **Do not borrow pacing numbers for longs:** no verified speech-rate or loudness figures exist for the long-form set (caption-fragment counts are inflated by cue overlap). Use the Shorts audio numbers above only for Shorts-length pieces; measure your own long-form mix instead.
- **Ad-labelling:** the sampled long video with a sponsored segment shows that ads can sit inside long-form runs — label or cut around any inserted sponsorship so it is never mistaken for channel content.

## 6. Produce real 3D motion — never a slideshow (v1.2.0, mandatory)

v1.1.0's test render was a still-image Ken Burns slideshow (no molecule rotation, no turntable motion, no camera orbit). That is now a failed production, not a style choice. For every Short/Reel this skill builds:

- **Per-frame object transforms are required.** Use MCP `make_motion_timeline` (keyframes with position/rotation/scale per object + camera, easing linear/ease_in_out/ease_out/smoothstep) or `make_frame_manifest` so every frame has computed transforms. Turntable/plate must actually rotate, particles must actually travel, dipoles/fields must actually oscillate, camera must follow a path when the story moves.
- **Ken Burns/zoompan/xfade on stills is banned for model/mechanism/payoff beats.** It may appear only on a title/end card. Hard cuts between scale contexts (room → organ → cell) per the audited pattern; soft crossfades only inside one continuous scene.
- **Render with `scripts/render_3d.py`** (CPU, Pillow only — no GPU/Blender download). Scene JSON per `examples/microwave-scene.json`:
  ```bash
  python3 scripts/render_3d.py examples/microwave-scene.json out_video_only.mp4
  ```
  This pipes PNG frames straight to ffmpeg H.264 (no disk blowup on small machines). Captions burned from scene `captions` or `--srt`.
- **Narration with `scripts/tts.py`** (edge-tts primary, piper fallback, loudnorm -16 LUFS):
  ```bash
  uv run --with edge-tts scripts/tts.py --lang en-IN --in narration.txt --out narration.mp3
  uv run --with edge-tts scripts/tts.py --lang hi-IN --in narration_hi.txt --out narration_hi.mp3
  ```
  Never ship silent video after two TTS failures — fix the chain and retry; do not claim success without audio. Keep qualifications in narration or visible sized text, never only in tiny captions (e.g. caption "Lag → heat", narration carries "friction" analogy).
- **Mux + QA (both required):**
  ```bash
  ffmpeg -y -i out_video_only.mp4 -i narration.mp3 -c:v copy -c:a aac -filter:a apad=pad_dur=30 -t 24 microwave-final.mp4
  python3 scripts/qa_video.py microwave-final.mp4 --out qa_report.md
  ```
  QA exits 0 only if mean frame-difference ≥ 1.0 (real motion) and no black frames. Check the report + at least 4 extracted frames before delivery: objects visibly displaced, labels point at the right part, no grid collage in the hook frame, scale/not-to-scale labelled, captions synced to narration.

### POH visual spec — the look that scored (v1.3.0, from frame-by-frame match)

The v1.2 demo proved real motion; the match audit against Professor Of How's
Bulletproof Jacket Short (195M-class, frame-sampled) showed the remaining look
gap was **typography, labels, background and materials** — not motion. These
specs close the closable part of that gap on a CPU box; photoreal textures and
film lighting need a GPU/Blender render (recipe below) and are stated as such,
never faked.

- **Background:** dark cinematic gradient, top near-black `#05050A`, bottom
  warm dark `#220E0A`, with a soft orange radial glow low-centre
  (`#E45A17`, ~40% strength). No grid, no flat navy. Scene key:
  `background_gradient` in `examples/microwave-scene.json`.
- **Materials:** glossy look via layered radial shading (dark rim → bright
  upper-left body), a soft specular patch and a white hot spot on every
  sphere/disk. Boxes shade by face depth (nearest face brightest) with dark
  edges. Flat matte circles are a QA fail.
- **Cutaway trigger:** when the mechanism lives *inside* a container (oven,
  jacket layers, body organ), use `cutaway: true` — the nearest box face
  drops to edges-only so the interior parts stay visible. Exterior-only
  beats keep the box solid.
- **Labels/callouts (POH template):** uppercase bold white text in a dark
  rounded box (`#0A0A10` fill, white 2px outline), a thin white leader line
  to the part, and a yellow anchor dot (`#FFD23F`) on the part. Font ≈ W/34
  (≈32px at 1080 wide). One callout per beat segment; never more than two on
  screen at once. Scene key: `callouts` with `start`/`end` windows.
- **Captions (POH template):** bold white words, font ≈ W/17 (≈64px at 1080),
  centred on a dark plate near the bottom, with the single key word coloured
  yellow (`#FFD23F`). Caption length ≤ 2 lines; key word must be the word the
  visual is showing at that moment. Scene key: `captions` with `highlight`.
- **Camera rules:** slow dolly/orbit only — push in to a part, orbit
  ~15–25° around the hero object, pull back for the payoff. Continuous
  motion within a beat; hard cuts between scale contexts (room → cell). No
  Ken Burns, no jitter, no slideshow stills.
- **Colour key:** energy = orange/yellow, water/molecules = blue, heat =
  red-orange, metal = steel blue-grey, accent yellow reserved for the
  caption key word and callout anchor dots. Keep the key consistent across
  the whole video.
- **Animated fields/waves:** electromagnetic or flow fields are animated
  sine lines (object type `wave`, phase advances with time), never static
  dashed paths. Dipoles/fields use `line` arrows that rotate with the body.

**Match check (run before delivery, 7 parameters, score 0–10 each):**
(a) hook/first frame, (b) model quality/materials/light, (c) camera motion,
(d) labels/callouts/math overlays, (e) captions/typography, (f) pacing/cuts/
transitions, (g) colour/contrast/background. Target ≥ 7 on (a),(c),(d),(e),
(f),(g); (b) ≥ 7 only with a GPU/Blender render. If (b) < 7, state the gap
honestly in the delivery note — never claim "sem-to-sem" on an unverified
parameter. Full audit evidence: `research/creator-patterns.md`
("Match audit v1.2 vs POH").

**Blender — measured on a 2-CPU, 3.8 GB RAM box (12 Dec 2026, `blender 3.4.1`):**
Two 720x1280 Cycles stills of the microwave scene (principled steel/glass/plastic, 3-point area lights, dark world, emissive wave tubes) took
**64 s/frame at 64 samples** and **53 s/frame at 48 samples** (denoisers off — the `blender` apt build has no OpenImageDenoiser on this box, so grain is unavoidable).
At that rate a 26 s / 30 fps Short = 780 frames ≈ **11–14 hours** on this box, before any re-render, and both stills still read as grainy student tests with flat gray metal and a top wall occluding the camera — nowhere near POH photoreal. Do NOT promise a photoreal Blender clip from a 2-CPU/no-GPU box; deliver the CPU illustration (renderer above) and state the limit.

**GPU photoreal setup — FINAL v1.5.0 (see `GPU_SETUP.md` in the repo root; this is the only path to POH photoreal):**
Complete ready-to-run setup lives in `GPU_SETUP.md`: hardware (minimum RTX 3060 12GB / 12GB+ VRAM, 32GB RAM, NVMe; recommended RTX 4070/4080/4090), Blender 4.2 LTS+ + latest NVIDIA driver, OptiX/CUDA enable steps (Preferences > System, discrete GPU only), 1-frame still test first, Cycles preset (1080x1920, 30 fps, 128-256 samples adaptive, OpenImageDenoise, ≤6 total bounces, AgX, Blackman-Harris, persistent data), Eevee Next only as a fast preview (not final photoreal), scene recipe (dark cyclorama `#0a0a0f` + warm glow family from the POH visual spec above, HDRI + warm-key/cool-fill/white-rim area rig, Principled brushed-metal/glass-transmission/glossy-plastic/fabric-sheen materials, Boolean/clipping cutaway, labels typeset crisp in post), chunked resumable headless commands via `scripts/render_blender_chunks.py` (Windows PowerShell identical), preset applier `scripts/blender_gpu_preset.py`, 5-frame timing measurement before committing (780 frames for 26s), troubleshooting (grain/OOM/OptiX), and a cloud-GPU rental note. **Pre-render gate (mandatory):** render 3 stills first — hook, mechanism close-up, payoff — score each frame-by-frame vs the POH reference on the 7 parameters above; if (b) materials/light < 7, fix and re-render stills, do not start a full render. CPU-only output stays a glossy illustration, never sem-to-sem, until a GPU render passes that check and the user confirms it. Template scene scripts are in `scripts/blender_microwave_example.py` (CPU/Cycles stills, port to GPU settings via `scripts/blender_gpu_preset.py`). **v1.6.0 ready-to-run builder:** `scripts/blender_microwave_scene.py` builds the microwave 2.45 GHz scene directly (3 beats, cyclorama `#0a0a0f`, 3-point rig, Principled materials, Boolean cutaway, magnetron/waveguide/waves, H2O dipole molecules, leader-line labels, yellow-highlight captions; `--animate` keyframes turntable/mug rotation, molecule oscillation, wave pulse, heat growth and camera dolly — real per-frame motion, never Ken Burns; `--hide-text` typesets captions in post because 3D text objects are defect-prone). Render the gate stills with `scripts/render_blender_stills.py` (resumable) and score them with `scripts/score_poh_stills.py` / `examples/poh-match-score-sheet.md`. Honest CPU proof (Eevee 360x640, no GPU): hook 5, materials/light 3, camera 4, labels 6, captions 5, pacing 3, colour 5 — average 4.4/10, GATE FAIL. Known defects: glass turntable near-black in Eevee, mechanism molecule right-edge crop with DIPOLE label partly covered, payoff steam like a grey X. That proof is NOT photoreal and NOT sem-to-sem; the GPU 3-still check remains the only path to a photoreal claim, and it needs user confirmation.
## 7. Write a storyboard that can be built

For every beat, specify: time range, narration, on-screen text, camera/view, 3D action, claim IDs, and the visual test that would reveal an error. Name source-ledger IDs next to factual beats. Keep on-screen copy short; put fuller qualifications in narration or captions, not unreadable fine print.

Review:

- Does each shot support the narration at that exact moment?
- Can a viewer trace cause to effect without guessing?
- Are axes, direction, scale, perspective, units, and timing consistent?
- Do labels, callouts, and arrows point to the intended object?
- Is uncertainty, idealisation, time compression, or a not-to-scale element visible?
- Does the final beat answer the opening question without overstating what sources show?

## 8. Learn from audience patterns without copying anyone

Popular explainers commonly make a question legible early, keep one mechanism in focus, use concrete visual change, and deliver a clear payoff. These are hypotheses to test—not a secret formula or proof of why a particular video became popular. Compare retention and comprehension with your own audience when available. Do not inflate views, engagement, or watch time. Never promise a viral result.

## Output checklist

Before handing off a script, storyboard, scene plan, or rendered clip, include:

- the one-sentence answer and intended audience;
- the claim ledger and sources (or a clear note about missing verification);
- the chosen mathematical/physical model, assumptions, units, and coordinate convention where relevant;
- the timed storyboard with claim IDs and buildable camera/animation notes;
- a factual, visual, accessibility, and ethical review;
- a clear label for simulated, simplified, hypothetical, or not-to-scale imagery;
- the motion QA report (`scripts/qa_video.py` PASS: mean frame-difference shows real object/camera/particle motion, not stills) and narration loudness (-16 LUFS).
