import numpy as np, cv2, json
from PIL import Image
def cut(path, n_expected, names, out):
    im = np.array(Image.open(path).convert('RGB')); h, w = im.shape[:2]
    # background = near-white or light-grey (floor shadow), connected to the border
    bright = im.min(axis=2) > 200
    lowsat = (im.max(axis=2).astype(int) - im.min(axis=2)) < 22
    cand = (bright & lowsat).astype(np.uint8)
    n, lab = cv2.connectedComponents(cand, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = (~bg).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n2, lab2, stats, cent = cv2.connectedComponentsWithStats(fg, connectivity=8)
    comps = sorted([i for i in range(1, n2) if stats[i, cv2.CC_STAT_AREA] > 4000], key=lambda i: -stats[i, cv2.CC_STAT_AREA])[:n_expected]
    comps = sorted(comps, key=lambda i: stats[i, cv2.CC_STAT_LEFT])
    res = {}
    for name, i in zip(names, comps):
        x, y, ww, hh, a = stats[i]
        m = (lab2 == i)
        # include small detached bits near the figure (tears, sweat drops, chappal straps)
        near = np.zeros_like(fg); near[max(0, y - 60):y + hh + 60, max(0, x - 60):x + ww + 60] = 1
        extra = (fg.astype(bool) & near.astype(bool)) & ~np.isin(lab2, [j for j in comps if j != i])
        m = m | extra
        ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        alpha = (m[y0:y1, x0:x1] * 255).astype(np.uint8)
        alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
        rgba = np.dstack([im[y0:y1, x0:x1], alpha])
        Image.fromarray(rgba).save(f'{out}/{name}.png'); res[name] = [int(x1 - x0), int(y1 - y0)]
    return res
import os; os.makedirs('cut', exist_ok=True)
info = {}
info.update(cut('lineup01.png', 3, ['mittar_neutral', 'bablu_lazy', 'mummy_hips'], 'cut'))
info.update(cut('sheet_bablu.png', 4, ['bablu_shock', 'bablu_nervous', 'bablu_whisper', 'bablu_cry'], 'cut'))
info.update(cut('sheet_mummy.png', 4, ['mummy_shout', 'mummy_sly', 'mummy_chappal', 'mummy_smug'], 'cut'))
info.update(cut('sheet_mittar.png', 3, ['mittar_talk', 'mittar_point', 'mittar_laugh'], 'cut'))
json.dump(info, open('cut/sizes.json', 'w'), indent=1); print(info)
