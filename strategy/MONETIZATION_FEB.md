# Mode Mittar — monetization plan (written 2026-12-09)

**Creator's goal:** strong growth in a month and monetization by end of Feb 2027.
**Sits on top of:** `strategy/30_DAY_PLAN.md` (series, hook contract, calendar Days 1–10). This file changes the target dates and adds long-form.

## 1. The rule change that decides everything

YouTube Partner Program (ads + Premium revenue), checked 2026-12-09:

| Applying | Subscribers | **and** one of |
|---|---|---|
| **Up to 31 Jan 2027** | 1,000 | 4,000 public **long-form** watch hours (12 months) **or** 10M public Shorts views (90 days) |
| **From 1 Feb 2027** | 1,000 | **8,000** watch hours (365 days) **or** **20M** Shorts views (90 days) |

Sources: [YouTube Help — YPP eligibility](https://support.google.com/youtube/answer/72851), [vidIQ summary of the 2027 change](https://vidiq.com/blog/post/youtube-partner-program-changes-2027/), [9to5Google](https://9to5google.com/?p=725423). Not confirmed by any source: whether an application sent before 1 Feb is judged on the old numbers. Re-check YouTube Studio → Earn in January.

**So the real deadline is 31 January, not end of Feb.** After 1 Feb the bar doubles.

## 2. Honest maths

- **Shorts path (10M views in 90 days)** ≈ 110K views every day for 3 months. Only realistic if several Shorts go properly viral. Treat as a bonus, not the plan.
- **Long-form path (4,000 hours = 240,000 minutes)**. Shorts watch time does **not** count.
  - 8-min video, people watch ~3.5 min → about **69,000 long-form views** in total by 31 Jan.
  - Spread over 7 long-form uploads ≈ 10K views each. Hard for a new channel, but this is the only path a daily Shorts channel controls.
- **1,000 subscribers**: at our target 5 subs per 1,000 Short views → ~200K Short views. Long-form converts better.
- **Realistic odds:** full monetization by 31 Jan is a stretch goal (my guess: maybe 1 in 5, depends on one or two hits). By end of Feb under the new rules it is less likely. We plan for the stretch and judge weekly.

## 3. What changes from the 30-day plan

1. **Shorts stay daily** (subscriber + discovery engine). Upload time test stays.
2. **One long-form every Sunday from 20 Dec** (4–12 min, 9:16 or 16:9; anything over 3 min counts as long-form). Every Short links it as *Related video*. Each long-form must add new scenes, not only stitched Shorts, to stay clear of the "reused/repetitive content" rule.
3. **End-screen + pinned link** on every long-form to the next long-form (binge = watch hours).
4. **Part 2 rule stays:** any Short at 2× channel median in 48h → Part 2 next day, and the full story becomes the next long-form.
5. Numbers go in `learning/stats/` every 2–3 days, then run `/next-episodes` (the 2-agent pipeline below).

## 4. Checkpoints (cumulative)

| Date | Subscribers | Long-form watch hours | Shorts views | If behind |
|---|---:|---:|---:|---|
| Sun 20 Dec | 100 | — | 30K | Fix hooks (viewed-vs-swiped) |
| Thu 31 Dec | 350 | 300 | 150K | Double the best series; Part 2s |
| Fri 15 Jan | 700 | 1,500 | 400K | Two long-forms a week |
| Sun 31 Jan | **1,000** | **4,000** | 700K+ | Apply the day both are met |

## 5. Long-form calendar (Sundays)

| Date | Working title | Built from |
|---|---|---|
| Sun 20 Dec | मोड मित्तर — पहला हफ़्ता (Ep 1–7 + नया एंडिंग सीन) | Days 1–7 + 2 new bridge scenes |
| Sun 27 Dec | भूत बंगला: पूरी कहानी — ₹500 वाला PG 👻 | Days 3, 8, 13, 18 + new final night |
| Sun 3 Jan | ₹2,000 में Goa trip 🚌😭 | New 10-min adventure, bill counter running all video |
| Sun 10 Jan | शादी में 24 घंटे 💸 | Day 7 expanded + new scenes |
| Sun 17 Jan | Exam से पहले वाली रात 📚 | New; board-exam season |
| Sun 24 Jan | Part 2 of the best long-form so far | Data-driven |
| Sun 31 Jan | Best of Season 1 + bloopers | Compile |

## 6. Next 10 Shorts — hooks ready (Days 11–20)

Frame 1 · first spoken line · on-screen hook text · title. The writer agent turns these into `episode.json`.

| Day | Frame 1 | First line | Hook text | Title |
|---:|---|---|---|---|
| 11 Sun 20 Dec | A "FREE" offer paper; Guddu pulls the tiny `*` and the T&C scroll rolls out of the door | Guddu: «रुको... नीचे छोटा सा स्टार है।» | Free… *conditions apply 😭 | Free offer… par ye STAR (*) dekha? 😭 |
| 12 Mon 21 Dec | Gym counter, bill on ₹0, Bholu already on his 3rd shake | Bablu: «फ्री ट्रायल है, जितना चाहो!» | फ्री ट्रायल = ₹3,600?? | बिल फाड़ \| Gym ka FREE trial ₹3,600 ka pada 💪😭 |
| 13 Tue 22 Dec | Selfie flash in the dark; 4 faces in the photo, 3 friends | Bholu: «सेल्फ़ी में चौथा कौन है?» | सेल्फ़ी में 4 लोग? 👻 | भूत बंगला \| Raat 12 baje selfie… 4th kaun hai? 👻 |
| 14 Wed 23 Dec | Whole family frozen, Wi-Fi icon with a red cross | Papa (off): «वाई-फाई किसने बदला?!» | घर का वाई-फाई गायब 😱 | Ghar ka Wi-Fi password kisne badla? 😱 \| घर वाले |
| 15 Thu 24 Dec | ₹100 note on a gift box, Bablu sweating | Bablu: «सौ रुपये में गिफ़्ट? आसान!» | ₹100 का Secret Santa 🎁 | ₹100 ka Secret Santa 🎁😂 \| बबलू का मास्टरप्लान |
| 16 Fri 25 Dec | Christmas cake with a bite gone, Bholu's cheeks full | Guddu: «केक का टुकड़ा कहाँ गया?» | केक की "टेस्टिंग" 🎂 | Christmas cake ki "testing" 🎂😂 |
| 17 Sat 26 Dec | Bill counter on ₹99 at the cinema counter | Bablu: «टिकट सिर्फ़ निन्यानवे का!» | ₹99 टिकट, ₹1,450 बिल 🍿 | बिल फाड़ \| ₹99 ka ticket, ₹1,450 ka popcorn 🍿😭 |
| 18 Sun 27 Dec | The bhoot shivering under a razai | Bhoot: «भाई... रज़ाई मिलेगी?» | भूत को ठंड लगी 🥶 | भूत बंगला \| Bhoot ko bhi lagi THAND 🥶👻 |
| 19 Mon 28 Dec | TV remote flying in slow motion | Bablu: «रिमोट मेरा है!» | रिमोट युद्ध 📺 | Papa vs remote — घर का युद्ध 📺😂 \| घर वाले |
| 20 Tue 29 Dec | Club gate sign: FREE ENTRY *dress code | Bablu: «न्यू ईयर पार्टी, फ्री एंट्री!» | Free entry… *dress code 🎉 | New Year party ki FREE entry 🎉😭 \| मास्टरप्लान |

Payoff seeds (writer can change): 11 last condition = "बबलू 10 साल बर्तन धोएगा"; 12 trainer adopts Bholu as protein partner and Bablu pays; 13 bhoot asks to be tagged and gets more likes than Bablu; 14 mummy changed it to "padhaikaro123"; 15 the same ₹100 note goes round the circle and Bholu's gift is a samosa; 16 cake now only says "Christmas" — «मैंने सिर्फ़ मैरी खाया»; 17 they miss the movie in the popcorn queue; 18 Bholu lends his hoodie, Guddu: «टेक्निकली, अब हीटर का बिल भी इसका»; 19 mummy takes the remote for her serial; 20 dress code is "formal", they arrive in shaadi sherwanis from Day 7.

## 7. The 2-agent pipeline

```
learning/stats/*.csv  ─┐
episodes + research   ─┼─►  mm-analyst  ──►  strategy/briefs/<date>-brief.md  ──►  mm-writer  ──►  content/episodes/<id>/episode.json
festival calendar     ─┘    (what & why)                                            (hook, script, title, cover text, pinned comment)
```

- Agents: `.claude/agents/mm-analyst.md`, `.claude/agents/mm-writer.md`.
- Run both in Claude Code from the repo folder: **`/next-episodes 7`** (or `/next-episodes 5 long-form`).
- Creator's part stays the same: voice → `python tools/mm.py render <id>` → watch on phone → upload.
