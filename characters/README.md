# Character bible — v1 (2026-12-08)

The creator asked Claude to lock the personalities ("khud bana le jo chahiye"). This is v1. Change it only after real audience data, and update `strategy/30_DAY_PLAN.md` §3 if you do.

Avoid recognizable anime characters, franchise marks, copied outfits and signature designs. All three are original.

## The engine

**Bablu proposes → Guddu warns → Bholu wrecks it (or saves it by accident) → Bablu pays the price.**
Every episode should be explainable with this sentence. When a script feels flat, check which of the four steps is missing.

---

## Bablu — the self-declared leader

- **Look:** red bomber jacket, white tee, orange headband, spiky hair, confident open-palm pose. Colour key: red `#E23B3B` + orange.
- **Role:** the jugaadu. Every problem has a "foolproof plan". He is the one who says yes to the dare.
- **Core contradiction:** acts like a CEO, has ₹37 in his wallet.
- **Wants:** to be rich, famous or right — today, with no effort.
- **Comic flaw:** never reads the fine print; spends other people's money; doubles down when wrong.
- **Speech:** fast, loud, pitches every idea like a startup founder. Uses English business words wrongly («ये है हमारा USP — यूनिक समोसा प्लान»).
- **Catchphrases (original):** «प्लान मेरा, टेंशन तुम लो।» · «भाई, भरोसा रख।» · «ये तो प्लान का हिस्सा था।» (after it fails)
- **Signature sound:** three-note brass-like rise (`audio/sound_ids/v1/bablu_intro_v1.wav`) + a short "ka-ching" when he smells money (`audio/sfx_kit/bablu_kaching.wav`).
- **Running gags:** his wallet only ever has ₹37; he calls every disaster "learning experience".
- **Default poses needed:** confident point, hands on hips, shocked (both hands on head), begging, smug arms-crossed.

## Guddu — the logical topper

- **Look:** blue shirt, dark trousers, glasses, neat hair, adjusts glasses before every fact. Colour key: blue `#4F7BE0`.
- **Role:** the straight man. The only one who reads instructions, counts change and knows the rules.
- **Core contradiction:** always right, always ignored, always ends up paying.
- **Wants:** for things to make sense (and to get his money back).
- **Comic flaw:** over-thinks; applies strict logic to absurd situations (asks the bhoot for ID proof); can't say no to his friends.
- **Speech:** slow, flat, precise. Numbers and percentages. Never shouts — when he finally does, it's the punchline.
- **Catchphrases (original):** «मैंने पहले ही बोला था।» · «टेक्निकली...» · «मैं लिख के दे सकता हूँ।»
- **Signature sound:** two dry plucks + a clean check ding (`guddu_intro_v1.wav`); calculator beeps (`guddu_calc.wav`).
- **Running gags:** carries a calculator/notebook; keeps a list of how much the others owe him («बबलू, अब तक ₹4,320»).
- **Default poses needed:** adjusting glasses, facepalm, pointing at notebook, deadpan stare, rare shout.

## Bholu — the innocent foodie

- **Look:** yellow-and-teal hoodie, messy curly hair, big grin, thumbs-up, scratches his head when confused. Colour key: yellow `#FFC531` + teal.
- **Role:** the chaos. He does not mean harm; he just takes every word literally and is always hungry.
- **Core contradiction:** the dumbest plan-follower who accidentally becomes the genius (or the reason it all collapses).
- **Wants:** food. Then sleep. Then more food.
- **Comic flaw:** literal-mindedness («अपर-केस» = a giant B on top of the phone), cannot resist anything edible, says the honest thing at the worst moment.
- **Speech:** warm, slow, sincere, a little slurred when eating. Asks innocent questions that destroy the plan.
- **Catchphrases (original):** «कुछ खाने को है?» · «मैंने क्या किया?» · «बस एक बाइट।»
- **Signature sound:** warm bouncy three-note motif (`bholu_intro_v1.wav`) + crunch/bite (`samosa_bite_v1.wav`) + a happy "boing" (`bholu_boing.wav`).
- **Running gags:** eats the evidence; befriends the scary thing (the bhoot, the gym trainer, the rishtedaar aunty).
- **Default poses needed:** thumbs-up grin, scratching head, eating, sleeping, hugging something.

---

## Recurring guests (voice and props first, full art later)

Guests are drawn simply or kept off-screen. Their lines are short so one voice reference can cover them.

| Guest | Shown as | Role |
|---|---|---|
| **मम्मी** (Bablu's mummy) | Off-screen voice + a flying chappal prop | The final boss. Her "5 minute" is 2 hours. |
| **पापा** | Off-screen voice / newspaper prop | The TV-remote owner; one-word answers. |
| **भूतू (Bhootu)** — the bhoot, added 2026-12-09 | Procedural lavender ghost with big eyes, a black handlebar moustache and a small orange pagdi (`art.draw_bhoot`, style `bhootu`); mood `spicy` turns him red with steam | A 150-year-old haveli ghost who thinks he is terrifying and loses every time to desi logic, mirchi and Bablu's pricing. Filmy, dramatic, secretly a mummy's boy («मम्मी, यहाँ इंसान डरावने हैं»). Catchphrase: «वूऊऊ... मैं भूतू!». Series star of भूत बंगला. |
| **शर्मा आंटी** | Off-screen voice | The rishtedaar who asks «आगे का क्या प्लान है?» |
| **काउंटर वाला भैया** | Off-screen voice + bill printer prop | Delivers every बिल फाड़ total. |

## Artwork status

Current active cut-outs (3D-anime style, one pose each):

- `bablu.png`, `guddu.png`, `bholu.png` (same as `enhanced_v1/*_3d_anime.png`)
- Mouth variants for lip-sync: `enhanced_v1/bablu_mouth_closed.png`, `enhanced_v1/bholu_mouth_closed.png`, `enhanced_v1/guddu_mouth_open.png`

These are static artwork; motion is created by the renderer (`tools/mm/`): lip-sync from the voice audio (closed / half / open), idle breathing, talk bounce, emotion moves (shock jump, angry shake, sad droop, happy bounce), anime emotes (sweat drop, anger mark, sparkles, shock lines, question mark, tears) and camera moves. No AI video.

### Art wish-list (adds the most comedy per image)

Make these with the same tool/style as the current art, same canvas size per character, transparent background, character standing in the same spot so poses can swap cleanly. Name them `characters/poses/<name>_<pose>.png`. The renderer picks them up automatically when they exist and falls back to the base pose when they don't.

| Priority | Pose file | Used for |
|---|---|---|
| 1 | `<name>_shock.png` (both hands on head, eyes wide) | Every reveal / bill total |
| 1 | `<name>_happy.png` | Plan pitch, good news |
| 1 | `<name>_angry.png` | Guddu's rare shout, Bablu blaming |
| 2 | `<name>_sad.png` | After the bill / failure |
| 2 | `bholu_eating.png`, `guddu_facepalm.png`, `bablu_point.png` | Signature beats |
| 3 | Mouth shapes `<name>_mouth_aa.png`, `_ee.png`, `_oo.png` | Better lip-sync than open/half/closed |

## Character sheet template (for new guests)

- **Name / role:**
- **Core contradiction:**
- **Wants:**
- **Comic flaw:**
- **Speech pattern / catchphrase (original):**
- **Silhouette and distinguishing details:**
- **Palette:**
- **Expression / pose set:**
- **Relationships and recurring bit:**
- **Continuity notes:**
