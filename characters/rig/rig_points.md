# 3D cut-out rig points (measured 2026-12-10 on characters/enhanced_v1/*_3d_anime.png, original pixels)

Creator decision 2026-12-10: keep the 3D look, but add movement like the 2D test ("3D mm movement 2d jaisa").

## Bablu (1024x1536)
| Part | Position |
|---|---|
| Eye L (screen-left) | centre (474,226), rx 23, ry 13 |
| Eye R | centre (555,198), rx 20, ry 16 (tilted) |
| Brow L | x 439–499, y 200–215 |
| Brow R | x 515–572, y 155–200 |
| Mouth (open in base) | x 500–566, y 242–290, centre (533,266) |
| Neck pivot | (~520, 305) |
| Arm out (screen-left) | shoulder pivot ~(404,342); open hand reaches x≈100, y≈280–420. Rotates without uncovering the torso. |
| Arm (screen-right) | hand on hip, shoulder ~(621,342). Keep it static. |

## Guddu (733x2145)
| Part | Position |
|---|---|
| Eye L | centre (268,249), rx 25, ry 9 |
| Eye R | centre (357,219), rx 20, ry 14 |
| Mouth (closed smile) | x 300–373, y 290–327, centre (336,310) |
| Neck pivot | (~330, 365) |

The screen-left hand holds his glasses, so leave it static. The screen-right forearm is out, with the palm up.

## Plan (not built yet)
1. Split each character at the neck with a feathered mask into a head layer and a body layer. Rotate the head ±6° and bob it.
2. Rotate the outstretched arm about the shoulder for gestures.
3. Make 5 mouth shapes:
   - Start from the closed mouth.
   - Paste the open patch scaled vertically to 0.45, 0.75 and 1.1 for the open shapes.
   - Squeeze it horizontally to 0.6 for the "O".
4. Blink: fill the eye ellipse with skin sampled from below the eye, then draw a lash arc.
5. Shock: squash and stretch the whole figure.
6. Walk-in: body bob plus sway. The legs are baked into the art, so there is no real leg swing.
