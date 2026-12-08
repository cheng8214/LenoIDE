"""生成 LenoIDE 自己的图标资源（纯标准库写 PNG，不依赖任何第三方库）。
用法: python tools/gen_icons.py
输出: assets/icons/<name>.png  48x48 RGBA 深色线条，供 Button/TreeView 直接用。
"""
import os, math, struct, zlib

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons')
os.makedirs(OUT, exist_ok=True)
S = 48
INK = (60, 70, 86, 255)
ACC = (47, 111, 237, 255)

def blank():
    return [[(0, 0, 0, 0) for _ in range(S)] for _ in range(S)]

def put(buf, x, y, c, a):
    if 0 <= x < S and 0 <= y < S and a > buf[y][x][3]:
        buf[y][x] = (c[0], c[1], c[2], a)

def line(buf, x0, y0, x1, y1, w=2.6, c=INK):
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
                put(buf, x, y, c, int(255 * min(1.0, (r - d) / max(0.5, r * 0.5))))

def rect(buf, x, y, w, h, lw=2.6, c=INK):
    line(buf, x, y, x + w, y, lw, c); line(buf, x + w, y, x + w, y + h, lw, c)
    line(buf, x + w, y + h, x, y + h, lw, c); line(buf, x, y + h, x, y, lw, c)

def circle(buf, cx, cy, rad, lw=2.6, c=INK):
    n = 64
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        line(buf, cx + rad * math.cos(a0), cy + rad * math.sin(a0),
             cx + rad * math.cos(a1), cy + rad * math.sin(a1), lw, c)

def arc(buf, cx, cy, rad, deg0, deg1, lw=2.6, c=INK):
    """圆弧（角度按屏幕坐标：0=右、90=下）。刷新图标要留缺口，整圆加小箭头缩到 16px 看不清。"""
    n = max(8, int(abs(deg1 - deg0) / 4))
    for i in range(n):
        a0 = math.radians(deg0 + (deg1 - deg0) * i / n)
        a1 = math.radians(deg0 + (deg1 - deg0) * (i + 1) / n)
        line(buf, cx + rad * math.cos(a0), cy + rad * math.sin(a0),
             cx + rad * math.cos(a1), cy + rad * math.sin(a1), lw, c)

def tri(buf, ax, ay, bx, by, cx, cy, c=INK):
    """实心三角形（重心坐标判定）。
    旧实现按 y 扫描线分段，顶点排序后两段斜率接不上 ⇒「播放」变成上下两个三角（实测很怪 ✗）。"""
    minx = max(0, int(min(ax, bx, cx)) - 1); maxx = min(S - 1, int(max(ax, bx, cx)) + 1)
    miny = max(0, int(min(ay, by, cy)) - 1); maxy = min(S - 1, int(max(ay, by, cy)) + 1)
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(d) < 1e-6:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            w0 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
            w1 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
            w2 = 1.0 - w0 - w1
            m = min(w0, w1, w2)
            if m >= 0.0:
                # 边缘 0.02 的权重做 1px 柔化（直接全 255 在 17px 缩略时会锯齿）
                a = 255 if m > 0.02 else int(255 * (m / 0.02))
                put(buf, x, y, c, a)

def save(buf, name):
    raw = b''.join(b'\x00' + bytes(v for px in row for v in px) for row in buf)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', S, S, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    with open(os.path.join(OUT, name + '.png'), 'wb') as f:
        f.write(png)
    print(' ', name + '.png')

def i_new():
    b = blank()
    line(b, 10, 8, 27, 8); line(b, 27, 8, 33, 14); line(b, 33, 14, 33, 26)
    line(b, 33, 26, 10, 26); line(b, 10, 26, 10, 8)
    line(b, 27, 8, 27, 14); line(b, 27, 14, 33, 14)
    # 加号原来用 ACC 蓝：工具栏图标的统一色是 INK（着色是整张纹理相乘，混色反而不齐 ✗）
    line(b, 21, 32, 21, 42); line(b, 16, 37, 26, 37)
    return b

def i_open():
    b = blank()
    line(b, 7, 14, 7, 38); line(b, 7, 14, 20, 14); line(b, 20, 14, 25, 9)
    line(b, 25, 9, 41, 9); line(b, 41, 9, 41, 38); line(b, 41, 38, 7, 38)
    return b

def i_save():
    b = blank(); rect(b, 9, 9, 30, 30); rect(b, 17, 9, 14, 13); rect(b, 15, 28, 18, 11)
    return b

def i_undo():
    b = blank()
    line(b, 17, 16, 9, 24); line(b, 9, 24, 17, 32)
    line(b, 9, 24, 27, 24); circle(b, 31, 24, 8, 2.4)
    return b

def i_run():
    # 播放三角：和其它图标一样用**线条**（实心块在细线图标里显得又黑又重 ✗），
    # 重心落在画布中心；用 INK 与其它图标同色（原来用 ACC 蓝，放在蓝色按钮上等于隐形）。
    b = blank()
    line(b, 18, 12, 37, 24); line(b, 37, 24, 18, 36); line(b, 18, 36, 18, 12)
    return b

def i_run_bar():
    # ★ 2026-12-08：标题栏用**实心**播放三角（48 画布，同 INK 色）——
    #   描边版缩到 18px 在浅色标题栏上太淡（用户实测"不明显"）；实心块小尺寸下更清楚 ✓
    b = blank()
    x0 = 15
    for y in range(9, 40):
        if y <= 24:
            xr = x0 + (39 - x0) * (y - 9) / 15.0
        else:
            xr = x0 + (39 - x0) * (39 - y) / 15.0
        line(b, x0, y, xr, y, 1.4)
    return b

def i_build():
    b = blank()
    line(b, 24, 7, 41, 15); line(b, 41, 15, 41, 33); line(b, 41, 33, 24, 41)
    line(b, 24, 41, 7, 33); line(b, 7, 33, 7, 15); line(b, 7, 15, 24, 7)
    line(b, 7, 15, 24, 24); line(b, 24, 24, 41, 15); line(b, 24, 24, 24, 41)
    return b

def i_search():
    b = blank(); circle(b, 21, 21, 11); line(b, 29, 29, 40, 40)
    return b

def i_git():
    b = blank()
    circle(b, 14, 11, 4, 2.4); circle(b, 14, 37, 4, 2.4); circle(b, 34, 14, 4, 2.4)
    line(b, 14, 15, 14, 33); line(b, 17, 24, 30, 24); line(b, 30, 24, 30, 18)
    return b

def i_ext():
    b = blank()
    rect(b, 8, 8, 13, 13); rect(b, 27, 8, 13, 13)
    rect(b, 8, 27, 13, 13, 2.6, ACC); rect(b, 27, 27, 13, 13)
    return b

def i_ai():
    b = blank()
    line(b, 24, 7, 24, 41, 2.4, ACC); line(b, 7, 24, 41, 24, 2.4, ACC)
    line(b, 12, 12, 36, 36, 2.2, ACC); line(b, 36, 12, 12, 36, 2.2, ACC)
    circle(b, 24, 24, 6, 2.4, ACC)
    return b

def i_file():
    b = blank()
    line(b, 12, 7, 30, 7); line(b, 30, 7, 36, 13); line(b, 36, 13, 36, 41)
    line(b, 36, 41, 12, 41); line(b, 12, 41, 12, 7)
    line(b, 30, 7, 30, 13); line(b, 30, 13, 36, 13)
    line(b, 18, 22, 30, 22); line(b, 18, 28, 30, 28); line(b, 18, 34, 26, 34)
    return b

def i_home():
    b = blank()
    line(b, 7, 23, 24, 9); line(b, 24, 9, 41, 23)
    line(b, 12, 20, 12, 39); line(b, 12, 39, 36, 39); line(b, 36, 39, 36, 20)
    rect(b, 20, 29, 8, 10, 2.2)
    return b

def i_code():
    b = blank()
    line(b, 18, 12, 8, 24); line(b, 8, 24, 18, 36)
    line(b, 30, 12, 40, 24); line(b, 40, 24, 30, 36)
    line(b, 27, 9, 21, 39, 2.2, ACC)
    return b

def i_terminal():
    b = blank(); rect(b, 7, 10, 34, 28)
    line(b, 13, 19, 19, 24); line(b, 19, 24, 13, 29); line(b, 24, 29, 33, 29)
    return b

def i_debug():
    b = blank()
    circle(b, 24, 26, 12); line(b, 24, 14, 24, 38)
    line(b, 12, 20, 7, 14); line(b, 36, 20, 41, 14)
    line(b, 12, 32, 7, 38); line(b, 36, 32, 41, 38)
    return b

def fill_rect(buf, x, y, w, h, c=INK):
    """实心矩形（停止键/圆点这类小块需要）。边缘 1px 做柔化，缩到 17px 时不锯齿。"""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            edge = min(xx - x, x + w - 1 - xx, yy - y, y + h - 1 - yy)
            a = 255 if edge >= 1 else 150
            put(buf, xx, yy, c, a)

def i_redo():
    b = blank()
    line(b, 31, 16, 39, 24); line(b, 39, 24, 31, 32)
    line(b, 21, 24, 39, 24); circle(b, 17, 24, 8, 2.4)
    return b

def i_copy():
    b = blank()
    rect(b, 8, 8, 20, 24)
    rect(b, 20, 16, 20, 24)
    return b

def i_paste():
    b = blank()
    rect(b, 11, 10, 26, 30)
    rect(b, 18, 6, 12, 8)
    line(b, 17, 22, 31, 22); line(b, 17, 29, 31, 29)
    return b

def i_search_next():
    b = blank()
    circle(b, 20, 20, 11)
    line(b, 28, 28, 38, 38)
    # 放大镜里一个向下箭头 = 找下一个
    line(b, 20, 14, 20, 25); line(b, 16, 21, 20, 26); line(b, 24, 21, 20, 26)
    return b

def i_goto():
    b = blank()
    line(b, 8, 9, 8, 39)
    line(b, 15, 18, 33, 18); line(b, 27, 12, 33, 18); line(b, 27, 24, 33, 18)
    line(b, 15, 30, 25, 30)
    return b

def i_indent():
    b = blank()
    line(b, 10, 9, 10, 39)
    line(b, 18, 24, 37, 24); line(b, 31, 18, 37, 24); line(b, 31, 30, 37, 24)
    line(b, 18, 12, 30, 12); line(b, 18, 36, 30, 36)
    return b

def i_align():
    b = blank()
    line(b, 9, 13, 39, 13); line(b, 9, 24, 29, 24); line(b, 9, 35, 35, 35)
    return b

def i_insert_window():
    b = blank()
    rect(b, 7, 9, 34, 30)
    line(b, 7, 17, 41, 17)
    line(b, 24, 22, 24, 34); line(b, 18, 28, 30, 28)
    return b

def i_panel_left():
    b = blank()
    rect(b, 7, 9, 34, 30)
    line(b, 17, 9, 17, 39)
    line(b, 10, 16, 14, 16); line(b, 10, 22, 14, 22); line(b, 10, 28, 14, 28)
    return b

def i_panel_right():
    b = blank()
    rect(b, 7, 9, 34, 30)
    line(b, 31, 9, 31, 39)
    line(b, 34, 16, 38, 16); line(b, 34, 22, 38, 22); line(b, 34, 28, 38, 28)
    return b

def i_toolbox():
    b = blank()
    rect(b, 7, 7, 15, 15); rect(b, 26, 7, 15, 15)
    rect(b, 7, 26, 15, 15); rect(b, 26, 26, 15, 15)
    return b

def i_wrap():
    b = blank()
    line(b, 8, 14, 40, 14)
    line(b, 40, 14, 40, 30); line(b, 40, 30, 16, 30)
    line(b, 22, 24, 16, 30); line(b, 22, 36, 16, 30)
    return b

def i_guides():
    b = blank()
    line(b, 14, 8, 14, 40, 2.0); line(b, 26, 8, 26, 40, 2.0)
    line(b, 8, 34, 40, 34, 2.2)
    return b

def i_curline():
    b = blank()
    line(b, 9, 13, 39, 13, 2.0)
    line(b, 9, 24, 39, 24, 3.6)
    line(b, 9, 35, 39, 35, 2.0)
    return b

def i_palette():
    b = blank()
    circle(b, 24, 24, 14)
    circle(b, 18, 19, 2.6, 2.8); circle(b, 30, 19, 2.6, 2.8); circle(b, 18, 30, 2.6, 2.8)
    return b

def i_layout():
    b = blank()
    rect(b, 7, 8, 34, 32)
    line(b, 23, 8, 23, 40); line(b, 7, 24, 41, 24)
    return b

def i_props():
    b = blank()
    line(b, 8, 14, 40, 14); circle(b, 19, 14, 3.2, 2.6)
    line(b, 8, 24, 40, 24); circle(b, 30, 24, 3.2, 2.6)
    line(b, 8, 34, 40, 34); circle(b, 22, 34, 3.2, 2.6)
    return b

def i_settings():
    b = blank()
    circle(b, 24, 24, 11)
    circle(b, 24, 24, 3.2, 2.6)
    line(b, 24, 6, 24, 12); line(b, 24, 36, 24, 42)
    line(b, 6, 24, 12, 24); line(b, 36, 24, 42, 24)
    return b

def i_clean():
    b = blank()
    line(b, 9, 15, 39, 15)
    rect(b, 14, 15, 20, 27)
    line(b, 19, 9, 29, 9); line(b, 19, 9, 19, 15); line(b, 29, 9, 29, 15)
    line(b, 20, 21, 20, 36); line(b, 28, 21, 28, 36)
    return b

def i_exit():
    b = blank()
    rect(b, 9, 8, 18, 32)
    line(b, 27, 24, 40, 24)
    line(b, 34, 19, 40, 24); line(b, 34, 29, 40, 24)
    return b

def i_stop():
    b = blank()
    fill_rect(b, 14, 14, 20, 20)
    return b

def i_about():
    b = blank()
    circle(b, 24, 24, 15)
    circle(b, 24, 16, 1.8, 2.8)
    line(b, 24, 22, 24, 33)
    return b

def i_fold():
    b = blank()
    # 上下两个箭头指向中间的横线 = 折叠
    line(b, 8, 24, 40, 24, 2.6)
    line(b, 16, 9, 24, 18); line(b, 24, 18, 32, 9)
    line(b, 16, 39, 24, 30); line(b, 24, 30, 32, 39)
    return b

def i_unfold():
    b = blank()
    # 上下两个箭头背离中间 = 展开
    line(b, 16, 18, 24, 9); line(b, 24, 9, 32, 18)
    line(b, 16, 30, 24, 39); line(b, 24, 39, 32, 30)
    return b

def i_error():
    """问题面板：错误（红圈 + 叉）。TreeView 画图标时纹理色是白色（不改色）⇒ 颜色只能烧进 PNG。"""
    b = blank()
    red = (220, 38, 38, 255)
    circle(b, 24, 24, 14, 3.0, red)
    line(b, 18, 18, 30, 30, 3.0, red)
    line(b, 30, 18, 18, 30, 3.0, red)
    return b

def i_warning():
    """问题面板：警告（琥珀色三角 + 感叹号）。"""
    b = blank()
    amb = (217, 119, 6, 255)
    line(b, 24, 8, 43, 39, 3.0, amb)
    line(b, 43, 39, 5, 39, 3.0, amb)
    line(b, 5, 39, 24, 8, 3.0, amb)
    line(b, 24, 18, 24, 29, 3.0, amb)
    circle(b, 24, 35, 1.4, 3.2, amb)
    return b

def i_cut():
    """资源管理器右键：剪切（剪刀）。"""
    b = blank()
    c = (75, 85, 99, 255)
    line(b, 12, 12, 34, 34, 3.0, c)
    line(b, 34, 12, 12, 34, 3.0, c)
    circle(b, 12, 36, 4.0, 2.5, c)
    circle(b, 36, 36, 4.0, 2.5, c)
    return b

def i_rename():
    """资源管理器右键：重命名（铅笔）。"""
    b = blank()
    c = (75, 85, 99, 255)
    line(b, 10, 38, 32, 16, 4.0, c)
    line(b, 30, 10, 38, 18, 3.0, c)
    line(b, 10, 38, 8, 42, 2.0, c)
    return b

def i_delete():
    """资源管理器右键：删除（垃圾桶）。"""
    b = blank()
    c = (220, 38, 38, 255)
    line(b, 12, 16, 36, 16, 3.0, c)   # 桶盖
    line(b, 16, 16, 17, 40, 3.0, c)   # 左侧
    line(b, 32, 16, 31, 40, 3.0, c)   # 右侧
    line(b, 17, 40, 31, 40, 3.0, c)   # 桶底
    line(b, 20, 12, 28, 12, 2.5, c)   # 提手
    return b

def i_new_file():
    """资源管理器右键：新建文件。加号放大并居中，缩到 16px 也能一眼认出（旧版加号贴边、糊成一团）。"""
    b = blank()
    c = (55, 65, 80, 255)
    line(b, 12, 7, 28, 7, 3.0, c)
    line(b, 28, 7, 36, 15, 3.0, c)
    line(b, 36, 15, 36, 41, 3.0, c)
    line(b, 36, 41, 12, 41, 3.0, c)
    line(b, 12, 41, 12, 7, 3.0, c)
    line(b, 28, 7, 28, 15, 3.0, c)
    line(b, 28, 15, 36, 15, 3.0, c)
    line(b, 18, 28, 30, 28, 3.0, ACC)
    line(b, 24, 22, 24, 34, 3.0, ACC)
    return b

def i_new_folder():
    """资源管理器右键：新建文件夹。轮廓加粗、加号居中，避免小尺寸下与文件夹折角挤在一起。"""
    b = blank()
    c = (55, 65, 80, 255)
    line(b, 7, 15, 19, 15, 3.0, c)
    line(b, 19, 15, 23, 20, 3.0, c)
    line(b, 23, 20, 41, 20, 3.0, c)
    line(b, 41, 20, 41, 38, 3.0, c)
    line(b, 41, 38, 7, 38, 3.0, c)
    line(b, 7, 38, 7, 15, 3.0, c)
    line(b, 17, 29, 31, 29, 3.0, ACC)
    line(b, 24, 22, 24, 36, 3.0, ACC)
    return b

def i_refresh():
    """资源管理器右键：刷新。开口圆环 + 大箭头，替代"整圆 + 小箭头"（16px 下旧版像个饼图）。"""
    b = blank()
    c = (55, 65, 80, 255)
    arc(b, 24, 24, 13, 45, 315, 3.0, c)
    # 实心箭头（描边版在 16px 下只剩一条小横线，看不出"刷新"）
    tri(b, 36, 18, 27, 14, 34, 23, c)
    return b

def i_open_project():
    """文件菜单：打开工程。文件夹里放一对代码尖括号，和"打开工作区"的文档图标区分开。"""
    b = blank()
    c = (55, 65, 80, 255)
    line(b, 7, 14, 7, 39, 3.0, c)
    line(b, 7, 14, 19, 14, 3.0, c)
    line(b, 19, 14, 23, 19, 3.0, c)
    line(b, 23, 19, 41, 19, 3.0, c)
    line(b, 41, 19, 41, 39, 3.0, c)
    line(b, 41, 39, 7, 39, 3.0, c)
    line(b, 20, 26, 16, 30, 2.6, ACC)
    line(b, 16, 30, 20, 34, 2.6, ACC)
    line(b, 28, 26, 32, 30, 2.6, ACC)
    line(b, 32, 30, 28, 34, 2.6, ACC)
    return b

def i_open_workspace():
    """文件菜单：打开工作区（.lenoide）。文档 + L<>，对应 LenoIDE 工程文件的图形标识。"""
    b = blank()
    c = (55, 65, 80, 255)
    line(b, 12, 7, 28, 7, 3.0, c)
    line(b, 28, 7, 36, 15, 3.0, c)
    line(b, 36, 15, 36, 41, 3.0, c)
    line(b, 36, 41, 12, 41, 3.0, c)
    line(b, 12, 41, 12, 7, 3.0, c)
    line(b, 28, 7, 28, 15, 3.0, c)
    line(b, 28, 15, 36, 15, 3.0, c)
    line(b, 17, 23, 17, 33, 2.6, ACC)
    line(b, 17, 33, 23, 33, 2.6, ACC)
    line(b, 26, 23, 23, 28, 2.6, ACC)
    line(b, 23, 28, 26, 33, 2.6, ACC)
    line(b, 30, 23, 33, 28, 2.6, ACC)
    line(b, 33, 28, 30, 33, 2.6, ACC)
    return b

def i_recent():
    """文件菜单：最近工程。时钟（蓝色指针）替代重复使用的文件夹图标。"""
    b = blank()
    c = (55, 65, 80, 255)
    circle(b, 24, 24, 14, 3.0, c)
    line(b, 24, 13, 24, 24, 3.0, c)
    line(b, 24, 24, 32, 28, 3.0, ACC)
    circle(b, 24, 24, 1.8, 3.0, c)
    return b

# ==================== 设计器对齐图标（★ 2026-12-08）====================
# 统一构图：**参考线**用 INK（深灰）、被对齐的**色块**用 ACC（蓝）—— 一眼看出"谁贴到谁上"。
#   按钮上**不加 image_tint**，保留这两色；否则整枚会被染成单色、参考线和色块分不开 ✗
def i_align_left():
    b = blank()
    line(b, 8, 8, 8, 40, 2.4)
    fill_rect(b, 12, 16, 26, 7, ACC)
    fill_rect(b, 12, 26, 16, 7, ACC)
    return b

def i_align_hcenter():
    b = blank()
    line(b, 24, 8, 24, 40, 2.4)
    fill_rect(b, 11, 16, 26, 7, ACC)
    fill_rect(b, 16, 26, 16, 7, ACC)
    return b

def i_align_right():
    b = blank()
    line(b, 40, 8, 40, 40, 2.4)
    fill_rect(b, 10, 16, 26, 7, ACC)
    fill_rect(b, 20, 26, 16, 7, ACC)
    return b

def i_align_top():
    b = blank()
    line(b, 8, 8, 40, 8, 2.4)
    fill_rect(b, 16, 12, 7, 26, ACC)
    fill_rect(b, 26, 12, 7, 16, ACC)
    return b

def i_align_vcenter():
    b = blank()
    line(b, 8, 24, 40, 24, 2.4)
    fill_rect(b, 16, 11, 7, 26, ACC)
    fill_rect(b, 26, 16, 7, 16, ACC)
    return b

def i_align_bottom():
    b = blank()
    line(b, 8, 40, 40, 40, 2.4)
    fill_rect(b, 16, 10, 7, 26, ACC)
    fill_rect(b, 26, 20, 7, 16, ACC)
    return b

print('生成 LenoIDE 图标到', os.path.abspath(OUT))
icons = [('new', i_new), ('open', i_open), ('save', i_save), ('undo', i_undo),
         ('run', i_run), ('run_bar', i_run_bar), ('build', i_build), ('search', i_search), ('git', i_git),
         ('ext', i_ext), ('ai', i_ai), ('file', i_file), ('home', i_home),
         ('code', i_code), ('terminal', i_terminal), ('debug', i_debug),
         ('redo', i_redo), ('copy', i_copy), ('paste', i_paste),
         ('search_next', i_search_next), ('goto', i_goto),
         ('indent', i_indent), ('align', i_align),
         ('insert_window', i_insert_window),
         ('panel_left', i_panel_left), ('panel_right', i_panel_right), ('toolbox', i_toolbox),
         ('wrap', i_wrap), ('guides', i_guides), ('curline', i_curline),
         ('palette', i_palette), ('layout', i_layout), ('props', i_props),
         ('settings', i_settings), ('clean', i_clean), ('exit', i_exit),
         ('stop', i_stop), ('about', i_about),
         ('fold', i_fold), ('unfold', i_unfold),
         ('error', i_error), ('warning', i_warning),
         ('cut', i_cut), ('rename', i_rename), ('delete', i_delete),
         ('new_file', i_new_file), ('new_folder', i_new_folder), ('refresh', i_refresh),
         ('open_project', i_open_project), ('open_workspace', i_open_workspace), ('recent', i_recent),
         ('align_left', i_align_left), ('align_hcenter', i_align_hcenter), ('align_right', i_align_right),
         ('align_top', i_align_top), ('align_vcenter', i_align_vcenter), ('align_bottom', i_align_bottom)]
for name, fn in icons:
    save(fn(), name)
