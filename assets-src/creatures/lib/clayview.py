"""Quick clay sheets for judging form before anything is painted."""
from lib.clay import *
from PIL import ImageDraw
def quick(v, f, out, views, W=720, H=560, cols=2, extra=(), mirror=True):
    """views: (yaw, pitch, centre, width) ; extra: [(v,f,colour)] already in world space, half (mirrored too)"""
    V, F, C, o = [v], [f], [np.full((len(v), 3), .60)], len(v)
    for a, b, c in extra: V.append(a); F.append(b+o); C.append(np.tile(c, (len(a), 1))); o += len(a)
    V, F, C = np.vstack(V), np.vstack(F), np.vstack(C); sheet([((V, F, y, p, c, s), dict(col=C, W=W, H=H, mirror=mirror)) for y, p, c, s in views], out, cols)
