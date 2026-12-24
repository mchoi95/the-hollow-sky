"""Small vectorised rotation helpers (quaternions are xyzw, glTF order)."""
import numpy as np
def qnorm(q): return q / np.linalg.norm(q, axis=-1, keepdims=True)
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)
def qinv(q): return q * np.array([-1, -1, -1, 1.0])
def qrot(q, v):
    t = 2 * np.cross(q[..., :3], v); return v + q[..., 3:4] * t + np.cross(q[..., :3], t)
def q2m(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def m2q(m):
    from scipy.spatial.transform import Rotation as R
    s = m.shape[:-2]; return R.from_matrix(m.reshape(-1, 3, 3)).as_quat().reshape(s + (4,))
def axang(axis, ang):
    axis = np.asarray(axis, float); axis = axis / np.linalg.norm(axis, axis=-1, keepdims=True); ang = np.asarray(ang, float)
    return np.concatenate([axis * np.sin(ang / 2)[..., None], np.cos(ang / 2)[..., None]], -1)
def qfromto(a, b):
    a = a / np.linalg.norm(a, axis=-1, keepdims=True); b = b / np.linalg.norm(b, axis=-1, keepdims=True)
    c = np.cross(a, b); d = (a * b).sum(-1, keepdims=True)
    q = np.concatenate([c, 1 + d], -1); bad = d[..., 0] < -0.99999
    if np.any(bad): q[bad] = np.array([1.0, 0, 0, 0])
    return qnorm(q)
def frame(y, sec):
    """Orthonormal frame, columns X,Y,Z; Y=y, X=closest to sec."""
    y = y / np.linalg.norm(y); x = sec - y * (sec @ y); x = x / np.linalg.norm(x); return np.stack([x, y, np.cross(x, y)], 1)
def slerp(a, b, t):
    d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.abs(d).clip(0, 1); th = np.arccos(d)
    t = np.asarray(t)[..., None] if np.ndim(t) else t
    s = np.sin(th); near = s < 1e-5; s = np.where(near, 1, s)
    return qnorm(np.where(near, a * (1 - t) + b * t, a * np.sin((1 - t) * th) / s + b * np.sin(t * th) / s))
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
