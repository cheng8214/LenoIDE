"""生成 LenoIDE 的应用图标（纯标准库写 PNG，不依赖第三方库）。

风格跟 Leno 图标（teal 圆角方块 + 白色 L + 小月亮）同族：
LenoIDE 用同样的青色底，白色粗体 "L" + 右侧一个代码尖括号 "</>"，右下角一个小光标竖条。
用法: python tools/gen_app_icon.py
输出: assets/lenoide.png（256x256 RGBA）
"""
import os
import struct
import zlib
import math

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'lenoide.png')
S = 256


def blend(buf, x, y, r, g, b, a):
    if x < 0 or y < 0 or x >= S or y >= S or a <= 0:
        return
    i = (y * S + x) * 4
    sa = a / 255.0
    da = buf[i + 3] / 255.0
    oa = sa + da * (1 - sa)
    if oa <= 0:
        return
    for k, v in enumerate((r, g, b)):
        buf[i + k] = int((v * sa + buf[i + k] * da * (1 - sa)) / oa)
    buf[i + 3] = int(oa * 255)


def rounded_rect(buf, x0, y0, x1, y1, rad, col, alpha=255):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            dx = 0
            dy = 0
            if x < x0 + rad:
                dx = x0 + rad - x
            elif x > x1 - rad:
                dx = x - (x1 - rad)
            if y < y0 + rad:
                dy = y0 + rad - y
            elif y > y1 - rad:
                dy = y - (y1 - rad)
            if dx * dx + dy * dy <= rad * rad + 0.5:
                blend(buf, x, y, col[0], col[1], col[2], alpha)


def thick_line(buf, x0, y0, x1, y1, w, col):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / float(steps)
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        rounded_rect(buf, cx - w / 2.0, cy - w / 2.0, cx + w / 2.0, cy + w / 2.0, w / 2.0, col)


def main():
    buf = bytearray(S * S * 4)
    teal_dark = (28, 140, 152)
    teal = (43, 179, 192)
    white = (255, 255, 255)

    # 圆角底：竖向渐变（上浅下深）
    for y in range(S):
        t = y / float(S)
        r = int(teal[0] + (teal_dark[0] - teal[0]) * t)
        g = int(teal[1] + (teal_dark[1] - teal[1]) * t)
        b = int(teal[2] + (teal_dark[2] - teal[2]) * t)
        for x in range(S):
            buf[(y * S + x) * 4 + 0] = r
            buf[(y * S + x) * 4 + 1] = g
            buf[(y * S + x) * 4 + 2] = b
            buf[(y * S + x) * 4 + 3] = 255
    # 圆角修正（把四角挖掉）
    rad = 52
    for y in range(S):
        for x in range(S):
            dx = dy = 0
            if x < rad:
                dx = rad - x
            elif x > S - 1 - rad:
                dx = x - (S - 1 - rad)
            if y < rad:
                dy = rad - y
            elif y > S - 1 - rad:
                dy = y - (S - 1 - rad)
            if dx * dx + dy * dy > rad * rad:
                buf[(y * S + x) * 4 + 3] = 0

    # 白色 "L"（粗）
    thick_line(buf, 64, 58, 64, 176, 30, white)
    thick_line(buf, 64, 176, 132, 176, 30, white)
    # 右侧代码尖括号 "</>"  —— 左尖 + 右尖
    thick_line(buf, 150, 92, 132, 128, 15, white)
    thick_line(buf, 132, 128, 150, 164, 15, white)
    thick_line(buf, 176, 92, 196, 128, 15, white)
    thick_line(buf, 196, 128, 176, 164, 15, white)
    # 底部光标竖条
    thick_line(buf, 210, 96, 210, 160, 10, (255, 255, 255))

    # 写 PNG
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        raw.extend(buf[y * S * 4:(y + 1) * S * 4])

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', S, S, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'wb') as f:
        f.write(png)
    print('wrote', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
