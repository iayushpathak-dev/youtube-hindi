# Trial 01: "Bas paanch minute", full audio scene

Input: ElevenLabs Text to Dialogue render (eleven_v4, history KqFB7a9BNNLDjsjrFICN), downloaded as mm_test01_v4_dialogue.mp3.
Line timings found by `segment_by_pitch.py` (speaker identified by pitch: Narrator ~130–170 Hz, Bablu ~220–310 Hz, Mummy ~400–490 Hz; the whisper line has no pitch).
`mix.py` adds music beds (chill_bounce, sneaky), ducked 7 dB under dialogue, plus SFX on beats, all from main's original kit (audio/sfx_kit, audio/music_kit). Final loudnorm -14 LUFS → 42.9 s mp3.
Owner verdict: pending.

## v2 (12 Dec, after owner feedback "its good, real SFX daal, background music thoda interesting")
- 15 SFX generated with ElevenLabs Sound Effects (prompt_influence 0.6): phone_vibrate, whoosh_time, clock_tick, angry_steps, gulp, heartbeat, riser, drama_hit (dhol boom + orchestral stab), record_scratch, crickets, sting (brass + tabla), chappal_whoosh, chappal_slap, boing, sad_trombone.
- 3 music cues with ElevenLabs Music (instrumental): music_playful (tabla, sitar riff, pizzicato, funky bass, 105 bpm, 20 s), music_sneaky (pizzicato bass, clarinet, bansuri, 14 s), music_outro (dhol + brass, 6 s).
- Generated on the owner's paid Creator plan (commercial use). Prompts are listed in this README; the files are kept out of git.
- Mix (`mix_v2_real_sfx.py`): SFX levelled by RMS with a -6 dBFS peak cap; music ducked 9 dB under dialogue; the sneaky cue ends exactly on the record scratch (32.3 s); the outro starts after the last line. -14 LUFS, 47.6 s.
- Note: the ElevenLabs slap came out very quiet, so it's layered with the old kit slap for punch.
