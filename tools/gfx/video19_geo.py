"""Lake Superior for the maps of video 19: depths and shoreline from NOAA (public domain).

    python3 -I tools/gfx/video19_geo.py superior.grd video-19/superior.npz

Source: NOAA National Centers for Environmental Information, "Bathymetry of Lake Superior", 3 arc-second grid (about 90 meters),
https://www.ncei.noaa.gov/products/great-lakes-bathymetry , file superior_lld.grd.gz . The page calls the Lake Superior grid a draft.
Output: two pictures of depth in 2-meter steps (0 = land): the whole lake at 600 cells to a degree, the east at 1,200.
"""
import struct, sys
import numpy as np

T = {1: ('i1', 1), 2: ('S1', 1), 3: ('>i2', 2), 4: ('>i4', 4), 5: ('>f4', 4), 6: ('>f8', 8)}


def netcdf(path):
    """A reader for the classic format, just enough for this file."""
    b = open(path, 'rb').read(200000); p = 8; I = lambda: (struct.unpack('>i', b[p:p + 4])[0])
    assert b[:4] == b'CDF\x01'
    def num():
        nonlocal p
        v = struct.unpack('>i', b[p:p + 4])[0]; p += 4; return v
    def name():
        nonlocal p
        n = num(); s = b[p:p + n].decode(); p += (n + 3) // 4 * 4; return s
    def atts():
        nonlocal p
        num(); o = {}
        for _ in range(num()):
            k = name(); t = num(); n = num(); d, z = T[t]; o[k] = b[p:p + n].decode('latin1') if t == 2 else np.frombuffer(b[p:p + n * z], d); p += (n * z + 3) // 4 * 4
        return o
    num(); dims = [(name(), num()) for _ in range(num())]; ga = atts(); num(); V = {}
    for _ in range(num()):
        k = name(); ds = [num() for _ in range(num())]; a = atts(); t = num(); num(); at = num(); V[k] = (tuple(dims[i][1] for i in ds), T[t][0], at, a)
    return V, ga


if __name__ == '__main__':
    V, ga = netcdf(sys.argv[1]); print({k: (v[0], v[1]) for k, v in V.items()}, ga); rd = lambda k: np.fromfile(sys.argv[1], V[k][1], int(np.prod(V[k][0])), offset=V[k][2]).reshape(V[k][0])
    if 'x_range' in V: (x0, x1), (y0, y1), (sx, sy), (nx, ny) = rd('x_range'), rd('y_range'), rd('spacing'), rd('dimension'); z = rd('z').reshape(ny, nx)      # first row = north
    else:
        xs, ys = [rd(k) for k in V if len(V[k][0]) == 1][:2]; k = [k for k in V if len(V[k][0]) == 2][0]; z = rd(k); x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]; sx = sy = xs[1] - xs[0]
        if ys[1] > ys[0]: z = z[::-1]
    z = np.asarray(z, np.float32); print('grid', z.shape, 'lon', x0, x1, 'lat', y0, y1, 'cell', sx, 'values', np.nanmin(z), np.nanmax(z), 'empty', round(float(np.isnan(z).mean()), 3))
    d = np.where(np.isfinite(z) & (z < 0), -z, 0); q = np.where(d > 0, np.clip(np.round(d / 2) + 1, 1, 254), 0).astype(np.uint8); n = int(round(1 / sx))
    a = q[:q.shape[0] // 2 * 2, :q.shape[1] // 2 * 2]; w = (a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2) > 0).sum((1, 3)); half = np.where(w >= 2, a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).max((1, 3)), 0).astype(np.uint8)
    cx = lambda lon: int(round((lon - x0) * n)); cy = lambda lat: int(round((y1 - lat) * n)); X0, X1, Y1, Y0 = cx(-87.15), min(z.shape[1], cx(-84.05)), max(0, cy(48.15)), min(z.shape[0], cy(46.30)); e = q[Y1:Y0, X0:X1]
    np.savez_compressed(sys.argv[2], whole=half, whole_geo=np.array([x0, y1, 2 * sx]), east=e, east_geo=np.array([x0 + X0 * sx, y1 - Y1 * sx, sx])); print('whole', half.shape, 'east', e.shape)
