# Blender pipeline (test 01, 13 Dec 2026)

The owner picked "free software on my PC" after the code-only tests felt basic/stiff. Blender 5.3 is installed on his Windows PC; Claude drives it through computer use (Scripting tab → Python console → `exec(open(...).read())`).

Flow:
1. `parts.py` (cloud) draws every rig part in the classic look (heads per expression × 5 mouths + blink, torso, upper/lower arm, hand, upper/lower leg, shoe, Mummy's skirt, props, background, foreground plant, contact shadow) → `parts/` + `parts.json` (pivots, joint offsets).
2. `anim_export.py` (cloud) bakes the motion per frame at 30 fps: two-bone IK arms, eased keys with overshoot, walk cycle, anticipation → squash/stretch, lip-sync from the voice stem, blinks, camera path → `anim.json`.
3. Copy both to `C:\Users\FITPASSUSER\Downloads\ModeMittar\` (device_commit_files).
4. `build_scene.py` (run in Blender): image planes on empties (shoulder → elbow → wrist, hip → knee → ankle), all keyframed. Perspective camera with real depth: background 3 m behind, foreground plant 3 m in front (parallax), depth of field, motion blur, EEVEE 1080x1920. `MM_MODE='still'` renders 5 check frames; `MM_MODE='video'` renders the mp4. In Blender 5.x, video needs `image_settings.media_type = 'VIDEO'` before `file_format = 'FFMPEG'`.
5. `post.py` (cloud) adds the word-by-word Devanagari captions and the trial 02 audio.

Owner verdict on test 01: pending.
