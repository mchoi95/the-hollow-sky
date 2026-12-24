"""UV-space rasteriser, hole filling and noise helpers (numba)."""
import numpy as np, numba as nb
from scipy import ndimage as ndi

@nb.njit(cache=True)
def _rast(P, A, W, H, out, mask, tid):
    na = A.shape[2]
    for t in range(P.shape[0]):
        x0, y0, x1, y1, x2, y2 = P[t, 0, 0], P[t, 0, 1], P[t, 1, 0], P[t, 1, 1], P[t, 2, 0], P[t, 2, 1]
        d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9: continue
        xa, xb = max(int(np.floor(min(x0, x1, x2) - 1)), 0), min(int(np.ceil(max(x0, x1, x2) + 1)), W - 1)
        ya, yb = max(int(np.floor(min(y0, y1, y2) - 1)), 0), min(int(np.ceil(max(y0, y1, y2) + 1)), H - 1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                px, py = x + .5, y + .5
                b1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / d; b2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / d; b0 = 1 - b1 - b2
                m = min(b0, b1, b2)
                if m >= -1e-6: c = 2
                elif m > -0.6 / max(1.0, np.sqrt(abs(d))) * 1.5: c = 1
                else: continue
                if c >= mask[y, x] and not (c == mask[y, x] and c == 1):
                    mask[y, x] = c; tid[y, x] = t
                    for k in range(na): out[y, x, k] = b0 * A[t, 0, k] + b1 * A[t, 1, k] + b2 * A[t, 2, k]

def raster(uvpx, attr, W, H):
    """uvpx (T,3,2) in pixels (y down), attr (T,3,K). Returns image (H,W,K), mask, triangle id."""
    out = np.zeros((H, W, attr.shape[2]), np.float64); mask = np.zeros((H, W), np.uint8); tid = -np.ones((H, W), np.int32)
    _rast(uvpx.astype(np.float64), attr.astype(np.float64), W, H, out, mask, tid); return out, mask > 0, tid

def fill(img, mask):
    """Fill unmasked texels with nearest masked value."""
    if mask.all(): return img
    i = ndi.distance_transform_edt(~mask, return_distances=False, return_indices=True); return img[i[0], i[1]]

def sample(im, x, y):
    """Bicubic-ish (order 3) sample of float image im (H,W,C) at pixel coords."""
    if im.ndim == 2: return ndi.map_coordinates(im, [y - .5, x - .5], order=3, mode='nearest')
    return np.stack([ndi.map_coordinates(im[..., c], [y - .5, x - .5], order=3, mode='nearest') for c in range(im.shape[2])], -1)

@nb.njit(cache=True)
def _h(i, j, k, s):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (s * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177; n = n ^ (n >> 16); return (n & 0xffffff) / 16777216.0

@nb.njit(cache=True, parallel=False)
def _vnoise(P, seed, out):
    for q in range(P.shape[0]):
        x, y, z = P[q]; i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); u, v, w = x - i, y - j, z - k
        u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10); r = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2): r += _h(i + a, j + b, k + c, seed) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
        out[q] = r * 2 - 1

def noise(P, freq, seed=1, octaves=1, gain=.5):
    s = P.shape[:-1]; p = P.reshape(-1, 3) * freq; r = np.zeros(len(p)); a = 1.; t = 0.
    for o in range(octaves):
        b = np.empty(len(p)); _vnoise(p * 2 ** o + 17.3 * o, seed + o * 7, b); r += a * b; t += a; a *= gain
    return (r / t).reshape(s)

@nb.njit(cache=True)
def _worley(P, seed, f1, f2, idv):
    for q in range(P.shape[0]):
        x, y, z = P[q]; i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); a = b = 9.; g = 0.
        for di in range(-1, 2):
            for dj in range(-1, 2):
                for dk in range(-1, 2):
                    ii, jj, kk = i + di, j + dj, k + dk
                    dx = ii + _h(ii, jj, kk, seed) - x; dy = jj + _h(ii, jj, kk, seed + 1) - y; dz = kk + _h(ii, jj, kk, seed + 2) - z
                    d = dx * dx + dy * dy + dz * dz
                    if d < a: b = a; a = d; g = _h(ii, jj, kk, seed + 3)
                    elif d < b: b = d
        f1[q] = np.sqrt(a); f2[q] = np.sqrt(b); idv[q] = g

def worley(P, freq, seed=1):
    s = P.shape[:-1]; p = P.reshape(-1, 3) * freq; a, b, c = np.empty(len(p)), np.empty(len(p)), np.empty(len(p)); _worley(p, seed, a, b, c); return a.reshape(s), b.reshape(s), c.reshape(s)

def height_to_normal(h, pu, pv, strength=1.0):
    """h metres per texel, pu/pv metres per pixel along image x / y. glTF convention (+Y up)."""
    gx = np.gradient(h, axis=1) / np.maximum(pu, 1e-7) * strength; gy = np.gradient(h, axis=0) / np.maximum(pv, 1e-7) * strength
    n = np.stack([-gx, gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)

def srgb2lin(c): c = np.clip(c, 0, None); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lin2srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def webp(img, q=82, alpha=None, method=6, exact=False):
    from PIL import Image; import io
    a = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
    if alpha is not None: a = np.dstack([a, (np.clip(alpha, 0, 1) * 255 + .5).astype(np.uint8)])
    b = io.BytesIO(); Image.fromarray(a).save(b, 'WEBP', quality=q, method=method, exact=exact or alpha is not None, alpha_quality=55); return b.getvalue()
