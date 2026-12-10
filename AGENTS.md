# Project instructions for every agent

Read this file before doing work in this repository. The user is building a Hindi anime-inspired comedy channel (working tone: irreverent, relatable "bakchodiyaan") with Shorts first and longer videos later.

## Non-negotiable creative rules

- Make original scripts, jokes, character names, silhouettes, costumes, voices, music, and visual assets. Do not use recognizable anime characters, logos, screenshots, clips, dialogue, music, or near-copies of another creator's work.
- Learn only high-level craft from reference videos: hook clarity, premise setup, pacing, escalation, punchline, and audience context. Never lift a line, gag sequence, thumbnail, or character design.
- No AI-generated video. Create and edit the animation from original drawings/character assets and manually arranged frames, poses, camera moves, and sound.
- Static character artwork may be created for this project; any image generation must produce a distinctive original design and must not imitate a named franchise or artist. Keep the original source files in `characters/`.
- Prefer free desktop tools and assets made by us. For any third-party audio/asset that is intentionally used, store its source URL, license, attribution text, and date checked in `content/assets/credits.md` before use.
- Never clone or imitate a real person's voice without their permission. Start with an original recorded voice; a permitted synthetic voice can be considered as a separate option. The user has confirmed the supplied `papa`, `gpt`, `claude`, and `gemini` reference WAVs are their own or cleared for cloning; use them only for this project and do not present them as final character assignments until reviewed.
- For Chatterbox Hindi generation, provide Devanagari text. The first Roman-Hindi audition sounded unnatural to the user; use the Devanagari batch as the current comparison and do not assign voices until the user reviews it.

## Channel and production decisions

- Language: natural Hindi/Hinglish, written in Devanagari or Roman Hindi where it helps delivery. Keep jokes easy to understand aloud.
- Tone: playful, chaotic, and locally relatable; "bakchodiyaan" means silly irreverence, not abuse or punching down.
- Start with simple 9:16 Shorts and limited animation: expressive poses, mouth swaps, eye/hand changes, reaction holds, camera moves, and sound beats. Increase frame-by-frame animation only when it improves the gag.
- Use `scripts/TEMPLATE.md` for every script. Mark the first hook, visual beat, dialogue, SFX, pause, and punchline.
- Use `CHECKLIST.md` before export. Save upload-ready files under `content/shorts/` or `content/videos/`; keep editable source projects beside the project folder when practical.
- Record upload URLs, the intended experiment, and a fixed review window in `learning/experiments.md`.

## Memory and source of truth

- Use PROJECT_INDEX.md as the repository hub. Keep all channel-related work, source files, research, voice materials, drafts, and exports under this repository's matching folders. When a project decision or file location changes, update the owning file plus relevant indexes/READMEs; avoid creating a second working copy elsewhere under D:\practise.
- Read `learning/reports/hindi-anime-comedy-growth.md` for the channel growth research and its limits.
- Read `learning/free-tools-and-production-workflow.md` for the no-AI-video tool chain and voice notes.
- Store new evidence and links under `learning/research_notes/` or `learning/case_studies/` and summarize useful decisions here only after sources have been checked.
- Treat channel stats as dated snapshots, not guaranteed causal explanations. Keep observation separate from inference.
- The user has authorized Codex to create original character concepts/art, write scripts, and prepare voice assets for this project. Do not publish/upload content or spend paid credits without a clear request.

- For actual scene observations and original premise seeds, read learning/case_studies/animischief-two-shorts.md before drafting similar-format stories.


- For the Dec 8, 2026 six-month creator shortlist, see learning/research_notes/recent-six-month-hindi-anime-comedy-channels.md; it separates exact matches from adjacent channels and flags AI-animation examples.


## Current channel brand

- The user said they made the channel **Mode Mittar**; use that exact display name in project materials unless they correct it. See CHANNEL_IDENTITY.md.
- The core cast is three original recurring friends named **Bablu, Guddu, and Bholu**. Personalities were locked as v1 on 2026-12-08 at the user's request ("khud bana le jo chahiye"): see `characters/README.md`.
- Production now runs through `tools/mm.py` (episode.json → voice batch → render). Read `tools/README.md`, `strategy/30_DAY_PLAN.md` and `scripts/COMEDY_BIBLE.md` before writing or rendering an episode. Other characters may appear as guests, but the three friends remain the center of the channel.


- Monetization deadline and long-form plan: `strategy/MONETIZATION_FEB.md` (YPP thresholds double on 1 Feb 2027). New episode batches go through the two agents in `.claude/agents/` via `/next-episodes`.
- **Before any episode, read `learning/LEARNINGS.md`; after any feedback, numbers or research, add to it.** The creator asked that every day's content be built from what was learned.

## v2 pipeline (10 Dec 2026)
The creator asked to stop using the old v1 assets and let Claude build its own. New work lives in `v2/` (see `v2/README.md`): code-drawn flat 2D characters, Kokoro open-source voices, synthesized sound. Format: "Har Indian ___" narrator-led relatable Shorts.
