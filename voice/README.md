# Voice production

## Short 002 spoken review take

The first intro is now being prepared as spoken dialogue from the user's cleared Bablu, Guddu, and Bholu reference clips. The reproducible line list is [`short_002_take_01.json`](batches/short_002_take_01.json); the generator maps the Bablu reference privately in `generate_character_voiceovers.py`. Generated dialogue stems are kept under the ignored `voice/auditions/` folder, not as public raw assets. The MP4 review cut should only be treated as a voice-match candidate until the creator checks Hindi pronunciation, naturalness, pacing, and casting.

## Current audition

Use [Voice audition 01: Ek samosa](../scripts/voice_audition_01_ek_samosa.md) to compare the supplied Hindi voice samples and test three distinct recurring character roles. A/B/C are temporary role labels; do not treat them as final character names or cast assignments.

The supplied English/Hindi test renders are copied to [`reference_samples/chatterbox-test/`](reference_samples/chatterbox-test/). Treat them as audition references; keep originals unchanged and save any new generated or edited takes in a separate dated folder under `voice/`. Reference and audition audio folders are local-only by default and are ignored by Git so personal voice samples are not published accidentally.

## User-recorded cast references

- **Guddu:** [`guddu_reference_01.ogg`](reference_samples/user_cast/guddu_reference_01.ogg), supplied 2026-12-08 (53.64 seconds).
- **Bholu:** [`bholu_reference_01.ogg`](reference_samples/user_cast/bholu_reference_01.ogg), supplied 2026-12-08 (34.91 seconds).

Keep these as private voice and delivery references. Bablu's third reference has now been added. These samples are private references; do not publish or share them. Do not publish or share these recordings.

Cleaned review copies use the original recordings with light low-frequency filtering, gentle compression, and loudness normalization; no voice generation or cloning was used:

- [Guddu — cleaned real take](auditions/2026-12-08/guddu_real_take_clean.mp3)
- [Bholu — cleaned real take](auditions/2026-12-08/bholu_real_take_clean.mp3)

### Generated clone previews

The following are new AI-generated lines conditioned on the user's Guddu and Bholu recordings. They are synthetic previews for voice matching, not real recordings. Keep the source clips private and do not publish these tests as human performances.

- [Guddu — generated dialogue preview](auditions/2026-12-08/candidate_guddu_clone_demo.mp3)
- [Bholu — generated dialogue preview](auditions/2026-12-08/candidate_bholu_clone_demo.mp3)
- Generation input: [audition_007_user_voice_demo.json](batches/audition_007_user_voice_demo.json)

## Default: original performance

Record original character voices and dialogue. Keep one voice direction card per character and one folder per recording session, using `YYYY-MM-DD_short-slug`. Note the mic/room, selected take, processing, and any consent for guest voices. Never clone or imitate a real person's voice without their permission.

Use Audacity for recording cleanup and timing. Save original takes separately from edited and final audio.

## Optional: Chatterbox local Hindi test

Chatterbox has an MIT-licensed Hindi model, but its main repository states that the project was retired in August 2026 and is no longer maintained. Treat it as an optional experiment, not the project's stable default. The model downloads are large and no hosted inference provider is listed on the Hindi model page. Recheck model and code terms before commercial publishing. Only use your own voice or a voice you have explicit permission to use as a reference.

See [free tools and workflow](../learning/free-tools-and-production-workflow.md#voice-recommendation-human-first-chatterbox-optional).

The user confirmed that the reference WAVs in `reference_samples/chatterbox-refs/` are their own or cleared for cloning. The adapted local generator is [generate_character_voiceovers.py](generate_character_voiceovers.py); it points to this repo's reference folder. The Chatterbox model cache can remain in the existing local environment and be selected through `HF_HOME`; do not copy multi-gigabyte model caches into the repository. The generator is an optional audition tool because Chatterbox is retired and unmaintained. Keep its synthesized lines labeled as candidate voices until the user chooses a cast.

The first Roman-Hindi audition batch sounded unnatural to the user and is superseded. The current five candidates use Devanagari input and the same spoken line: “अरे यार, मैंने तो बस एक छोटा-सा प्लान बनाया था!”

- [Papa reference — Devanagari](auditions/2026-12-08/candidate_papa_hi_devanagari.mp3)
- [GPT reference — Devanagari](auditions/2026-12-08/candidate_gpt_hi_devanagari.mp3)
- [Claude reference — Devanagari](auditions/2026-12-08/candidate_claude_hi_devanagari.mp3)
- [Gemini Hindi reference — Devanagari](auditions/2026-12-08/candidate_gemini_hi_devanagari.mp3)
- [Gemini alternate reference — Devanagari](auditions/2026-12-08/candidate_gemini_alt_hi_devanagari.mp3)

The first five Roman-Hindi candidates are kept locally for comparison:

- [Papa reference](auditions/2026-12-08/candidate_papa_hi.mp3)
- [GPT reference](auditions/2026-12-08/candidate_gpt_hi.mp3)
- [Claude reference](auditions/2026-12-08/candidate_claude_hi.mp3)
- [Gemini Hindi reference](auditions/2026-12-08/candidate_gemini_hi.mp3)
- [Gemini alternate reference](auditions/2026-12-08/candidate_gemini_alt_hi.mp3)

### Slightly faster Devanagari takes

The user asked for the Devanagari delivery to sound a little more natural and slightly faster. These use the previously approved line at 1.08x speed (pitch preserved). Please review the takes and choose what feels most natural; they remain temporary candidates, not character assignments.

- [Papa reference — 8% faster](auditions/2026-12-08/candidate_papa_hi_fast.mp3)
- [GPT reference — 8% faster](auditions/2026-12-08/candidate_gpt_hi_fast.mp3)
- [Claude reference — 8% faster](auditions/2026-12-08/candidate_claude_hi_fast.mp3)
- [Gemini Hindi reference — retry, 8% faster](auditions/2026-12-08/candidate_gemini_hi_fast_retry.mp3)
- [Gemini alternate reference — 8% faster](auditions/2026-12-08/candidate_gemini_alt_hi_fast.mp3)

Some low-exaggeration attempts ended early, including the first Gemini fast render. Do not use the files named `*_natural_fast.mp3` or `candidate_gemini_hi_fast.mp3`; they are clipped. The retry above rendered a complete 3.40-second Gemini take.

### User-requested refinements

The user asked for GPT a little faster, Claude a touch faster, and Gemini Hindi polished. The complete GPT and Claude takes below are slightly sped up from the prior approved takes (pitch preserved); the freshly generated faster GPT candidate clipped, so it was discarded. Gemini uses a more conversational pause and phrasing. All three outputs passed a duration check.

- [GPT — slightly faster](auditions/2026-12-08/candidate_gpt_hi_faster.mp3) (3.98 s)
- [Claude — slightly faster](auditions/2026-12-08/candidate_claude_hi_faster.mp3) (4.10 s)
- [Gemini Hindi — polished phrasing](auditions/2026-12-08/candidate_gemini_hi_polished.mp3) (3.34 s; “अरे यार... मैंने तो बस छोटा-सा प्लान ही बनाया था!”)

The latest refinement batch input is [audition_006_user_tweaks.json](batches/audition_006_user_tweaks.json). Earlier inputs: [audition_004_fast_only.json](batches/audition_004_fast_only.json), [audition_005_gemini_retry.json](batches/audition_005_gemini_retry.json), and [audition_002_devanagari.json](batches/audition_002_devanagari.json). Output paths are relative to the repository root. To regenerate, open PowerShell at the repo root, set `HF_HOME` to a folder containing the cached Chatterbox model, and run the available virtual environment's Python with `voice/generate_character_voiceovers.py --batch-json voice/batches/audition_006_user_tweaks.json --device cuda`. These audio files are ignored by Git to keep personal voice material local.

- **Bablu:** bablu_reference_01.ogg, supplied 2026-12-08 (32.39 seconds); converted to a private WAV for local workflow only.
