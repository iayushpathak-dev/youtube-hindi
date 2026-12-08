# Experiments and lessons

For each upload, capture the hypothesis before publishing and the result after a consistent review window.

## Voice auditions

| Date | Test | Result | Decision |
|---|---|---|---|
| 2026-12-08 | Generated the same comparison line in Roman Hindi with five cleared Chatterbox references on CUDA. | Five MP3s rendered; the user said none sounded like natural Hindi. | Superseded by the Devanagari-input batch; do not assign these voices. |
| 2026-12-08 | Regenerated the line in Devanagari with the same five references on CUDA. | Five candidate MP3s rendered at 3.52–7.28 seconds each; links and batch input are in `voice/README.md` and `voice/batches/audition_002_devanagari.json`. | Await the user's review; if still unnatural, prioritize original human recording or revise pronunciation/line delivery. Keep all reference and audition audio local-only. |
| 2026-12-08 | Tried lower-exaggeration delivery and an 8% speed increase on the approved Devanagari line. | The lower-exaggeration renders clipped; the speed-only set produced complete Papa, GPT, Claude, and Gemini alternate takes, while Gemini Hindi clipped. A Gemini retry at a changed sampling temperature rendered a complete 3.40-second take. | Keep only complete fast takes linked in `voice/README.md`; ask the user to judge naturalness. Clipped outputs remain excluded. |
| 2026-12-08 | User requested GPT slightly faster, Claude a touch faster, and more polished Gemini Hindi. | GPT and Claude were gently retimed from their prior complete takes to avoid clipped fresh renders; Gemini was regenerated with conversational phrasing and a pause. The retained clips are 3.98s, 4.10s, and 3.34s. | Ask the user to review the three refinements in `voice/README.md`; discard clipped GPT retry. |
| 2026-12-08 | Generated one short Hindi dialogue each using the user's Guddu and Bholu recordings as local Chatterbox references. | Guddu preview rendered at 7.40s and Bholu at 6.68s. These are synthetic voice-clone previews, distinct from the original human recordings. | User to judge similarity and naturalness; keep source refs and audition audio local-only. |

## Review notes

| Date | What was reviewed | Finding | Decision |
|---|---|---|---|
| 2026-12-08 | Codex Short 002 render (29s, WhatsApp copy) | Measured against the audio: mouths flapped on a fixed ~3.3 Hz cycle and kept moving ~1s after every line (line windows were hand-timed, not audio-timed). ~16s of speech in 29s; frame 1 was an empty studio; the eating gag happened off-screen; punchline at 17s followed by an extra line and a 3s end card. Creator: "hasi nhi aari". | New renderer drives mouths from audio loudness and trims takes (same takes → 18.9s). The joke itself was weak, so Day 6 is a rewritten v2. Writing + voice performance are the main levers. |

## Upload experiments

| Publish date | URL | Format / premise | Hypothesis | Review window | What happened | Next experiment |
|---|---|---|---|---|---|---|
