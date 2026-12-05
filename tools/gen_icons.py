"""生成 LenoIDE 缺失的图标资源（纯标准库写 PNG）。
用法: python tools/gen_icons.py
输出: assets/icons/<name>.png  48x48 RGBA 深色线条，供 Button/TreeView 直接用。
"""
import os, math, struct, zlib

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons')
os.makedirs(OUT, exist_ok=True)
S = 48
COLOR = (75, 85, 99, 255)  # #4B5563

def blank():
    return [[(0, 0, 0, 0) for _ in range(S)] for _ in range(S)]

def put(buf, x, y, c=COLOR, a=None):
    if 0 <= x < S and 0 <= y < S:
        px = c if a is None else (c[0], c[1], c[2], a)
        if px[3] > buf[y][x][3]:
            buf[y][x] = px

def line(buf, x0, y0, x1, y1, w=2.4, c=COLOR):
    # 暴力：逐像素算到线段距离，抗锯齿用 alpha 近似
    r = w / 2.0
    minx = max(0, int(min(x0, x1) - r - 1)); maxx = min(S - 1, int(max(x0, x1) + r + 1))
    miny = max(0, int(min(y0, y1) - r - 1)); maxy = min(S - 1, int(max(y0, y1) + r + 1))
    dx, dy = x1 - x0, y1 - y0
    ll = dx * dx + dy * dy
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            t = 0.0 if ll == 0 else max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / ll))
            px, py = x0 + t * dx, y0 + t * dy
            d = math.hypot(x - px, y - py)
            if d <= r:
                alpha = int(255 * min(1.0, (r - d) / max(0.5, r * 0.5)))
                put(buf, x, y, c, alpha)

def rect(buf, x, y, w, h, lw=2.4, c=COLOR):
    line(buf, x, y, x + w, y, lw, c)
    line(buf, x + w, y, x + w, y + h, lw, c)
    line(buf, x + w, y + h, x, y + h, lw, c)
    line(buf, x, y + h, x, y, lw, c)

def save(buf, name):
    raw = b''
    for row in buf:
        raw += b'\x00' + bytes(v for px in row for v in px)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', S, S, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    with open(os.path.join(OUT, name + '.png'), 'wb') as f:
        f.write(png)
    print('  ', name + '.png')

def icon_file():
    b = blank()
    line(b, 12, 7, 30, 7); line(b, 30, 7, 36, 13)
    line(b, 36, 13, 36, 41); line(b, 36, 41, 12, 41); line(b, 12, 41, 12, 7)
    line(b, 30, 7, 30, 13); line(b, 30, 13, 36, 13)
    line(b, 18, 21, 30, 21); line(b, 18, 27, 30, 27); line(b, 18, 33, 26, 33)
    return b

def icon_home():
    b = blank()
    line(b, 8, 24, 24, 10); line(b, 24, 10, 40, 24)
    line(b, 13, 20, 13, 39); line(b, 13, 39, 35, 39); line(b, 35, 39, 35, 20)
    rect(b, 20, 29, 8, 10, 2.0)
    return b

def icon_code():
    b = blank()
    line(b, 18, 12, 8, 24); line(b, 8, 24, 18, 36)
    line(b, 30, 12, 40, 24); line(b, 40, 24, 30, 36)
    line(b, 27, 9, 21, 39)
    return b

def icon_pkg():
    b = blank()
    line(b, 24, 7, 39, 15); line(b, 39, 15, 39, 33); line(b, 39, 33, 24, 41)
    line(b, 24, 41, 9, 33); line(b, 9, 33, 9, 15); line(b, 9, 15, 24, 7)
    line(b, 9, 15, 24, 24); line(b, 24, 24, 39, 15); line(b, 24, 24, 24, 41)
    return b

def icon_terminal():
    b = blank()
    rect(b, 7, 10, 34, 28)
    line(b, 13, 19, 19, 24); line(b, 19, 24, 13, 29)
    line(b, 24, 29, 33, 29)
    return b

def icon_db():
    b = blank()
    line(b, 9, 12, 39, 12)
    line(b, 9, 12, 9, 36); line(b, 39, 12, 39, 36)
    line(b, 9, 36, 39, 36)
    line(b, 9, 20, 39, 20); line(b, 9, 28, 39, 28)
    return b

print('生成图标到', os.path.abspath(OUT))
for name, fn in [('file', icon_file), ('home', icon_home), ('code', icon_code),
                 ('package', icon_pkg), ('terminal', icon_terminal), ('database', icon_db)]:
    save(fn(), name)
