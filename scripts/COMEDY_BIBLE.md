# Comedy bible — how Mode Mittar writes "bakchodiyaan"

Read this before writing any episode. It sits on top of `AGENTS.md` (originality rules) and `characters/README.md` (who the trio are).

## 1. What our comedy is (and isn't)

- **Is:** silly, chaotic, warm, desi, relatable. The joke is on the situation or on the trio's own flaws.
- **Isn't:** gaali, body-shaming, caste/religion/region jokes, punching down, sexual jokes, copied meme audio, real celebrities, politics. "Bakchodi" means nonsense, not abuse.
- **Test:** would a 16-year-old share it in the family group *and* the friends group? If only one, rewrite.

## 2. The shape of every Short

```
HOOK (0–2s)      Problem already happening + stakes in ≤7 words + on-screen hook text
SETUP (2–8s)     Bablu's plan / the rule / the price. One sentence.
ESCALATE 1       It goes a bit wrong. Guddu warns.
ESCALATE 2       It goes very wrong. A number grows, a prop appears, a sound hits.
TURN (last 5s)   Bholu's literal move or the twist nobody expected.
BUTTON (last 2s) One-line punch or reaction. Optional loop/Part-2 tease. Then cut.
```

Short gags (10 सेकंड बकचोदी) collapse this to HOOK → TURN → BUTTON.

## 3. Joke tools we use

| Tool | How | Example |
|---|---|---|
| **Literal take** (Bholu) | A phrase means two things; Bholu picks the physical one | "Uppercase" → giant B above the phone |
| **Escalating number** | Show a counter that keeps rising; each jump gets a bigger sound | ₹0 → ₹120 → ₹840 → ₹1,840 |
| **Rule of three** | Two normal items, third absurd | «चाय, समोसा... और दुकान का वाई-फाई राउटर» |
| **Reversal** | The scary/powerful one loses to something ordinary | The bhoot runs away from mummy's chappal |
| **Callback** | A line from the start returns at the end with new meaning | «प्लान मेरा, टेंशन तुम लो» → Bablu now holds the bill |
| **Deadpan contrast** | Chaos all around; Guddu calmly states a fact | «टेक्निकली, ये भूत नहीं, किरायेदार है।» |
| **Understatement button** | After a disaster, someone calls it tiny | «छोटा सा लॉस है।» (house is on fire) |
| **Running gag** | Repeats across episodes, gets a reaction from fans | Bablu's ₹37 wallet; Guddu's "owed" list |

## 4. Writing Hindi for voice

- Write dialogue in **Devanagari** (Chatterbox and the human voice both read it better). Spell English words the way they are spoken: वाई-फाई, पासवर्ड, ऑफर, बिल, प्लान.
- Lines ≤ 12 words. One idea per line. Short words land punchlines.
- End sentences with «।» or «?». Use «...» for a pause before a punchline (the voice and captions both respect it).
- Numbers: write them as words in the spoken line (एक हज़ार आठ सौ चालीस) and as digits in on-screen text (₹1,840).
- Read every line aloud. If you stumble, the voice model will too.

## 5. Sound grammar (with `audio/README.md`)

- Each character's sting plays **only** on a meaningful entrance or reaction — not every line.
- **Silence 0.3–0.6s before the punchline**, then one hit. Never stack two effects on one beat.
- Numbers going up = rising "ding" per jump; the final total = **dramatic hit** + camera shake.
- Bhoot scenes: low drone bed + door creak; the reveal is silence then a comic "boing" instead of a scream.
- Music bed under dialogue at low volume; it **ducks automatically** under voices and **cuts out** for the stare before the punchline.

## 6. Visual grammar

- Speaker gets the close-up; listeners react in small frames (the renderer does this by default).
- **Zoom punch** on the line that matters. **Shake** on shock/totals. **Whip pan** between places.
- Emotes: sweat drop (nervous), anger mark (Guddu losing it), sparkles (Bablu's idea), shock lines (reveal), question mark (Bholu confused), tears (bill total).
- On-screen text: only hook text, numbers, signs and time cards («2 घंटे बाद...»). Captions handle dialogue.

## 7. Before you hand over a script

- [ ] Frame 1 shows the problem; first line states stakes in ≤7 words.
- [ ] The engine is present: propose → warn → wreck → price.
- [ ] Something changes every 2–3 seconds.
- [ ] Punchline in the last 3 seconds, silence before it.
- [ ] Every line ≤12 words, Devanagari, read aloud once.
- [ ] Nothing copied: no existing meme audio, scene, character or catchphrase.
- [ ] Title, pinned comment and hook text written (in `episode.json`).


## Silent beats and movement (added 2026-12-08, see learning/case_studies/2026-12-08-top-shorts-visual-study.md)
- Every Short gets at least one **dialogue-free action beat** (`"act"` beat): sneak, prop slide, chappal throw, faint, door slam.
- Show the viewer the "crime" while the other characters are busy (dramatic irony), then let the dialogue confess it.
- On the peak, use a `freeze`/`speedlines` fx plus a 2–3 word text card.
- End on a physical button after the last line.
- Beat fields: `"move": {"bholu": "faint_left"}`, `"move_dur"`; prop `"path": {"to": [x, y], "dur", "arc", "spin", "delay", "vanish"}`;
  `"fx": ["freeze", "spotlight", "speedlines"]` (`"spot": [x, y, r]`); emotes `halo`, `rain`, `stars`, `drool`; prop `sign` with `"label"`.
- Behind a table, faint toward the centre of frame (a character on the right side uses `faint_left`).
