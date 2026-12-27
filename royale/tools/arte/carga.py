"""Takes the picture of the way in (carga.png, by Julieta) apart: the scene without the plane, the parachutes and the painted bar, and those as pieces that can move.  python3 royale/tools/arte/carga.py"""
import cv2, numpy as np, os
D = os.path.dirname(os.path.abspath(__file__)); R = D + '/../../android/app/src/main/res/drawable-nodpi'; os.makedirs(R, exist_ok=True)
a = cv2.imread(D + '/carga.png'); H, W = a.shape[:2]; m = np.zeros((H, W), 'u1'); lum = a.max(2).astype(int); blue = a[..., 0].astype(int)
P = dict(avion=(905, 145, 1122, 245), para1=(522, 376, 588, 450), para2=(740, 304, 802, 376), para3=(1156, 256, 1222, 336)); bg = a.copy()
for n, (x0, y0, x1, y1) in P.items():
    q = a[y0:y1, x0:x1].astype(int); k = cv2.medianBlur(a[y0 - 30:y1 + 30, x0 - 30:x1 + 30], 5)[30:-30, 30:-30]; edge = np.concatenate([q[0], q[-1], q[:, 0], q[:, -1]]); ref = np.median(edge, 0)
    d = (ref[0] - q[..., 0] > 45) | (np.abs(q[..., 0] - q[..., 2]) < 60) & (q[..., 0] < ref[0] - 22); d = cv2.morphologyEx(d.astype('u1'), cv2.MORPH_CLOSE, np.ones((5, 5), 'u1')); _, lab, st, _ = cv2.connectedComponentsWithStats(d); 
    for i in range(1, len(st)):
        if st[i, 4] < 12: d[lab == i] = 0
    m[y0:y1, x0:x1] = cv2.dilate(d, np.ones((13, 13), 'u1'))
bg = cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA)
for n, (x0, y0, x1, y1) in P.items():
    f, b = a[y0:y1, x0:x1].astype('f4'), bg[y0:y1, x0:x1].astype('f4'); k = m[y0:y1, x0:x1].astype('f4'); al = np.clip((np.abs(f - b).max(2) - 10) / 55, 0, 1) * k; c = np.where(al[..., None] > .02, (f - (1 - al[..., None]) * b) / np.maximum(al[..., None], .15), f); cv2.imwrite(f'{R}/{n}.png', np.dstack([np.clip(c, 0, 255), al * 255]).astype('u1'))
# ---- the painted bar and its words: water and grass from just over them
Z = 40; bg = cv2.copyMakeBorder(bg, Z, Z, Z, Z, cv2.BORDER_REFLECT)
def lay(x0, y0, x1, y1, sx, sy, soft=8):      # a piece of the same water or grass over the painted words
    p = 3 * soft; h, w = y1 - y0, x1 - x0; q = bg[Z + sy - p:Z + sy + h + p, Z + sx - p:Z + sx + w + p].astype('f4'); t = bg[Z + y0 - p:Z + y1 + p, Z + x0 - p:Z + x1 + p]; k = np.zeros(t.shape[:2], 'f4'); k[p - 5:-p + 5, p - 5:-p + 5] = 1; k = cv2.GaussianBlur(k, (0, 0), soft * .7)[..., None]; t[:] = (t * (1 - k) + q[:t.shape[0], :t.shape[1]] * k).astype('u1')
lay(30, 742, 446, 806, 476, 742); lay(0, 800, 520, 862, 420, 736); lay(500, 806, 860, 856, 480, 742); lay(850, 806, 1290, 856, 905, 754); lay(1262, 790, 1524, 864, 1060, 724)
bg = bg[Z:-Z, Z:-Z]; big = cv2.resize(bg, (1920, 1080), interpolation=cv2.INTER_LANCZOS4).astype('f4'); big = np.clip(big + (big - cv2.GaussianBlur(big, (0, 0), 1.4)) * .55, 0, 255).astype('u1'); cv2.imwrite(R + '/carga.jpg', big, [cv2.IMWRITE_JPEG_QUALITY, 88]); cv2.imwrite('/tmp/carga.png', big)
# ---- the light that crosses the letters, and the picture of the app: the first letter under its crown
import sys; sys.path.insert(0, D + '/..'); f4 = a.astype('f4'); b_, g_, r_ = f4[..., 0], f4[..., 1], f4[..., 2]; lo, hi = f4.min(2), f4.max(2); near = cv2.GaussianBlur((np.clip((r_ - np.maximum(g_, b_) - 60) / 60, 0, 1) + (hi < 40)).astype('f4'), (0, 0), 22); ink = np.clip((lo - 70) / 90, 0, 1) * np.clip(1 - (hi - lo - 40) / 40, 0, 1) * np.clip(near * 5 - .7, 0, 1); red = np.clip((r_ - np.maximum(g_, b_) * 1.15 - 55) / 90, 0, 1)
box = np.zeros((H, W), 'u1'); cv2.fillPoly(box, [np.array([[78, 276], [235, 48], [390, 96], [560, 42], [802, 86], [802, 164], [700, 204], [530, 219], [360, 232], [78, 292]], 'i4')], 1); word = ink * box; two = red * 0; two[186:330, 400:720] = red[186:330, 400:720]; al = np.maximum(word, two)[20:334, 60:856]; cv2.imwrite(R + '/brillo.png', np.dstack([np.full(al.shape, 255.)] * 3 + [al * 255]).astype('u1'))
S = 512; y, x = np.mgrid[:S, :S].astype('f4'); v = np.clip(1 - np.hypot(x - 256, y - 270) / 400, 0, 1)[..., None]; ic = np.array([20, 8, 26], 'f4') * (.4 + v) + np.array([30, 4, 150], 'f4') * v ** 2 * .9
def paste(m, src, x0, y0, x1, y1, X, Y, w, c=None):
    h = round(w * (y1 - y0) / (x1 - x0)); q = cv2.resize(m[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]; p = cv2.resize(src[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_CUBIC) if c is None else np.array(c, 'f4'); t = ic[max(0, Y):Y + h, max(0, X):X + w]; q = q[max(0, -Y):][:t.shape[0], max(0, -X):][:, :t.shape[1]]; p = p[max(0, -Y):][:t.shape[0], max(0, -X):][:, :t.shape[1]] if c is None else p; t[:] = t * (1 - q) + p * q
first = np.zeros((H, W), 'u1'); cv2.fillPoly(first, [np.array([[70, 285], [215, 60], [262, 52], [262, 100], [205, 205], [236, 194], [230, 216], [196, 235]], 'i4')], 1); L_ = ink * cv2.GaussianBlur(first.astype('f4'), (0, 0), 1)
paste(cv2.GaussianBlur(red, (0, 0), 1.3) * (1 - cv2.dilate((L_ > .2).astype('f4'), np.ones((3, 3)))), f4, 40, 60, 330, 310, -34, 40, 580, (28, 6, 190)); paste(cv2.dilate(L_, np.ones((9, 9))), f4, 60, 40, 270, 300, 62, 104, 372, (8, 4, 10)); paste(L_, f4, 60, 40, 270, 300, 62, 104, 372); crown = np.zeros((H, W), 'f4'); crown[24:120, 298:440] = 1; k = np.clip(cv2.GaussianBlur((np.maximum(red, (hi < 34) * .0) * crown), (0, 0), .7) * 1.4, 0, 1); paste(k, f4, 298, 22, 440, 122, 236, 14, 196); cv2.imwrite(R + '/../drawable/icon.png', np.clip(ic, 0, 255).astype('u1')); cv2.imwrite('/tmp/t.png', np.clip(ic, 0, 255).astype('u1'))
