# Visual study of top Hindi animated comedy Shorts (2026-12-08)

Method: watched in the browser with screenshots every ~2 s. Transcripts were NOT pulled (that route was refused, so it was not used).
Only structure and craft are noted here. No lines or gags are copied.

## Observed (FACT, 2026-12-08)
- MJO "8 Balls 22 Run" (youtube.com/shorts/dblqUpPn9XA): a single home room set, 3D-style characters,
  a big caption bar pinned at the top, shots that cut between a face close-up and a two-shot every ~2–4 s, and long silent reaction holds on faces.
- The joke reads from faces and body positions as much as from words: a character covers his face with his hands, or one sits small in the corner while the other looms.

## Lessons for Mode Mittar (HYPOTHESIS, to test)
1. **Silent beats are jokes too.** Add 1–2 dialogue-free action beats per Short (a sneak, a freeze, a thrown chappal). Dialogue sets them up; the action pays them off.
2. **Show the crime before the confession.** Let the viewer see Bholu take the samosa while the others argue. Dramatic irony is funnier than an after-the-fact reveal.
3. **Cut on every line.** Speaker close-up → wide reaction → close-up. Never hold one framing for more than ~3 s.
4. **Freeze + text card on the peak.** Speedlines, desaturation or a short caption ("समोसा ???") give the laugh a beat to land.
5. **Physical button at the end.** End on an action (chappal, faint, door slam) after the last line, not on the line itself. This also helps the loop.
6. **One prop that tells the setup without words.** The "मत छूना!" sign is an example.

## Applied
- `content/episodes/demo_samosa_v2`: restaged with the same old takes. Adds an argument beat with the samosa sliding to Bholu, a halo on Bholu, a freeze with speedlines, a rain cloud over Bablu, and a chappal → dizzy-faint end card.
- Renderer: the move system (enter/exit/sneak/jump/faint/spin/knock/shrink/grow/tremble/float/lean_in), prop paths (throw/slide/vanish), freeze/spotlight/speedlines fx, halo/rain/stars/drool emotes, and the labelled `sign` prop.
