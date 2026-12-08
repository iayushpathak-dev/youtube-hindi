# Mode Mittar sound identity

## Production sound kit (2026-12-08)

The renderer (`tools/mm.py render`) places sounds from three places, in this order:

1. `audio/library/<cue>.wav|mp3` — a recorded/licensed sound you add (log it in `content/assets/credits.md` first).
2. `audio/sound_ids/v1/` — the cast sound IDs, used as `bablu_sting`, `guddu_sting`, `bholu_sting`, `samosa_bite`, `punchline_pop`.
3. `audio/sfx_kit/` — 47 original cues synthesized by `tools/mm/sfx.py`, and `audio/music_kit/` — 6 original music beds (`chill_bounce, sneaky, spooky, party_dhol, dramatic, sad`).

Audition everything in one file: [`sfx_kit/_preview_all.mp3`](sfx_kit/_preview_all.mp3) (timestamps in `_preview_index.txt`).

**Per-character kits**

| Character | Entrance | Signature | Typical beat |
|---|---|---|---|
| Bablu | `bablu_sting` (brass rise) | `bablu_kaching` (smells money) | pitch / plan → `sparkle` |
| Guddu | `guddu_sting` (dry plucks + ding) | `guddu_calc` (calculator beeps + ding) | the fact that kills the plan |
| Bholu | `bholu_sting` (bouncy motif) | `bite`, `bholu_boing` | eating, the innocent punchline |
| Bhootnath | `ghost_wooo` | `bhoot_boo` (spooky → comic boing) | the reveal is a boing, not a scream |

**Comedy stingers:** `record_scratch` (the plan just died), `dramatic_hit` (a bill total), `shock_sting`, `sad_trombone` (failure), `crickets` (awkward silence), `boing`, `bonk`, `slap`, `chappal_throw`, `slide_up/down`, `drumroll`, `tension_riser`, `ding_up` (a number goes up).
**Foley:** `door_open` (creak), `door_slam`, `door_knock`, `door_bell`, `footsteps`, `phone_vibrate`, `notification`, `typing`, `kaching`, `printer`, `coin_drop`, `glass_clink`, `camera_shutter`, `splash`, `shiver`, `thunder`, `heartbeat`, `tick_tock`.

The rules below still apply: one hit per beat, silence before the punchline.


## Creative rule

Give each character a recognizable original motif and a small family of related accents. Use motifs as emotional shorthand, then vary their timing, instrumentation, or energy with the scene. Do not play a cue on every movement.

Sound effects are motivated by the story. A door does not automatically make a sound when it opens; use a creak, knock, slam, or silence according to what the entrance is doing for the joke. For a punchline, leave room for the line and reaction: a short pause followed by one cue is often enough.

## Current episode sound ID review set

Short 002 replaces the earlier simple sketch cues with distinct, original identifiers and story Foley. The previous sketches remain as superseded prototypes; do not use them in the new cut.

| Character / beat | Sound direction | New original audio |
|---|---|---|
| Bablu | Confident three-note brass-like rise | [`bablu_intro_v1.wav`](sound_ids/v1/bablu_intro_v1.wav) |
| Guddu | Two dry plucks, then a clean check ding | [`guddu_intro_v1.wav`](sound_ids/v1/guddu_intro_v1.wav) |
| Bholu | Warm, bouncy three-note motif | [`bholu_intro_v1.wav`](sound_ids/v1/bholu_intro_v1.wav) |
| Samosa bite | One brief, hand-built crunchy noise accent | [`samosa_bite_v1.wav`](sound_ids/v1/samosa_bite_v1.wav) |
| Punchline | Small low pluck/pop; used once | [`punchline_pop_v1.wav`](sound_ids/v1/punchline_pop_v1.wav) |

These are first-pass sound IDs, not finished character theme songs. They were built from generated tones and noise using [`generate_sound_ids_v1.py`](tools/generate_sound_ids_v1.py); no third-party recordings or paid libraries are used. The Short 002 mix keeps the motifs low under dialogue and leaves the empty-plate stare mostly silent. Get creator feedback before extending these into longer signature themes.

## Superseded provisional sketch set

The trio's comic roles and personalities are still drafts. These cues are prototypes, not locked character themes:

| Character / beat | Temporary direction | Sketch |
|---|---|---|
| Bablu | Bold, rising, brass-like mini-fanfare; based on his draft problem-solver/overconfident role | [MP3](motifs/bablu_motif_sketch_v0.mp3) · [WAV master](motifs/bablu_motif_sketch_v0.wav) |
| Guddu | Dry, minimal plucked notes; based on his draft literal/straight-man role | [MP3](motifs/guddu_motif_sketch_v0.mp3) · [WAV master](motifs/guddu_motif_sketch_v0.wav) |
| Bholu | Bouncy mallet-like notes; based on his draft literal-take role | [MP3](motifs/bholu_motif_sketch_v0.mp3) · [WAV master](motifs/bholu_motif_sketch_v0.wav) |
| Punchline | One short descending drop; use only when it adds to the reveal | [WAV master](sfx/punchline_drop_sketch_v0.wav) |

Optional character signature accents for meaningful entrances or reaction beats:

- [Bablu accent](sfx/bablu_signature_sketch_v0.mp3)
- [Guddu accent](sfx/guddu_signature_sketch_v0.mp3)
- [Bholu accent](sfx/bholu_signature_sketch_v0.mp3)

Listen to the [combined 15-second sketch preview](previews/mode_mittar_sound_identity_sketch_v0.mp3). These are original computer-synthesized pitch sketches made by `tools/generate_cue_sketches.py`; they contain no third-party recordings. They are intentionally simple placeholders, not final polished songs. Use a character accent only on a meaningful entrance or reaction; routine gestures and doors stay silent unless the scene benefits from the cue. Build full theme songs only after the character bible and motif directions are approved.

## Develop the sound in stages

1. Lock each character's comic role, speech rhythm, and recurring emotional turn.
2. Refine a 2–4 second motif for each character until it is recognizable at low volume.
3. Add one or two signature accents per character only if they help a recurring visual or joke.
4. Develop longer 8–15 second theme arrangements from the approved motifs; use them for entrances or transitions, not under every line.
5. Build reusable scene Foley and ambience only when the scene needs them. Keep dialogue, silence, and punchline timing clear.

## Free beginner workflow

- Record voices and Foley in a quiet room; keep clean originals and room tone.
- Use Audacity for trimming, cleanup, level matching, and one-shot SFX editing.
- Use LMMS for original motif composition and arrangement.
- Assemble dialogue, music, and SFX as separate tracks in Kdenlive; keep dialogue in front.
- Store per-episode audio under `content/shorts/<episode>/audio/` or `content/videos/<episode>/audio/` with dialogue, music, SFX, and final mix as separate files.
- Create original sounds first. Before using an external sound, verify the individual licence, save its URL and terms in `content/assets/credits.md`, and keep the source file separate from edits.

Research notes and source citations: [`learning/reports/Character sound design.md`](../learning/reports/Character%20sound%20design.md).
