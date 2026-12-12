"""Make real drawn open-mouth variants from a Gemini "only open the mouth" edit of a pose sheet.

usage: python3 mouthopen.py <open_sheet.png> name1,name2,...   ('-' skips a figure; names left to right)
For each name: cut the figure from the edited sheet, align it to cut/<name>.png (SIFT + RANSAC),
find the mouth as the biggest changed blob in the face area, paste a feathered patch of it onto the
original pose -> cut/<name>_open.png, and record the mouth centre/width in engine/poses.json.
"""
import sys, os, json, tempfile, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from cutsheet import cut
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PJ = os.path.join(os.path.dirname(__file__), "poses.json")

def align(orig, new):
    g1 = cv2.cvtColor(orig[..., :3], cv2.COLOR_RGB2GRAY); g2 = cv2.cvtColor(new[..., :3], cv2.COLOR_RGB2GRAY)
    s = cv2.SIFT_create(4000)
    k1, d1 = s.detectAndCompute(g1, (orig[..., 3] > 0).astype(np.uint8)); k2, d2 = s.detectAndCompute(g2, (new[..., 3] > 0).astype(np.uint8))
    good = [a for a, b in cv2.BFMatcher().knnMatch(d2, d1, k=2) if a.distance < 0.7 * b.distance]
    src = np.float32([k2[a.queryIdx].pt for a in good]); dst = np.float32([k1[a.trainIdx].pt for a in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3)
    return cv2.warpAffine(new, M, (orig.shape[1], orig.shape[0]), flags=cv2.INTER_CUBIC), int(inl.sum()), len(good)

def run(sheet, names):
    P = json.load(open(PJ)); tmp = tempfile.mkdtemp()
    cut(sheet, [n if n != "-" else f"skip{i}" for i, n in enumerate(names)], tmp)
    for n in names:
        if n == "-": continue
        o = np.array(Image.open(os.path.join(ROOT, "cut", n + ".png")).convert("RGBA"))
        w, ni, ng = align(o, np.array(Image.open(os.path.join(tmp, n + ".png")).convert("RGBA")))
        h = o.shape[0]
        d = np.abs(o[..., :3].astype(int) - w[..., :3].astype(int)).sum(axis=2).astype(np.float32)
        d[int(h * 0.30):] = 0; d[:int(h * 0.05)] = 0
        d = cv2.GaussianBlur(d, (0, 0), 3)
        m = ((d > 90) & (o[..., 3] > 200)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        nc, lab, st, cen = cv2.connectedComponentsWithStats(m)
        if nc < 2: print(n, "no mouth change found"); continue
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        x, y, bw, bh, area = st[k]
        mx, my = int(x + bw / 2), int(y + bh / 2); mw = int(max(bw, 30))
        mask = np.zeros(o.shape[:2], np.float32)
        cv2.ellipse(mask, (mx, my), (int(bw * 0.75 + 12), int(bh * 0.75 + 12)), 0, 0, 360, 1, -1)
        mask = cv2.GaussianBlur(mask, (0, 0), max(4, mw * 0.10)) * (w[..., 3] > 128)
        a = mask[..., None]
        res = o.astype(np.float32); res[..., :3] = o[..., :3] * (1 - a) + w[..., :3] * a
        Image.fromarray(res.astype(np.uint8)).save(os.path.join(ROOT, "cut", n + "_open.png"))
        p = P.get(n, dict(eyes=[], er=0)); p.update(m=[mx, my], mw=mw, open=False); P[n] = p
        print(n, "inliers", ni, "/", ng, "mouth", (mx, my), "w", bw, "h", bh)
    json.dump(P, open(PJ, "w"), indent=0)

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2].split(","))
