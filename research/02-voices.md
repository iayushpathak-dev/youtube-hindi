# Research 02: Where to get NYT / DUM DUM-style character voices

Date: 2026-12-11.

## What we need

- Clearly different characters (deadpan narrator, loud mummy, slow heavy teacher, nasal nerd, loud dost, desi-accent chacha).
- **Real emotion changes** (surprise, anger, comedy) and characters that actually react to each other. The old Chatterbox videos failed here: they sounded like someone reading.
- Owner won't record his own voice. He is willing to pay.

## Option A: Human voice artist (best quality)

- This is how NYT works: **one performer voices many characters.**
- Fiverr has Indian Hindi cartoon voice artists who offer **multiple character voices in one script**: child, mother, teacher, villain, and angry/funny/soft tones. Some do full animation dubbing solo.
- Typical gig prices: about $10–$50 per short script. Check each seller's "multiple characters" extra and **commercial rights**.
- Pros: real acting and timing, real emotion and interaction. This fixes the main complaint directly.
- Cons: costs money per video, has turnaround time, and the cast depends on one person.
- How to use it:
  1. Send a 30–45 second test script with 3 characters and clear emotion notes to 3–4 sellers.
  2. Compare the samples and pick one performer.
  3. Lock that performer as the channel's "voice cast".

## Option B: ElevenLabs Eleven v3 (best AI option, paid)

- Supports Hindi and 70+ languages.
- **Audio tags** in the script control delivery: `[shouts]`, `[whispers]`, `[laughs]`, `[sighs]`, `[angry]`, `[excited]`, `[sarcastic]`, plus pacing and SFX.
- **Dialogue mode** (Create dialogue endpoint, model `eleven_v3`) generates a multi-speaker scene in one pass. That gives characters reacting to each other instead of lines stitched together.
- The base voice matters most. A calm voice won't shout convincingly, so pick or design a separate voice per character archetype (Voice Design / Voice Library).
- The owner dropped ElevenLabs earlier. Re-test v3 and dialogue mode specifically, because they target exactly the complaint.

## Option C: Free / open-source (cheapest, lowest ceiling)

- **Indic Parler-TTS** (AI4Bharat, open). You describe the voice in text ("a high-pitched woman speaking fast and angrily"). It covers 20 Indic languages, and some speakers support Ekman emotions.
- **Chatterbox** (MIT). It has an emotion-exaggeration control and clones from ~5 seconds of audio. This is what we used before; on its own it sounded flat.
- **Voice conversion (RVC / Seed-VC)**: turns one performance into different character timbres. This is useful together with A or B: one good performance becomes many characters.
- **Post-processing** (ffmpeg/sox): pitch and speed shifts per character. This is a cheap way to separate archetypes.
- Risk: Hindi comedy timing and shouting are still weak in open models. Use this for background or minor characters, not the main cast.

## Tricks that work regardless of the source

1. **One performer → many characters**: record or generate one strong performance, then pitch-shift or voice-convert it per character (the NYT approach).
2. **Edit for interaction**: overlap reactions slightly, cut the silence between lines, and add short reaction sounds ("hain?!", "arre!", laughs, gasps).
3. **Contrast**: the deadpan narrator line, then a loud character line. Mix them at noticeably different volumes.
4. **SFX on the punchline**: bonk, gasp, dramatic sting.
5. **Emotion notes in the script**: tags/directions on every line, not just the text.

## Recommendation (next step)

Run a **side-by-side test** with the same 30–45 second, 3-character comedy script:

1. ElevenLabs v3 in dialogue mode, with tags.
2. 2–3 Fiverr Hindi multi-character voice artists.
3. Indic Parler-TTS + pitch post-processing (free baseline).

The owner picks by ear. Then lock the voice pipeline for the channel.

## Owner's decision (2026-12-11)

"I want quality." Fewer videos is fine, but every video must be high quality.
→ The main cast will use **Option A, a human voice artist**, with ElevenLabs v3 only as a backup or for small extra lines. Free TTS is not for the main characters.
