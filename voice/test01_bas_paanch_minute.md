# Voice test 01: "Bas paanch minute" (~40 s, 3 voices)

Goal: before a full episode, find out whether ElevenLabs can do what research 03 says our voices need: a sarcastic narrator, screams/laughs on cue, fast turn-taking, interruptions, a flip-flop repetition that speeds up, and a pause before the punch.
Original script (ours). Tool: ElevenLabs Text to Dialogue, model eleven_v3/v4, tags in English, lines in Devanagari.

## Voice sheet (Voice Design prompts)

| Voice | Who | Voice Design prompt | Speed | Tic / signature |
|---|---|---|---|---|
| NARRATOR | Our storyteller who talks to the viewer | Young Indian man, mid-20s, North Indian Hindi accent, casual and conversational, dry sarcastic storyteller voice, slightly raspy, sounds like he is talking to a friend on camera, natural Hinglish | Medium; speeds up when ranting | Starts rants with "देखो..." · sighs before the punch |
| BABLU | Main friend, overacting | Indian teenage boy, 17, energetic and dramatic, slightly high-pitched, talks very fast, overacts every emotion, cracks into a squeak when scared, Delhi accent | Fast | "मम्मी!!" stretched into a squeak · nervous laugh |
| MUMMY | Mom | Indian mother, mid-40s, North Indian accent, sharp and high-pitched, rapid-fire taunting, loud when angry, sweet-sarcastic when suspicious | Very fast | "बेटा..." in a sweet threat · counts on fingers |

Rules: Bablu and Mummy must never sound alike (check pitch + speed). The narrator stays calm-sarcastic even when the others scream; that contrast is the joke.

## Script (paste as dialogue turns)

| # | Speaker | Text (with tags) |
|---|---|---|
| 1 | NARRATOR | [sarcastic] देखो... हर इंडियन घर में एक जादुई शब्द होता है। "बस पाँच मिनट।" [sighs] और ये पाँच मिनट... कभी ख़त्म नहीं होते। |
| 2 | MUMMY | [shouting] बबलू! खाना ठंडा हो रहा है! |
| 3 | BABLU | [lazily, distracted] आया मम्मी... बस पाँच मिनट! |
| 4 | NARRATOR | [deadpan] दो घंटे बाद। |
| 5 | MUMMY | [angry, very fast] पाँच मिनट बोला था! पाँच! घड़ी देख ज़रा! |
| 6 | BABLU | [nervous laugh] मम्मी... मेरी घड़ी में तो अभी चार ही मिनट हुए हैं। |
| 7 | MUMMY | [suspicious, sweetly] अच्छा बेटा? ज़रा दिखा घड़ी। |
| 8 | BABLU | [quickly] नहीं! |
| 9 | MUMMY | दिखा! |
| 10 | BABLU | [faster] नहीं! |
| 11 | MUMMY | [screams] दिखा!! |
| 12 | BABLU | [whispers, scared] मम्मी... घड़ी का सेल... निकाल दिया था। |
| 13 | NARRATOR | [pause] [calmly] और उस दिन बबलू को पता चला... चप्पल में सेल नहीं होता। |
| 14 | BABLU | [screams] मम्मीईईई! |
| 15 | NARRATOR | [laughs] चलती रहती है। |

SFX (added in the mix, not ElevenLabs): chappal whoosh + thwack under line 14, record scratch after 12, dun-dun sting under 13.

## Pass / fail (owner listens once)
- [ ] Line 1 sounds like a real person talking, not reading
- [ ] Mummy and Bablu are clearly different people
- [ ] 8–11 speed up and feel like a real argument
- [ ] The scream in 11 and 14 is a real scream, not a loud read
- [ ] Pause before 13 lands
- [ ] Overall: "maza aaya" yes/no
