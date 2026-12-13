"""Open-mouth variant for a character painted INTO a background (e.g. Bablu asleep in bed).
usage: python3 bgopen.py bg/<name>.png <gemini_open_edit.png> <face_x> <face_y>
Aligns the edit to the original, pastes only a feathered patch around the mouth -> bg/<name>_open.png"""
import sys, numpy as np, cv2
from PIL import Image
src, edit, fx, fy = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
o = np.array(Image.open(src).convert("RGB")); n = np.array(Image.open(edit).convert("RGB"))
g1, g2 = cv2.cvtColor(o, cv2.COLOR_RGB2GRAY), cv2.cvtColor(n, cv2.COLOR_RGB2GRAY)
s = cv2.SIFT_create(6000); k1, d1 = s.detectAndCompute(g1, None); k2, d2 = s.detectAndCompute(g2, None)
good = [a for a, b in cv2.BFMatcher().knnMatch(d2, d1, k=2) if a.distance < 0.7 * b.distance]
M, inl = cv2.estimateAffinePartial2D(np.float32([k2[a.queryIdx].pt for a in good]), np.float32([k1[a.trainIdx].pt for a in good]), method=cv2.RANSAC, ransacReprojThreshold=3)
w = cv2.warpAffine(n, M, (o.shape[1], o.shape[0]), flags=cv2.INTER_CUBIC)
R = 140
d = np.abs(o.astype(int) - w.astype(int)).sum(axis=2).astype(np.float32)
win = np.zeros_like(d); win[fy - R:fy + R, fx - R:fx + R] = 1; d = cv2.GaussianBlur(d * win, (0, 0), 3)
m = (d > 90).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
nc, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
x, y, bw, bh, _ = st[k]; cx, cy = int(x + bw / 2), int(y + bh / 2)
mask = np.zeros(o.shape[:2], np.float32); cv2.ellipse(mask, (cx, cy), (int(bw * 0.75 + 12), int(bh * 0.75 + 12)), 0, 0, 360, 1, -1)
mask = cv2.GaussianBlur(mask, (0, 0), 6)[..., None]
res = (o * (1 - mask) + w * mask).astype(np.uint8)
Image.fromarray(res).save(src.replace(".png", "_open.png"))
print("inliers", int(inl.sum()), "mouth", (cx, cy), bw, bh)
