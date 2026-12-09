# Project hub

This repository is the single working home for the Hindi animated comedy channel. Keep scripts, original character work, voice materials, content, research, and production notes here so the next collaborator can continue from this page and the linked files.

## Current decisions

- **Channel name:** **Mode Mittar**, as stated by the user.
- **Core premise:** Three recurring original friends get into funny, everyday Hindi/Hinglish situations. Guest characters can appear, while the core trio remains.
- **Core character names:** Bablu, Guddu, and Bholu. Their personalities, roles, designs, and voice mapping are still to be developed.
- **Content approach:** Original scripts and character designs; Shorts first; no AI-generated video. Read [AGENTS.md](AGENTS.md) for the complete creative and production rules.
- **Voice references:** The user supplied private sample recordings for Bablu, Guddu, and Bholu. They are reference samples, not final dialogue recordings or a locked casting decision. Keep them private.

## Start here (2026-12-08)

- **Plan:** [30-day growth plan](strategy/30_DAY_PLAN.md) — target, maths, series, calendar, metrics.
- **Monetization (deadline 31 Jan 2027):** [Feb monetization plan](strategy/MONETIZATION_FEB.md) — YPP rule change, long-form Sundays, Days 11–20 hooks.
- **Pipeline:** run `/next-episodes` in Claude Code → `mm-analyst` writes a brief from `learning/stats/`, `mm-writer` turns it into episodes.
- **Research:** [competitor Shorts scan](learning/research_notes/2026-12-08-competitor-shorts-scan.md).
- **Who the trio are:** [character bible v1](characters/README.md) · **How we write jokes:** [comedy bible](scripts/COMEDY_BIBLE.md).
- **Episodes (Days 1–10):** `content/episodes/<id>/episode.json`, readable scripts in `scripts/ep0*.md`.
- **Make a video:** [tools guide](tools/README.md) — voice batch → render → upload pack.

## Where things live

| Folder or file | Purpose | Start here |
|---|---|---|
| `scripts/` | Shorts and video scripts | [Script template](scripts/TEMPLATE.md), [first Short: Uppercase ka chakkar](scripts/short_001_uppercase_ka_chakkar.md), [voice audition 01](scripts/voice_audition_01_ek_samosa.md) |
| `content/shorts/short_001_uppercase_ka_chakkar/` | First Short production tracker and future editable/export files | [Production steps](content/shorts/short_001_uppercase_ka_chakkar/README.md) |
| `learning/free-tools-and-production-workflow.md` | Current no-AI-video creation workflow | [Starter tool guide](learning/free-tools-and-production-workflow.md) |
| `learning/reports/Free anime and voice workflow.md` | Source-backed beginner workflow for art, animation, editing, and voice | [Production workflow report](learning/reports/Free%20anime%20and%20voice%20workflow.md) |
| `characters/` | Original character concepts and source artwork | [Character notes](characters/README.md) |
| `voice/` | Voice workflow, auditions, and reference samples | [Voice guide](voice/README.md) |
| `audio/` | Character motifs, original sound effects, and the audio workflow | [Sound identity guide](audio/README.md) |
| `voice/reference_samples/chatterbox-test/` | Copies of the supplied Hindi/English Chatterbox test renders | [Voice audition 01](scripts/voice_audition_01_ek_samosa.md) |
| `voice/reference_samples/chatterbox-refs/` | Cleared voice reference WAVs for local auditions | [Voice guide](voice/README.md) |
| `voice/generate_character_voiceovers.py` | Adapted local Chatterbox generator | [Voice guide](voice/README.md) |
| `voice/batches/` | Reproducible voice audition/generation inputs | [Guddu and Bholu clone preview](voice/batches/audition_007_user_voice_demo.json), [latest speed refinements](voice/batches/audition_006_user_tweaks.json) |
| `voice/auditions/` | Local-only generated candidate audio | [Voice guide](voice/README.md) |
| `content/shorts/` | Short-form exports and working assets | [Content guide](content/README.md) |
| `content/videos/` | Long-form video exports and working assets | [Content guide](content/README.md) |
| `content/templates/` | Reusable per-video publishing pack and starter cover renderer | [Publishing pack template](content/templates/README.md) |
| `content/templates/` | Reusable per-video publishing pack and cover renderer | [Publishing pack template](content/templates/README.md) |
| `content/thumbnails/` | Thumbnail drafts and exports | [Content guide](content/README.md) |
| `content/assets/` | Third-party asset license and attribution records | [Credits log](content/assets/credits.md) |
| `learning/` | Research, case studies, ideas, and experiments | [Learning index](learning/README.md) |
| `strategy/` | 30-day plan and calendar | [30-day plan](strategy/30_DAY_PLAN.md) |
| `content/episodes/` | One folder per episode: `episode.json` (source of truth), `publish/` (cover, SRT, upload copy), `out/` (renders, git-ignored) | [Tools guide](tools/README.md) |
| `tools/` | Renderer, voice batch writer, SFX/music synthesizer | [Tools guide](tools/README.md) |
| `audio/sfx_kit/`, `audio/music_kit/` | Original synthesized SFX and music beds | [Sound kit](audio/README.md) |
| `branding/fonts/` | Baloo 2 (OFL) used for captions and on-screen text | `OFL-Baloo2.txt` |
| `CHECKLIST.md` | Pre-export and publishing checks | [Checklist](CHECKLIST.md) |
| `CHANNEL_IDENTITY.md` | Channel premise and brand decisions | [Channel identity](CHANNEL_IDENTITY.md) |
| `branding/` | Logo, channel banner, watermark, and copy-ready descriptions | [Branding and About copy](branding/ABOUT_AND_DESCRIPTIONS.md) |

## Keep this hub current

When project work changes, update the file that owns the detail and any index or README that points to it. Add new project files under the matching folder here; do not create a second working copy under another `D:\practise` project. Keep external originals intact when bringing in copies, and record where a copy came from when that context matters. Update this hub when a decision changes, a new working folder is added, or a file is moved.

## Reference audio copy

The 13 user-supplied files from `D:\practise\my-youtube\out\chatterbox-test\` have been copied into `voice/reference_samples/chatterbox-test/`. The original files remain in their source folder. Use the copies in this repo for auditions and reference; do not overwrite them with edited or generated audio. Save new takes in a separate dated folder under `voice/`.

## Latest deliverable

- First channel-intro Short: [Quality Pass script](scripts/short_002_character_intro.md)
- Production notes and review status: [Short 002 status](content/shorts/short_002_character_intro/README.md)
- Manual animation renderer: [Short 002 renderer](content/shorts/short_002_character_intro/render_short.py)
- Voice batch definition: [Short 002 Hindi dialogue](voice/batches/short_002_take_01.json)
- Original cast sound IDs: [audio sound identity guide](audio/README.md)
- Per-video publishing folder: [Short 002 YouTube pack](content/shorts/short_002_character_intro/publishing/youtube.md) · [Instagram Reel pack](content/shorts/short_002_character_intro/publishing/instagram.md) · [Hindi SRT draft](content/shorts/short_002_character_intro/publishing/subtitles.srt)
- Episode cover source: [cover renderer](content/shorts/short_002_character_intro/publishing/make_episode_cover.py)
- The old election text/SFX animatic is superseded; the v3 spoken review render is still being generated and must be reviewed before any upload.
- Previous text-card render: [superseded v1 MP4](content/shorts/short_002_character_intro/mode_mittar_intro_v1.mp4)
- Per-video YouTube/Instagram package and subtitle drafts: [Short 002 publishing pack](content/shorts/short_002_character_intro/publishing/youtube.md)
