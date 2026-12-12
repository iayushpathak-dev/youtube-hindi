"""Make <pose>_open.png: take the Gemini 'mouth open' edit of a sheet, cut the same figure, align it to the
original cut-out (SIFT + RANSAC affine), and paste only a feathered mouth patch onto the original pose."""
import sys, json, numpy as np, cv2
from PIL import Image
sys.path.insert(0, '.')
from cutout import cut
from anim3 import POSE

def align(orig, new):
    g1 = cv2.cvtColor(orig[..., :3], cv2.COLOR_RGB2GRAY); g2 = cv2.cvtColor(new[..., :3], cv2.COLOR_RGB2GRAY)
    s = cv2.SIFT_create(4000)
    k1, d1 = s.detectAndCompute(g1, (orig[..., 3] > 0).astype(np.uint8)); k2, d2 = s.detectAndCompute(g2, (new[..., 3] > 0).astype(np.uint8))
    m = cv2.BFMatcher().knnMatch(d2, d1, k=2)
    good = [a for a, b in m if a.distance < 0.7 * b.distance]
    src = np.float32([k2[a.queryIdx].pt for a in good]); dst = np.float32([k1[a.trainIdx].pt for a in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3)
    w = cv2.warpAffine(new, M, (orig.shape[1], orig.shape[0]), flags=cv2.INTER_CUBIC)
    return w, int(inl.sum()), len(good)

def swap(name, newcut, out):
    p = POSE[name]; o = np.array(Image.open(f'cut/{name}.png').convert('RGBA'))
    n = np.array(Image.open(newcut).convert('RGBA'))
    w, ni, ng = align(o, n)
    mx, my = p['m']; mw = p['mw']
    rx, ry = int(mw * 0.95), int(mw * 0.85)
    mask = np.zeros(o.shape[:2], np.float32)
    cv2.ellipse(mask, (mx, my + int(mw * 0.12)), (rx, ry), 0, 0, 360, 1, -1)
    if p['eyes']:                      # never touch the eyes: fade the patch out below them
        top = int(max(e[1] for e in p['eyes']) + p['er'] * 1.5)
        ramp = np.clip((np.arange(o.shape[0]) - top) / max(6, mw * 0.15), 0, 1).astype(np.float32)
        mask *= ramp[:, None]
    mask = cv2.GaussianBlur(mask, (0, 0), mw * 0.10)
    mask *= (w[..., 3] > 128)
    a = mask[..., None]
    res = o.copy().astype(np.float32)
    res[..., :3] = o[..., :3] * (1 - a) + w[..., :3] * a
    Image.fromarray(res.astype(np.uint8)).save(out)
    print(name, 'inliers', ni, '/', ng)
    return res.astype(np.uint8)

if __name__ == '__main__':
    import os; os.makedirs('cut_open_raw', exist_ok=True)
    sheet, names = sys.argv[1], sys.argv[2].split(',')   # names in left-to-right order, '-' to skip
    raw = [x if x != '-' else f'skip{i}' for i, x in enumerate(names)]
    cut(sheet, len(raw), raw, 'cut_open_raw')
    for x in names:
        if x != '-' and not POSE[x]['open']:
            swap(x, f'cut_open_raw/{x}.png', f'cut/{x}_open.png')
