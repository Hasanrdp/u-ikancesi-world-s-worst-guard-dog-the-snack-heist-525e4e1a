#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

A wordless sight gag drawn with pure-stdlib raster primitives:
a huge, beaming guard dog in a crooked cap waves encouragement and
holds out a catching-tray while a tiny masked raccoon, cheeks
stuffed, raids the cookie jar on the kitchen counter.
Writes one 1024x1024 PNG. No text anywhere in the picture.
"""
import hashlib
import math
import os
import struct
import sys
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

INK = (29, 42, 50)
WALL_A = (23, 71, 90)
WALL_B = (19, 60, 78)
WALL_C = (15, 50, 66)
FLOOR = (92, 58, 40)
FLOOR_D = (74, 45, 30)
CREAM = (255, 243, 214)
GOLD_FUR = (240, 178, 84)
GOLD_D = (214, 144, 58)
EAR_BROWN = (146, 90, 44)
BELLY = (255, 231, 190)
PINK = (244, 130, 150)
TONGUE = (238, 110, 135)
NAVY = (38, 58, 110)
NAVY_D = (28, 42, 84)
RED = (214, 58, 64)
BADGE = (250, 198, 64)
GRAY = (139, 150, 160)
GRAY_D = (92, 104, 116)
GRAY_L = (214, 221, 226)
MASK = (52, 62, 72)
COUNTER = (250, 226, 178)
CABINET = (44, 112, 116)
CABINET_D = (34, 92, 96)
COOKIE = (222, 164, 92)
COOKIE_D = (150, 94, 44)
GLASS = (186, 226, 232)
SILVER = (198, 208, 216)
SACK = (176, 124, 72)
CHEESE = (252, 200, 70)
WHITE = (255, 255, 255)
HEART = (244, 96, 120)
MOON = (255, 240, 190)


def px(x, y, color, alpha=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha == 255:
            buf[i], buf[i + 1], buf[i + 2] = color
        else:
            a = alpha / 255.0
            buf[i] = int(buf[i] * (1 - a) + color[0] * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + color[1] * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + color[2] * a)


def rect(x, y, w, h, color, alpha=255):
    for yy in range(max(0, y), min(H, y + h)):
        for xx in range(max(0, x), min(W, x + w)):
            px(xx, yy, color, alpha)


def ellipse(cx, cy, rx, ry, color, rot=0.0, outline=None, ow=7, alpha=255):
    if outline is not None:
        ellipse(cx, cy, rx + ow, ry + ow, outline, rot)
    cr, sr = math.cos(rot), math.sin(rot)
    reach = int(max(rx, ry)) + 2
    for yy in range(cy - reach, cy + reach + 1):
        for xx in range(cx - reach, cx + reach + 1):
            dx, dy = xx - cx, yy - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                px(xx, yy, color, alpha)


def circle(cx, cy, r, color, outline=None, ow=7, alpha=255):
    ellipse(cx, cy, r, r, color, 0.0, outline, ow, alpha)


def capsule(x1, y1, x2, y2, w, color, outline=None):
    if outline is not None:
        capsule(x1, y1, x2, y2, w + 14, outline)
    r = w / 2.0
    minx, maxx = int(min(x1, x2) - r - 2), int(max(x1, x2) + r + 2)
    miny, maxy = int(min(y1, y2) - r - 2), int(max(y1, y2) + r + 2)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            t = max(0.0, min(1.0, ((xx - x1) * dx + (yy - y1) * dy) / length2))
            ex, ey = x1 + t * dx - xx, y1 + t * dy - yy
            if ex * ex + ey * ey <= r * r:
                px(xx, yy, color)


def poly(points, color, outline=None, ow=7, alpha=255):
    minx = int(min(p[0] for p in points))
    maxx = int(max(p[0] for p in points))
    miny = int(min(p[1] for p in points))
    maxy = int(max(p[1] for p in points))
    n = len(points)
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > yy) != (yj > yy):
                    if xx < (xj - xi) * (yy - yi) / (yj - yi) + xi:
                        inside = not inside
                j = i
            if inside:
                px(xx, yy, color, alpha)
    if outline is not None:
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            capsule(x1, y1, x2, y2, ow, outline)


def arc(cx, cy, r, a1, a2, w, color):
    steps = max(12, int(abs(a2 - a1) * r / 4))
    prev = None
    for i in range(steps + 1):
        a = a1 + (a2 - a1) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev is not None:
            capsule(prev[0], prev[1], p[0], p[1], w, color)
        prev = p


def cookie(cx, cy, r):
    circle(cx, cy, r, COOKIE, INK, 5)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.1), (-0.45, 0.4), (0.45, 0.35)):
        circle(int(cx + dx * r), int(cy + dy * r), max(3, r // 6), COOKIE_D)


def heart(cx, cy, s, color=HEART):
    circle(cx - s // 2, cy - s // 3, s // 2, color)
    circle(cx + s // 2, cy - s // 3, s // 2, color)
    poly([(cx - s, cy - s // 4), (cx + s, cy - s // 4), (cx, cy + s)], color)


def sparkle(cx, cy, s, color=BADGE):
    poly([(cx, cy - s), (cx + s // 4, cy - s // 4), (cx + s, cy),
          (cx + s // 4, cy + s // 4), (cx, cy + s), (cx - s // 4, cy + s // 4),
          (cx - s, cy), (cx - s // 4, cy - s // 4)], color)


def draw_background():
    rect(0, 0, W, 300, WALL_A)
    rect(0, 300, W, 280, WALL_B)
    rect(0, 580, W, 260, WALL_C)
    rect(0, 840, W, 184, FLOOR)
    for x in range(60, W, 150):
        capsule(x, 845, x - 40, 1024, 6, FLOOR_D)
    capsule(0, 842, W, 842, 8, FLOOR_D)
    # window with moon, top right
    rect(782, 62, 196, 238, (16, 38, 62))
    rect(782, 62, 196, 238, (16, 38, 62))
    for x, y in ((820, 110), (880, 90), (940, 150), (830, 220), (925, 250), (870, 180)):
        sparkle(x, y, 9, WHITE)
    circle(918, 122, 34, MOON)
    circle(900, 110, 30, (16, 38, 62))
    capsule(782, 62, 978, 62, 12, CREAM)
    capsule(782, 300, 978, 300, 12, CREAM)
    capsule(782, 62, 782, 300, 12, CREAM)
    capsule(978, 62, 978, 300, 12, CREAM)
    capsule(880, 62, 880, 300, 9, CREAM)
    capsule(782, 181, 978, 181, 9, CREAM)


def draw_counter():
    rect(512, 592, 512, 330, CABINET)
    rect(512, 592, 512, 26, CABINET_D)
    for x in (560, 730, 900):
        rect(x, 650, 130, 220, CABINET_D)
        rect(x + 10, 660, 110, 200, CABINET)
        circle(x + 108, 762, 9, BADGE, INK, 3)
    # countertop slab
    rect(492, 556, 532, 40, COUNTER)
    capsule(492, 556, 1024, 556, 8, INK)
    capsule(492, 596, 1024, 596, 8, INK)
    capsule(492, 556, 492, 596, 8, INK)


def draw_dog_tail_and_body():
    # wagging tail thumping against the cabinet, motion arcs around the tip
    capsule(438, 826, 548, 768, 54, GOLD_FUR, INK)
    capsule(548, 768, 592, 700, 46, GOLD_FUR, INK)
    capsule(578, 724, 592, 700, 40, GOLD_D)
    arc(596, 716, 74, -1.15, 0.15, 9, CREAM)
    arc(596, 716, 106, -1.0, 0.05, 9, CREAM)
    # sitting body
    ellipse(268, 742, 212, 182, GOLD_FUR, outline=INK, ow=8)
    ellipse(302, 612, 178, 208, GOLD_FUR, outline=INK, ow=8)
    ellipse(336, 668, 112, 152, BELLY)
    # hind foot with toes
    ellipse(448, 912, 96, 44, GOLD_FUR, outline=INK, ow=7)
    for tx in (486, 516):
        capsule(tx, 884, tx + 6, 912, 7, INK)
    ellipse(150, 918, 82, 40, GOLD_FUR, outline=INK, ow=7)
    # chest badge: gold shield, no lettering
    poly([(196, 566), (258, 566), (258, 624), (227, 656), (196, 624)],
         BADGE, INK, 6)
    sparkle(227, 600, 22, NAVY)


def draw_dog_arms():
    # long helpful arm stretching right, holding a tray under the jar
    capsule(428, 628, 820, 622, 62, GOLD_FUR, INK)
    ellipse(848, 628, 48, 32, GOLD_FUR, outline=INK, ow=6)
    ellipse(862, 600, 112, 24, SILVER, outline=INK, ow=6)
    ellipse(862, 592, 92, 16, (226, 234, 240))
    cookie(818, 578, 27)
    cookie(872, 570, 30)
    cookie(916, 580, 24)
    # other paw waves encouragement at the thief, toe beans out
    capsule(192, 652, 104, 580, 60, GOLD_FUR, INK)
    ellipse(84, 548, 44, 54, GOLD_FUR, rot=0.35, outline=INK, ow=7)
    ellipse(84, 566, 22, 26, PINK, rot=0.35)
    for tx, ty in ((52, 512), (80, 500), (108, 512)):
        ellipse(tx, ty, 11, 15, PINK, rot=0.35)
    arc(84, 548, 76, 2.7, 4.1, 9, CREAM)
    arc(84, 548, 104, 2.85, 3.95, 9, CREAM)


def draw_dog_head():
    # floppy ears
    ellipse(148, 352, 58, 138, EAR_BROWN, rot=0.22, outline=INK, ow=7)
    ellipse(466, 344, 54, 128, EAR_BROWN, rot=-0.25, outline=INK, ow=7)
    ellipse(156, 372, 30, 96, GOLD_D, rot=0.22)
    # head
    ellipse(306, 322, 178, 164, GOLD_FUR, outline=INK, ow=8)
    ellipse(306, 238, 120, 62, (248, 196, 110))
    # muzzle, nose, huge grin, lolling tongue
    ellipse(338, 408, 108, 76, BELLY)
    ellipse(382, 368, 44, 31, INK)
    ellipse(366, 356, 14, 9, WHITE)
    arc(338, 392, 78, 0.25, 2.75, 11, INK)
    ellipse(352, 478, 34, 52, TONGUE, outline=INK, ow=6)
    capsule(352, 448, 352, 508, 6, (196, 72, 98))
    # eyes looking up-right at the raccoon, brows raised in delight
    ellipse(252, 302, 35, 44, WHITE, outline=INK, ow=6)
    ellipse(368, 296, 35, 44, WHITE, outline=INK, ow=6)
    circle(268, 284, 16, INK)
    circle(384, 278, 16, INK)
    circle(274, 277, 6, WHITE)
    circle(390, 271, 6, WHITE)
    arc(252, 262, 40, 3.5, 5.9, 10, EAR_BROWN)
    arc(368, 256, 40, 3.5, 5.9, 10, EAR_BROWN)
    # blush
    ellipse(196, 398, 30, 18, PINK, alpha=170)
    ellipse(452, 392, 28, 17, PINK, alpha=170)
    # crooked guard cap with gold badge and brim
    ellipse(288, 190, 152, 76, NAVY, rot=-0.10, outline=INK, ow=7)
    ellipse(288, 168, 118, 52, NAVY_D, rot=-0.10)
    ellipse(408, 228, 98, 25, NAVY_D, rot=-0.16, outline=INK, ow=6)
    circle(292, 182, 30, BADGE, INK, 6)
    sparkle(292, 182, 19, NAVY)
    # red collar with paw tag
    arc(306, 452, 138, 0.35, 2.8, 34, RED)
    arc(306, 452, 138, 0.35, 2.8, 8, INK)
    circle(352, 556, 27, BADGE, INK, 6)
    circle(352, 562, 10, NAVY)
    for dx, dy in ((-14, -8), (0, -14), (14, -8)):
        circle(352 + dx, 556 + dy, 5, NAVY)


def draw_jar_and_loot():
    # big open cookie jar on the counter, lid knocked aside
    rect(848, 402, 140, 154, GLASS)
    capsule(848, 402, 848, 556, 8, INK)
    capsule(988, 402, 988, 556, 8, INK)
    capsule(848, 556, 988, 556, 8, INK)
    cookie(892, 512, 31)
    cookie(950, 500, 29)
    cookie(920, 456, 27)
    ellipse(918, 402, 72, 22, (214, 240, 244), outline=INK, ow=6)
    ellipse(918, 402, 50, 13, (120, 84, 48))
    cookie(892, 392, 24)
    ellipse(872, 470, 16, 52, WHITE, alpha=130)
    # lid knocked onto the counter
    ellipse(790, 548, 42, 15, RED, outline=INK, ow=5)
    circle(790, 534, 11, RED, INK, 4)
    # a cookie tumbling off the counter toward the dog's tray
    cookie(848, 556, 21)
    for x, y in ((824, 532), (902, 566), (856, 520)):
        circle(x, y, 5, COOKIE_D)
    # a cheese wedge already claimed, sitting by the jar
    poly([(1000, 556), (1000, 512), (958, 556)], CHEESE, INK, 5)
    circle(986, 540, 8, (226, 168, 40))


def draw_raccoon():
    # big striped tail curling up behind
    tail_pts = [(766, 518), (818, 472), (840, 402), (822, 334), (784, 300)]
    for i in range(len(tail_pts) - 1):
        x1, y1 = tail_pts[i]
        x2, y2 = tail_pts[i + 1]
        capsule(x1, y1, x2, y2, 58, GRAY if i % 2 == 0 else MASK, INK)
    circle(782, 298, 28, MASK, INK, 6)
    # tiptoe legs: one planted, one kicked back ballet-style
    capsule(676, 522, 668, 556, 34, GRAY_D, INK)
    ellipse(664, 558, 30, 13, MASK, outline=INK, ow=5)
    capsule(730, 516, 792, 540, 32, GRAY_D, INK)
    ellipse(806, 542, 30, 13, MASK, rot=0.4, outline=INK, ow=5)
    # body leaning into the heist
    ellipse(700, 452, 88, 100, GRAY, rot=-0.12, outline=INK, ow=7)
    ellipse(692, 472, 54, 70, GRAY_L, rot=-0.12)
    # arm reaching into the jar, cookie in paw
    capsule(756, 420, 838, 452, 36, GRAY, INK)
    circle(848, 456, 22, MASK, INK, 5)
    cookie(862, 438, 24)
    # other arm clutching an overflowing loot sack
    capsule(642, 438, 592, 500, 36, GRAY, INK)
    ellipse(596, 584, 72, 74, SACK, outline=INK, ow=7)
    poly([(556, 528), (636, 528), (612, 492), (580, 492)], SACK, INK, 6)
    ellipse(596, 520, 44, 16, (146, 98, 52), outline=INK, ow=5)
    arc(596, 584, 46, 0.4, 2.7, 7, (146, 98, 52))
    poly([(540, 558), (582, 550), (588, 592), (546, 600)], (204, 156, 96), INK, 4)
    for sx, sy in ((548, 562), (566, 558), (580, 556), (552, 594), (572, 590)):
        circle(sx, sy, 3, INK)
    cookie(566, 482, 24)
    cookie(616, 478, 26)
    poly([(592, 496), (632, 452), (648, 500)], CHEESE, INK, 5)
    circle(594, 512, 21, MASK, INK, 5)
    # head: ears, mask, smug half-lidded eyes, stuffed cheeks
    poly([(624, 292), (640, 232), (682, 272)], GRAY, INK, 6)
    poly([(756, 292), (740, 232), (698, 272)], GRAY, INK, 6)
    poly([(640, 278), (648, 248), (668, 270)], PINK)
    poly([(740, 278), (732, 248), (712, 270)], PINK)
    circle(690, 344, 82, GRAY, INK, 7)
    ellipse(690, 392, 52, 40, GRAY_L)
    poly([(606, 330), (650, 306), (730, 306), (774, 330), (736, 364),
          (644, 364)], MASK)
    ellipse(656, 334, 21, 17, WHITE)
    ellipse(724, 334, 21, 17, WHITE)
    circle(656, 338, 9, INK)
    circle(724, 338, 9, INK)
    circle(659, 334, 3, WHITE)
    circle(727, 334, 3, WHITE)
    capsule(632, 320, 680, 320, 9, MASK)
    capsule(700, 320, 748, 320, 9, MASK)
    # bulging stuffed cheeks with crumbs
    circle(636, 404, 29, (198, 208, 216), INK, 5)
    circle(744, 404, 29, (198, 208, 216), INK, 5)
    for x, y in ((628, 394), (646, 414), (736, 394), (754, 414)):
        circle(x, y, 5, COOKIE_D)
    ellipse(690, 378, 17, 12, INK)
    arc(690, 388, 30, 0.3, 2.2, 8, INK)
    cookie(724, 412, 16)
    for x1, y1, x2, y2 in ((628, 384, 584, 376), (628, 398, 586, 402),
                           (752, 384, 796, 376), (752, 398, 794, 402)):
        capsule(x1, y1, x2, y2, 4, GRAY_L)


def draw_extras():
    heart(512, 238, 30)
    heart(566, 318, 22)
    heart(478, 160, 18)
    sparkle(640, 210, 20)
    sparkle(812, 250, 16)
    sparkle(548, 420, 14)
    # crumb trail across the counter
    for x, y in ((520, 548), (660, 550), (720, 546), (770, 552)):
        circle(x, y, 5, COOKIE_D)


def render():
    draw_background()
    draw_counter()
    draw_dog_tail_and_body()
    draw_jar_and_loot()
    draw_raccoon()
    draw_dog_arms()
    draw_dog_head()
    draw_extras()


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


EXPECTED_BYTES = 33776
EXPECTED_SHA256 = "205839c3ed0288cf3781e78822c80072fd71db263f40614d229467d25bc712c4"


def main():
    render()
    data = png_bytes()
    # the picture is deterministic: refuse to ship a changed frame
    assert len(data) == EXPECTED_BYTES, len(data)
    assert hashlib.sha256(data).hexdigest() == EXPECTED_SHA256
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"wrote {out}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
