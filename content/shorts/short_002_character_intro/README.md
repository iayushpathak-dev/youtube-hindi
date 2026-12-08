# Short 002 — Quality Pass, Quantity Gayab

This is the first spoken character intro for Bablu, Guddu, and Bholu.

## Current status

- Script: [`scripts/short_002_character_intro.md`](../../../scripts/short_002_character_intro.md)
- Render source: [`render_short.py`](render_short.py)
- Current target: `mode_mittar_intro_v3_voice_review.mp4` (spoken review cut; not uploaded)
- The earlier text/SFX export is superseded because it had no spoken dialogue and used the generic sound sketches the creator disliked.
- Spoken dialogue is synthesized locally from the user-cleared cast references. Treat the result as a voice-match review take; creator approval is needed for pronunciation, naturalness, pacing, and role assignment.
- Character motifs and the bite sound are original, locally generated assets. Silence is preserved around the missing-samosa reveal.

## Publishing pack

- YouTube title, description, tags, and pinned comment: [`publishing/youtube.md`](publishing/youtube.md)
- Instagram Reel caption and five hashtags: [`publishing/instagram.md`](publishing/instagram.md)
- Hindi subtitle file: [`publishing/subtitles.srt`](publishing/subtitles.srt)
- YouTube / Instagram cover: [`publishing/assets/youtube_cover.png`](publishing/assets/youtube_cover.png)
- Cover source: [`publishing/make_episode_cover.py`](publishing/make_episode_cover.py)

## Scene

The friends agree to share one samosa. Guddu wants to weigh it; Bholu has already done a “quality check.” The punchline is “क्वालिटी पास। क्वांटिटी... गायब।” followed by Bholu promising the next one.

## Production and review

1. Generate private dialogue takes using [`voice/batches/short_002_take_01.json`](../../../voice/batches/short_002_take_01.json).
2. Generate the reusable original sound IDs with [`audio/tools/generate_sound_ids_v1.py`](../../../audio/tools/generate_sound_ids_v1.py).
3. Render the manual 9:16 cut with [`render_short.py`](render_short.py); mouth poses and reaction holds are manually composited, not generated video.
4. Listen to the entire export on phone speakers and headphones. Check line spacing, pronunciation, voice fit, and SFX levels before approval.
5. This review cut is not uploaded or scheduled.

Raw user voice references and generated voice stems stay local-only. The rendered episode contains the selected dialogue for creator review.
