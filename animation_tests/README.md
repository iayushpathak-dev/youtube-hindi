# Animation format tests on trial 02 audio (12 Dec 2026)

Three looks, same 47.6 s audio ("Bas paanch minute", ElevenLabs voices + SFX + music):

| | Style | How it's made |
|---|---|---|
| A | GitHub repo style | main's own renderer (`tools/mm/render.py`, clean style) with the v1 Bablu art. `trial02_repo_style_episode.json`: per-line audio cut from the dialogue stem, pauses solved so every line starts at its original time; mummy and narrator are off-screen speakers (the renderer has no art for them). 1080x1920/30 fps, audio swapped for the trial 02 mix. |
| B | Flat cartoon (NOT YOUR TYPE-inspired craft, own designs) | `toon.py flat`: procedural characters (Mittar, Bablu, Mummy) with 7 expressions and 4 mouth shapes driven by the voice; hard cuts per line, zoom punches, shake, speed-line backgrounds, a freeze-frame on the record scratch, a chappal throw, word-by-word Devanagari captions. 720x1280/24 fps. |
| C | Motion comic (common YouTube comic-dub format) | `toon.py comic`: the same characters inside comic panels that slide in; speech bubbles fill word by word, narrator caption boxes, halftone paper, big SFX lettering (धड़ाम!, SCRRRATCH!, ठप्प!!). |

Line timings come from pitch-based speaker segmentation of the v4 dialogue (see voice/trial01).
Owner verdict: pending.

## Owner feedback 1 (12 Dec, 23:32)
B ("flat cartoon") picked; A and C rejected. B is "okay but not upload quality": needs to be more interactive, not one character per frame. Voice approved. SFX: more variety, real and funny. The owner will share a reference video for the final polish.

## B v2 (`toon2.py`)
- Rigged characters: head, torso, two arms and two legs (saree skirt for Mummy) are separate parts that rotate on pivots. Props sit in the hand (phone, watch, chappal); blinks every ~3.7 s.
- Both characters share the frame and react: Mummy at the door → storms in (walk) → finger-wag over Bablu, who flinches (squash and jump) → he hides the wrist behind his back → tug of war on "dikha/nahi" (rubber arm line, camera snaps to each speaker) → whisper (Bablu shrinks, Mummy towers in silhouette) → freeze-frame with the narrator walking in front, then Mummy unfreezes in colour and picks up the chappal → wind-up throw, spinning chappal, hit, circling stars → narrator laughs while Mummy chases Bablu behind him.
- Background life: ceiling fan, wall clock (spins on the time skip), phone glow, buzz rings, multiplying sweat drops. The camera moves continuously (eased keyframes plus handheld drift).
- `voice/trial01/mix_v3_more_sfx.py`: 18 more ElevenLabs SFX (bangles, pressure cooker, mobile game, stomp, door bang, audience gasp, rubber stretch, zoom whooshes, freeze clunk, chappal spin, body thud, dizzy birds, chase run, sitcom laugh, room tone and kitchen ambience beds, ding).

## Owner feedback 2 (12 Dec, 23:45)
"2D kar, it's good but not like that": wants a **classic Indian TV cartoon look** (thick outlines, bright colours, round chubby characters; style only, no show's characters), **smooth cartoon movement**, **new character designs**, and free tools only (Claude builds everything in Python).

## Classic 2D v1 (`classic.py`, `classic_test.py`)
- New cast drawn from bezier shapes: Mittar (narrator: curly hair, round glasses, yellow kurta), Bablu (cowlick, orange headband, red tee with star badge), Mummy (bun with gajra, sindoor, bindi, purple saree with gold pallu, bangles). One cel-shadow tone, big shiny eyes, 6 expressions, 5 mouth shapes, bendable tapered limbs, mitten hands.
- Bright bedroom background in the same style.
- 8 s smooth-motion test (17.0–25.3 s of trial 02): eased keyframes with overshoot, walk cycle, finger-wag, anticipation → squash/stretch flinch, hand hiding behind the back, blinks, camera push and refocus.
- Owner verdict: pending.
