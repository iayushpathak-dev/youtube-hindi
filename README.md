> **Agents: read [`AGENTS.md`](AGENTS.md) and [`FORMAT_CHECKLIST.md`](FORMAT_CHECKLIST.md) first.** Fixed format for every video.

# Mode Mittar — version2 (fresh start)

This branch starts from zero. The old work is still on `main`, but **don't use it** unless the owner asks. Everything new for the channel goes on this branch.

> Note for Claude: you're picking this up in a new session that has none of the earlier context. This file is the handoff. Read it fully before you start, and keep it updated as the work moves forward.

## Owner and channel

- Owner: Ayush Pathak (Delhi NCR). He talks in Hinglish, so reply in Hinglish and keep it short.
- Channel: **Mode Mittar**, a Hindi entertainment/comedy ("bakchodiyaan") channel. It is a separate channel from his English channel *AI Made Usable*.
- Goal: 1,000 subscribers and 50,000+ views in the first month, then monetization and income. He's taking this seriously.
- First video went live on 2026-12-09.

## Owner's decisions so far

1. **Claude does all the work.** He won't record voices or send other inputs. Pick the tools yourself (open-source from GitHub is preferred). He's also willing to pay for tools if they're worth it.
2. **Format (latest, 11 Dec 2026):** animated again, with our own characters, story and animation. Long episode cut into Shorts. See PLAN.md.
3. **Quality over quantity (owner, 11 Dec):** fewer videos is fine, quality is non-negotiable. Main character voices come from a human voice artist (see research/02-voices.md).
   **Quality comes first.** He cancelled earlier scheduled Shorts because they weren't good enough.
4. **Biggest complaint about the old videos:** every emotion (surprise, anger, comedy) sounded the same. The voices sounded like someone reading, and the characters didn't sound like they were talking to each other. Fixing this is the top priority.
5. Voices: ElevenLabs was dropped. The old setup used local Chatterbox (free). Choose whatever gives the best result now.
6. **No copyright risk.** Don't use other people's characters, music, clips or lines. Learn the style only.

## Style reference: NOT YOUR TYPE (NYT)

NYT is a popular Indian animated channel run by Aryan (Chinxx) and Ayu. Its videos are "types of" comedy about Indian youth life. The owner uses its style as the benchmark. What makes it work:

- **One voice actor, many characters.** Each character is built on a fixed archetype, not on a brand-new voice:
  - Main character / narrator: flat and deadpan, which makes everyone else funnier.
  - Teacher / principal: heavy and nasal, slow, stretches out the end of sentences.
  - Mummy / aunty: high pitch, fast, anger and taunts mixed together.
  - Nerd / topper: thin nasal voice, talks fast.
  - Dost / bakchod: loud, talks without pausing, overacts.
- **Pitch and speed** change one voice into different characters: higher pitch for kids and girls, lower for uncles and villains.
- **Contrast is the joke.** A calm deadpan line is followed straight away by someone shouting. That jump in volume is half the comedy.
- **Signature delivery.** Each character has its own way of talking: Hinglish, a regional touch (Haryanvi or Bihari), the "beta" tone. You can tell who's speaking from the voice alone.
- **Timing.** Characters overreact to small things, and there's a short pause right before the punchline.
- **SFX.** Bonks, gasps and dramatic stings land together with the voice.
- The visuals are simple, so the voice and the timing carry most of the weight.

The owner also likes exaggerated "epic" cartoon voices like the ones in Indian TV cartoons (Motu Patlu, Pakdam Pakdai). Learn that style only. Don't copy anything from those shows.

**Practical rule for every character:** fix three things before writing any lines: pitch, speed, and one signature phrase. Keep one character normal/deadpan as the anchor.

## Working rules

- Keep all work (scripts, tools, assets, notes) on the `version2` branch.
- Push often, so work isn't lost if a session ends.
- Show the owner a short draft or test clip before producing the full video.

## Status as of 13 Dec 2026, 00:10 IST (handoff for the next session)
- **Voice: decided.** ElevenLabs Creator plan (owner's account). Designed voices MM Narrator / MM Bablu / MM Mummy, Text to Dialogue v4. Restricted API key `mode-mittar-claude` lives in the owner's ElevenLabs account; ask him for it or create one again with his OK. The owner approved the voice and the trial 02 mix ("its good", "voice sfx its good really"). Details: voice/test01_bas_paanch_minute.md, voice/trial01/README.md.
- **SFX/music:** ElevenLabs Sound Effects + Music, mixed in Python (voice/trial01/mix_v2_real_sfx.py, mix_v3_more_sfx.py). The 18-cue pack 2 (mm_sfx_pack2.wav) was never saved to the owner's Downloads; regenerate it (prompts are in mix_v3).
- **Animation: NOT solved yet.** Tests are in animation_tests/README.md. The owner rejected the repo style (A), the motion comic (C), the rigged flat B v2 and the classic-2D code look: "characters basic, movement stiff, scene boring, not professional". Reference for quality = NOT YOUR TYPE, but **the style must be our own**: learn the craft, copy nothing.
- **Owner's chosen next step:** free animation software. The plan is Blender Grease Pencil via `pip install bpy` (Blender as a Python module, headless) plus better character art as layered SVGs with proper bone rigs, smear frames and line boil. This needs package installs, so the account network setting must allow them (new chat).
- **Script waiting for approval:** scripts/ep01_bas_5_minute.md ("Har Indian Ghar ke 'Bas 5 Minute'", ~3:30, 4 Shorts). Don't produce it until he says yes.

### Update 13 Dec 2026 — v3 video
Gemini static character art + Claude's code animation: `animation_v3/` (renderer, audio mix, final MP4), `characters_v3/` (sheets, cut-outs, cast bible), `backgrounds_v3/`. Owner review pending. Next: Guddu / Bhootu / Tiwari Sir art, then ep01 "Bas 5 Minute" after script approval.
