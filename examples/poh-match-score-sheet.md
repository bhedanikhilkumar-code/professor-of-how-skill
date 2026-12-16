# POH 3-still score sheet (pre-render gate)

Use this after rendering the 3 stills (hook / mechanism / payoff) with
`scripts/render_blender_stills.py`. Score frame-by-frame against a Professor
Of How reference Short (e.g. "How Bulletproof Jacket Works? (3D Animation)",
https://www.youtube.com/shorts/M9XhqdwSAGI) -- describe what the reference
*shows*; do not copy its script, branding or signature designs.

Or generate a filled sheet with the CLI (same gate rule):

    python3 scripts/score_poh_stills.py --label "RTX 4070 Cycles 1080x1920 stills" \
        --hook 8 --materials-light 8 --camera 7 --labels 8 --captions 8 \
        --pacing 7 --colour 8 --out scores.md

| # | Parameter | What to check | Score 0-10 |
|---|---|---|---:|
| a | Hook / first frame | First frame alone makes sense as a thumbnail: hero object + question readable in 1 second | |
| b | Materials / light | Principled materials read photoreal (brushed metal, glass, glossy plastic), 3-point rig, soft shadows, no flat-grey CG look | |
| c | Camera | Static or slow 10-15% dolly / 15-25 deg orbit within a beat; hard cuts between scale contexts; no Ken Burns | |
| d | Labels / callouts | Leader lines end exactly on the part, yellow anchor dots, dark boxes, text fully inside frame | |
| e | Captions / typography | Bold white, key word highlighted yellow (#FFD23F), fully inside frame, readable at phone size | |
| f | Pacing | Cuts/transitions per beat feel like the reference; stills alone cannot prove pacing -- re-check on the animatic | |
| g | Colour / background | Dark cyclorama (#0a0a0f family), warm hero glow, high contrast, palette matches the POH visual spec in SKILL.md S.6 | |

## Gate rule

- **If (b) materials/light < 7: STOP.** Fix models, materials, textures and
  lighting, re-render the 3 stills, re-score. Do **not** start a full
  (780-frame) render on failing stills.
- Target >= 7 on (a), (c), (d), (e), (f), (g) as well before a full render.
- Only claim a POH-style photoreal / sem-to-sem match after the finished
  video passes the same 7-parameter check frame-by-frame **and** the user
  confirms it. CPU/Eevee proof stills are labelled as such and never count.

## Record for this render

- Renderer/engine + samples + resolution:
- Stills rendered (hook / mechanism / payoff paths):
- Reference Short compared against:
- Average score:
- Gate result (pass/fail) and date:
