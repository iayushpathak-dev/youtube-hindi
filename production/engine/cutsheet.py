"""Cut a Gemini pose sheet (white background) into one RGBA PNG per pose.
usage: python3 cutsheet.py sheet.png outdir name1,name2,...   (names left to right, '-' = skip)"""
import sys, numpy as np, cv2
from PIL import Image
def cut(path, names, out):
    im = np.array(Image.open(path).convert('RGB'))
    bright = im.min(axis=2) > 200
    lowsat = (im.max(axis=2).astype(int) - im.min(axis=2)) < 22
    n, lab = cv2.connectedComponents((bright & lowsat).astype(np.uint8), connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fg = (~np.isin(lab, list(border))).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n2, lab2, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    comps = sorted([i for i in range(1, n2) if st[i, cv2.CC_STAT_AREA] > 4000], key=lambda i: -st[i, cv2.CC_STAT_AREA])[:len(names)]
    comps = sorted(comps, key=lambda i: st[i, cv2.CC_STAT_LEFT])
    for name, i in zip(names, comps):
        if name == '-': continue
        x, y, w, h, a = st[i]
        m = lab2 == i
        near = np.zeros_like(fg); near[max(0, y - 60):y + h + 60, max(0, x - 60):x + w + 60] = 1
        m = m | ((fg > 0) & (near > 0) & ~np.isin(lab2, [j for j in comps if j != i]))
        ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        alpha = cv2.GaussianBlur((m[y0:y1, x0:x1] * 255).astype(np.uint8), (3, 3), 0)
        Image.fromarray(np.dstack([im[y0:y1, x0:x1], alpha])).save(f'{out}/{name}.png')
        print(name, x1 - x0, y1 - y0)
if __name__ == '__main__':
    cut(sys.argv[1], sys.argv[2].split(','), sys.argv[3] if len(sys.argv) > 3 else '.')
