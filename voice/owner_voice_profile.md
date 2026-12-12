# Owner voice profile (Ayush), from 2 WhatsApp voice notes, 12 Dec 2026

Reference only (context for the voice, not episode content). Raw files stay private (not in git).

- Ref 1 (10:16 PM note, 44 s, animated): median pitch 135 Hz, range 105–183 Hz.
- Ref 2 (9:42 PM note, 17 s, calmer): median 121 Hz, range 103–145 Hz.
- Recording quality: good. WhatsApp already removes most noise; noise floor about -60 dB, SNR ~47–52 dB, no clipping. No steady hum/tone found.

## Clean chain (ffmpeg, natural, no AI)
`highpass=f=75, afftdn=nr=14:nf=-58:tn=1, adeclick, deesser=i=0.3, acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2, agate=threshold=0.006:ratio=4:range=0.1:attack=3:release=180:knee=4, loudnorm=I=-16:TP=-1.5:LRA=11`
Result: floor about -63 to -69 dB, speech untouched.

## One-actor character shifts (rubberband: formant shift, then pitch with formants kept)
NOT YOUR TYPE approach: one performer, each character = his own acting + a fixed pitch/formant/tempo setting. Plain DSP, so it doesn't sound like AI.

| Character | Formant shift | Total pitch | Tempo | Result median pitch |
|---|---|---|---|---|
| Mummy | +3 st | +7 st | 1.05 | 201 Hz |
| Teacher | +2.5 st | +6 st | 0.88 | 189 Hz |
| Bablu | +1.5 st | +4 st | 1.12 | 170 Hz |
| Papa | -1.5 st | -3 st | 0.95 | 115 Hz |
| Narrator | none | none | 1.0 | his own voice |

Owner verdict on the demos: pending. If the female roles still sound male, use ElevenLabs Voice Changer for those two only.
