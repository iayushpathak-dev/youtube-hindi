import cv2, numpy as np, subprocess, sys
sys.path.insert(0, '.')
import toon as T
from PIL import Image
src = '/mnt/user-data/uploads/Downloads/ModeMittar/blender_test_video_only.mp4'
out = 'Mode Mittar Blender test 01.mp4'
cap = cv2.VideoCapture(src); W, H = 1080, 1920; FPS = 30; T0 = 17.0
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-ss', str(T0), '-t', '8.3', '-i', '/home/claude/work/trial/Mode Mittar trial 02 real SFX and music.mp3',
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    t = T0 + i / FPS
    rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
    small = np.zeros((1280, 720, 3), np.float32)
    # draw caption at 720 scale on a transparent layer, then upscale onto the frame
    layer = np.zeros((1280, 720, 3), np.float32); mask = np.zeros((1280, 720, 3), np.float32)
    capf = layer.copy(); T.draw_caption(capf, t, 1020)
    ones = np.full((1280, 720, 3), 255, np.float32); probe = ones.copy(); T.draw_caption(probe, t, 1020)
    a = (np.abs(probe - ones).sum(axis=2, keepdims=True) > 0) | (capf.sum(axis=2, keepdims=True) > 0)
    a = cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    capu = cv2.resize(capf, (W, H), interpolation=cv2.INTER_CUBIC)
    outf = rgb.astype(np.float32) * (1 - a) + capu * a
    p.stdin.write(np.clip(outf, 0, 255).astype(np.uint8).tobytes()); i += 1
p.stdin.close(); p.wait(); print('frames', i)
