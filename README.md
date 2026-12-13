# Professor Of How Skill

An open, agent-usable skill for turning a well-sourced “how does it work?” question into a short, buildable 3D explainer. It is inspired by the study of Professor Of How’s short 3D explainer patterns — ten of the channel’s most-watched Shorts were watched repeatedly in the research note — and it turns their broad clarity lessons into a creator-neutral, buildable workflow: claim-first research, a clear cause-and-effect story, practical 3D maths, and a review checklist for the storyboard or render.

This is an original toolkit, not a copy of Professor Of How or any channel. It borrows broad clarity and payoff lessons only — never the channel’s branding, character, scripts, catchphrases, or signature edits. No skill can guarantee viral reach. Previously released as how-it-works-3d-skill (v1.0.0); the GitHub repository, skill name, and releases now use Professor Of How Skill.

## What’s included

- `skill/professor-of-how-skill/SKILL.md` — portable instructions for an AI agent.
- `mcp_server/` — optional local MCP tools for timed beat plans, 3D Euler transforms, perspective projection, and **frame-accurate motion timelines** (`make_motion_timeline`, `make_frame_manifest`) — the v1.2.0 slideshow fix (visual spec in v1.3.0).
- `scripts/render_3d.py` — CPU renderer (Pillow only) that draws true per-frame 3D motion and pipes frames to H.264. Ken Burns on stills banned for mechanism beats.
- `scripts/tts.py` — narration (edge-tts incl. Hindi/Hinglish, piper fallback, -16 LUFS loudnorm).
- `scripts/qa_video.py` — motion + quality QA gate (frame-difference, black frames, loudness). Slideshows fail.
- `GPU_SETUP.md` — final v1.5.0 Blender GPU photoreal setup: hardware (RTX 3060 12GB min), driver/OptiX steps, Cycles preset, chunked headless renders, 3-still pre-render gate, troubleshooting, cloud-GPU note. Photoreal match stays **pending GPU verification** — this setup alone does not claim it.
- `scripts/blender_gpu_preset.py` + `scripts/render_blender_chunks.py` — v1.5.0 GPU preset applier and chunked/resumable headless renderer (with `--dry-run`).
- `research/creator-patterns.md` — a dated, qualified repeated-viewing audit of ten high-view Professor Of How Shorts plus an external explainer reference.
- `examples/` — sample inputs and outputs.
- `scripts/install_skill.py` — installer for Claude Code and Google Antigravity.
- `CONTRIBUTING.md` — setup, tests, and contribution guide.

The MCP server does not fetch sources, fact-check claims, or call an image-generation API. Animation maths + `scripts/render_3d.py` turn keyframes into real 3D motion video; `scripts/tts.py` + `scripts/qa_video.py` add narration and the QA gate. Claims must still be checked against reliable sources.

## Install the skill

Download `professor-of-how-skill-v1.5.0.zip` from [GitHub Releases](https://github.com/bhedanikhilkumar-code/professor-of-how-skill/releases/latest). Unzip it and place the `professor-of-how-skill` folder in your agent’s skill directory, or attach `SKILL.md` as project instructions.

For a local clone:

```bash
git clone https://github.com/bhedanikhilkumar-code/professor-of-how-skill.git
cd professor-of-how-skill
```

### Claude Code

```bash
python3 scripts/install_skill.py --agent claude-code
python3 scripts/install_skill.py --agent claude-code --scope project --project /path/to/project
```

Global destination: `~/.claude/skills/professor-of-how-skill/`; project scope: `.claude/skills/professor-of-how-skill/`.

### Google Antigravity

```bash
python3 scripts/install_skill.py --agent antigravity
python3 scripts/install_skill.py --agent antigravity --scope project --project /path/to/workspace
```

Global destination: `~/.gemini/antigravity/skills/professor-of-how-skill/`; project scope: `.agents/skills/professor-of-how-skill/`. Refresh the agent if it does not discover the skill.

For another agent, install `SKILL.md` in its supported skill directory or attach it to the project; directory conventions differ.

## Optional MCP server

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
cd mcp_server
uv sync --dev
uv run pytest -q
```

Register the local stdio server with your MCP client. Example for Claude Code:

```bash
claude mcp add --transport stdio professor-of-how-skill -- uv --directory /ABSOLUTE/PATH/professor-of-how-skill/mcp_server run professor-of-how-skill-mcp
```

Example MCP JSON:

```json
{
  "mcpServers": {
    "professor-of-how-skill": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/professor-of-how-skill/mcp_server", "run", "professor-of-how-skill-mcp"]
    }
  }
}
```

Tools:

- `make_explainer_plan` allocates a requested runtime across five story beats. It formats supplied claims but does not verify them.
- `transform_3d_points` applies scale, X-then-Y-then-Z Euler rotations, and translation.
- `project_3d_points` projects world coordinates through a perspective camera into normalized screen coordinates.
- `make_motion_timeline` (v1.2.0) interpolates object/camera keyframes into per-frame transforms with easing — turntable rotation, particle travel, camera orbit. This is what makes motion real instead of Ken Burns.
- `make_frame_manifest` (v1.2.0) adds projected screen coordinates per frame.

See [`examples/`](examples/). The server uses local stdio, opens no network port, and needs no API key.

## Render a video (v1.5.0 production pipeline)

```bash
python3 scripts/render_3d.py examples/microwave-scene.json video-only.mp4
uv run --with edge-tts scripts/tts.py --lang en-IN --in narration.txt --out narration.mp3
ffmpeg -y -i video-only.mp4 -i narration.mp3 -c:v copy -c:a aac -af apad=pad_dur=26 -t 26 microwave-final.mp4
python3 scripts/qa_video.py microwave-final.mp4 --out qa_report.md
```

The v1.3 scene demonstrates the CPU-closeable part of the POH look: dark/orange gradient, glossy shading, cutaway, leader-line callouts and a yellow caption highlight. Photoreal material textures and film lighting remain a GPU/Blender step; see the skill’s POH visual spec. The 26-second demo is in `professor-skill-test` for this audit, not in the repo.

Do not use ffmpeg `zoompan`/Ken Burns for mechanism scenes — QA mean frame-difference will fail them. The full rule is in `skill/professor-of-how-skill/SKILL.md` §6.

## A good first prompt

> Make a 30-second portrait explainer answering “How does a fish extract oxygen from water?” First check reliable biology sources. Give me the claim ledger, then a five-beat storyboard with narration, labels, camera/action notes, and sources per factual beat. Keep the gill mechanism accurate, identify simplifications, and do not imitate a specific creator.

## v1.5.0 GPU setup finalised — photoreal still pending (read first)

v1.5.0 finalises the GPU path end-to-end (see [`GPU_SETUP.md`](GPU_SETUP.md)): minimum RTX 3060 12GB / 32GB RAM, Blender 4.2 LTS+, OptiX enable steps, 1080x1920 Cycles preset (128–256 samples + OpenImageDenoise), chunked resumable renders via `scripts/render_blender_chunks.py`, and a mandatory 3-still check (hook / mechanism / payoff scored on the 7 parameters) before any full render. This was finalised without a GPU, so **no sem-to-sem/photoreal result is claimed** — the match only counts after a GPU render passes that check frame-by-frame and you confirm it. CPU output remains a glossy illustration (see below).

## v1.4.0 Blender honest limit (read first)

Blender was tried on a 2-CPU / 3.8 GB RAM box (12 Dec 2026): 720x1280 Cycles took 53–64 s/frame with grain because this build has no denoiser, so a 26 s Short would take 11–14 h and still not look photoreal. POH-style photoreal needs a GPU machine (RTX 3060 12GB or better, 128–256 samples + denoiser). The CPU renderer in this repo therefore ships as a glossy 3D illustration, never as a sem-to-sem POH copy — see the measured stills and exact GPU recipe in `SKILL.md`.


The shipped v1.2.0 microwave demo was scored **3.4/10 average** against Professor Of How’s Bulletproof Jacket Short and was **not sem-to-sem**. v1.3.0 upgrades the CPU render look and adds a 7-point pre-delivery match checklist; the renderer still cannot create photoreal fabric textures or cast-film lighting without Blender/GPU. See the full frame-sampled comparison, scores and honest limits in [`research/creator-patterns.md`](research/creator-patterns.md).

## Research note

The initial review is dated 10 December 2026; a full repeated-viewing motion/audio audit of all ten Shorts was added 11 December 2026, and later the same day the two declared gaps were closed (Rank 6 duration and Shorts audio verification) plus a companion audit of the ten most-viewed long-form (non-Shorts) videos on the channel was added. It records tracker views as a dated snapshot, reads transcripts for the ten matched channel Shorts, and documents the limits of what could be observed per video. It does not claim that any one style choice caused popularity. See [`research/creator-patterns.md`](research/creator-patterns.md).

## Contributing

Read [`CONTRIBUTING.md`](CONTRIBUTING.md). The project is MIT-licensed; see [`LICENSE`](LICENSE).
