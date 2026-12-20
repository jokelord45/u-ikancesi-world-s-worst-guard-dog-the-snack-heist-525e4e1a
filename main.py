#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Wordless sight gag, drawn procedurally (pure stdlib, no network):
a huge, beaming guard dog in a too-small cap proudly holds up a wooden
ramp so a tiny raccoon can raid the cookie jar on the kitchen counter.
Cookies roll down the ramp like a conveyor belt straight into the
raccoon's bulging sack.  No text anywhere in the picture.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor for smooth edges
W = H = 1024
SW, SH = W * SS, H * SS

INK = (38, 30, 46)          # outline colour
WALL = (35, 62, 84)         # night-kitchen teal
WALL_D = (27, 48, 68)
FLOOR = (74, 52, 62)
COUNTER = (214, 164, 110)
CABINET = (146, 96, 84)
CABINET_D = (120, 76, 68)
DOG = (232, 176, 106)       # warm tan
DOG_D = (198, 132, 74)
CREAM = (252, 238, 210)
PINK = (244, 130, 140)
CAP = (52, 84, 150)
CAP_D = (36, 60, 112)
GOLD = (250, 198, 74)
RACC = (128, 134, 150)
RACC_D = (84, 88, 106)
RACC_L = (214, 218, 228)
COOKIE = (196, 128, 66)
COOKIE_D = (140, 84, 40)
SACK = (110, 150, 92)
GLASS = (176, 220, 232)
MOON = (250, 240, 190)
WHITE = (255, 252, 246)


class Canvas:
    def __init__(self):
        self.px = bytearray(SW * SH * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= SH:
            return
        x0 = max(0, int(x0)); x1 = min(SW - 1, int(x1))
        if x1 < x0:
            return
        row = y * SW * 3
        self.px[row + x0 * 3: row + (x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self.span(y, x0 * SS, x1 * SS, color)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        """Filled (optionally rotated) ellipse via per-row quadratic solve."""
        a = math.radians(rot)
        ca, sa = math.cos(a), math.sin(a)
        ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2)
        exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
        for yy in range(int((cy - exty) * SS), int((cy + exty) * SS) + 1):
            dy = yy / SS - cy
            # ( (dx*ca+dy*sa)/rx )^2 + ( (-dx*sa+dy*ca)/ry )^2 = 1
            A = (ca / rx) ** 2 + (sa / ry) ** 2
            B = 2 * dy * ca * sa * (1 / rx ** 2 - 1 / ry ** 2)
            C = (dy * sa / rx) ** 2 + (dy * ca / ry) ** 2 - 1
            disc = B * B - 4 * A * C
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            dx0 = (-B - sq) / (2 * A); dx1 = (-B + sq) / (2 * A)
            self.span(yy, (cx + dx0) * SS, (cx + dx1) * SS, color)

    def disc(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        n = len(pts)
        for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            y = yy / SS
            xs = []
            for i in range(n):
                x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, xs[i] * SS, xs[i + 1] * SS, color)

    def line(self, p0, p1, width, color):
        """Thick round-capped line: stamp discs along the segment."""
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        steps = max(2, int(dist / max(2.0, width * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.disc(p0[0] + (p1[0] - p0[0]) * t,
                      p0[1] + (p1[1] - p0[1]) * t, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 6))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev, p, width, color)
            prev = p

    def outlined_ellipse(self, cx, cy, rx, ry, color, rot=0.0, ow=7):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
        self.ellipse(cx, cy, rx, ry, color, rot)

    def outlined_polygon(self, pts, color, ow=7):
        self.polygon(pts, color)
        for i in range(len(pts)):
            self.line(pts[i], pts[(i + 1) % len(pts)], ow, INK)

    def outlined_line(self, p0, p1, width, color, ow=7):
        self.line(p0, p1, width + 2 * ow, INK)
        self.line(p0, p1, width, color)


def cookie(c, cx, cy, r, rot=0):
    c.outlined_ellipse(cx, cy, r, r * 0.92, COOKIE, rot, ow=5)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.1, 0.25), (-0.45, 0.35), (0.5, 0.3)):
        c.disc(cx + dx * r, cy + dy * r, r * 0.16, COOKIE_D)


def draw(c):
    # ---- kitchen backdrop -------------------------------------------------
    c.rect(0, 0, W, H, WALL)
    for x in range(0, W, 128):                      # subtle wall panels
        c.rect(x, 0, x + 4, 760, WALL_D)
    c.rect(0, 856, W, H, FLOOR)
    c.rect(0, 848, W, 860, INK)
    # moon window, top left
    c.outlined_polygon([(56, 56), (300, 56), (300, 330), (56, 330)], (22, 38, 62), ow=9)
    c.disc(238, 128, 40, MOON)
    c.disc(222, 116, 36, (22, 38, 62))
    for sx, sy in ((96, 104), (140, 210), (92, 282), (262, 252), (180, 84)):
        c.disc(sx, sy, 5, MOON)
    c.line((178, 56), (178, 330), 9, INK)
    c.line((56, 193), (300, 193), 9, INK)

    # ---- counter (right) --------------------------------------------------
    c.rect(548, 612, W, 856, CABINET)
    c.rect(548, 612, 566, 856, CABINET_D)
    for x0 in (600, 782):
        c.outlined_polygon([(x0, 656), (x0 + 150, 656), (x0 + 150, 812), (x0, 812)],
                           CABINET_D, ow=6)
        c.disc(x0 + 75, 686, 11, GOLD)
        c.disc(x0 + 75, 686, 11, GOLD)
    c.outlined_polygon([(524, 574), (W, 574), (W, 622), (524, 622)], COUNTER, ow=8)

    # cookie jar on the counter, lid flipped open
    jar = [(828, 424), (966, 424), (950, 578), (844, 578)]
    c.polygon(jar, GLASS)
    for cx, cy, r in ((876, 540, 33), (928, 546, 30), (900, 494, 32)):
        cookie(c, cx, cy, r)
    for i in range(len(jar)):
        c.line(jar[i], jar[(i + 1) % len(jar)], 8, INK)
    c.line((852, 452), (864, 540), 11, WHITE)       # glass highlight
    # lid, hinged open and leaning back, kept inside the frame
    c.outlined_ellipse(972, 382, 52, 17, (196, 84, 84), rot=-42, ow=6)
    c.disc(950, 350, 14, INK); c.disc(950, 350, 8, GOLD)

    # ---- THE DOG: huge, upright, beaming ----------------------------------
    # wagging tail with motion arcs
    for r, a0, a1 in ((118, 150, 215), (152, 155, 210)):
        c.arc(196, 742, r, r * 0.82, a0, a1, 9, (250, 240, 200))
    c.outlined_line((238, 770), (116, 668), 46, DOG_D)
    c.disc(112, 664, 30, CREAM)
    c.disc(112, 664, 30, INK); c.disc(112, 664, 23, CREAM)
    # hind legs / feet planted like a proud weightlifter
    c.outlined_ellipse(300, 884, 96, 42, DOG, rot=-6)
    c.outlined_ellipse(492, 892, 100, 44, DOG, rot=5)
    for fx in (248, 292, 440, 486):
        c.line((fx, 862), (fx - 4, 896), 6, INK)
    # big belly body
    c.outlined_ellipse(392, 660, 178, 216, DOG, rot=-8)
    c.ellipse(420, 700, 116, 150, CREAM, rot=-8)
    # too-small guard vest hugging the belly, buttons straining
    c.polygon([(268, 540), (372, 610), (330, 800), (252, 700), (244, 600)], CAP)
    c.polygon([(520, 530), (424, 610), (478, 792), (548, 690), (552, 590)], CAP)
    c.line((372, 610), (330, 800), 7, INK)
    c.line((424, 610), (478, 792), 7, INK)
    for bx, by in ((398, 640), (404, 706), (412, 768)):
        c.disc(bx, by, 12, INK); c.disc(bx, by, 7, GOLD)
    # both arms reach right to hoist the ramp (plank drawn over them next)
    c.outlined_line((512, 548), (676, 612), 60, DOG)
    c.outlined_line((500, 648), (584, 724), 64, DOG)
    # head
    c.outlined_ellipse(386, 356, 168, 148, DOG, rot=-4)
    # floppy ears flying with enthusiasm
    c.outlined_ellipse(228, 330, 56, 118, DOG_D, rot=24)
    c.outlined_ellipse(548, 318, 52, 104, DOG_D, rot=-30)
    c.ellipse(238, 348, 30, 80, (172, 102, 58), rot=24)
    # muzzle, huge open grin, tongue lolling
    c.outlined_ellipse(410, 436, 104, 72, CREAM, rot=-3)
    mouth = [(336, 448), (494, 436), (474, 516), (366, 526)]
    c.polygon(mouth, (110, 44, 54))
    for i in range(4):
        c.line(mouth[i], mouth[(i + 1) % 4], 7, INK)
    c.ellipse(428, 508, 42, 32, PINK, rot=8)         # tongue lolling out
    c.line((428, 484), (432, 528), 6, (214, 96, 110))
    # two goofy buck teeth, rounded, not fangs
    for tx in (384, 420):
        c.outlined_polygon([(tx, 444), (tx + 30, 442), (tx + 28, 476), (tx + 2, 478)],
                           WHITE, ow=4)
    c.outlined_ellipse(414, 398, 40, 28, INK, rot=-4, ow=3)   # nose
    c.ellipse(400, 388, 13, 8, (120, 116, 132), rot=-20)
    # blissfully closed happy eyes (upward arcs) + raised brows
    c.arc(308, 336, 34, 26, 180, 360, 11, INK)
    c.arc(478, 326, 34, 26, 180, 360, 11, INK)
    c.arc(308, 292, 36, 20, 200, 340, 8, DOG_D)
    c.arc(478, 282, 36, 20, 200, 340, 8, DOG_D)
    c.disc(272, 410, 26, (246, 168, 150))            # blush
    c.disc(522, 398, 24, (246, 168, 150))
    # tiny guard cap perched on top, tilted, badge shining
    c.polygon([(296, 238), (470, 218), (492, 268), (286, 282)], CAP)
    for i in range(4):
        pts = [(296, 238), (470, 218), (492, 268), (286, 282)]
        c.line(pts[i], pts[(i + 1) % 4], 7, INK)
    c.outlined_ellipse(486, 276, 62, 16, CAP_D, rot=-6, ow=5)  # brim
    c.disc(384, 246, 20, GOLD); c.disc(384, 246, 20, INK); c.disc(384, 246, 14, GOLD)
    # ---- THE RAMP, in front of the dog: his proud invention ---------------
    # A long plank from low by his feet up to the counter top, so the
    # raccoon can stroll straight into the cookie jar.
    ramp_top = (838, 566)
    ramp_bot = (318, 838)
    c.outlined_polygon([(ramp_top[0] + 6, ramp_top[1] + 34),
                        (ramp_bot[0] + 44, ramp_bot[1] + 30),
                        (ramp_bot[0] - 8, ramp_bot[1] - 30),
                        (ramp_top[0] - 46, ramp_top[1] - 26)],
                       (186, 134, 82), ow=8)
    for t in (0.12, 0.3, 0.48, 0.66, 0.84):         # cross slats
        x = ramp_bot[0] + (ramp_top[0] - ramp_bot[0]) * t
        y = ramp_bot[1] + (ramp_top[1] - ramp_bot[1]) * t
        c.line((x - 26, y + 26), (x + 24, y - 28), 7, (146, 98, 58))
    # paws clamped proudly over the plank, hoisting it
    c.outlined_ellipse(684, 640, 46, 37, DOG, rot=24)
    c.outlined_ellipse(588, 714, 48, 39, DOG, rot=24)
    for px, py in ((662, 616), (690, 612), (566, 688), (594, 684)):
        c.line((px, py), (px + 10, py + 27), 6, INK)

    # ---- THE RACCOON: tiny, smug, mid-heist on the ramp -------------------
    # bulging sack slung on its back, cookies poking out of the tied neck
    c.outlined_ellipse(626, 486, 62, 74, SACK, rot=16)
    cookie(c, 600, 424, 27); cookie(c, 648, 416, 23)
    c.line((606, 448), (652, 440), 12, (84, 116, 68))
    c.line((652, 520), (706, 548), 10, (84, 116, 68))
    # striped tail curling up in triumph
    c.outlined_line((660, 566), (596, 606), 38, RACC)
    for tx, ty in ((632, 584), (610, 598)):
        c.line((tx - 6, ty - 17), (tx + 12, ty + 15), 13, RACC_D)
    # body scrambling up the plank
    c.outlined_ellipse(702, 536, 72, 58, RACC, rot=-24)
    c.ellipse(714, 552, 44, 34, RACC_L, rot=-24)
    # little legs braced flat on the ramp surface
    c.outlined_line((664, 578), (646, 632), 30, RACC_D)
    c.outlined_line((726, 584), (726, 606), 30, RACC_D)
    c.outlined_ellipse(640, 640, 26, 14, RACC_D, rot=24, ow=4)
    c.outlined_ellipse(732, 612, 26, 14, RACC_D, rot=24, ow=4)
    # head with mask, stuffed cheeks, one cookie clamped in its teeth
    c.outlined_ellipse(762, 462, 62, 54, RACC, rot=-10)
    c.polygon([(724, 414), (712, 372), (752, 396)], RACC)   # ears
    c.polygon([(788, 404), (806, 366), (820, 410)], RACC)
    c.polygon([(728, 408), (722, 384), (744, 398)], PINK)
    c.polygon([(792, 400), (804, 378), (812, 404)], PINK)
    c.ellipse(766, 452, 56, 30, RACC_D, rot=-8)              # bandit mask
    c.ellipse(770, 492, 40, 30, RACC_L, rot=-6)              # muzzle/cheeks
    c.disc(736, 492, 24, RACC_L); c.disc(806, 484, 24, RACC_L)  # stuffed cheeks
    c.disc(742, 450, 10, WHITE); c.disc(796, 444, 10, WHITE)
    c.disc(746, 452, 5, INK); c.disc(800, 446, 5, INK)       # sly side-eye up at jar
    c.arc(742, 428, 16, 10, 200, 330, 6, INK)                # smug brows
    c.arc(796, 422, 16, 10, 210, 340, 6, INK)
    c.outlined_ellipse(772, 478, 13, 9, INK, ow=2)           # nose
    # one paw plunged into the jar, the other giving a thumbs-up
    c.outlined_line((744, 538), (854, 492), 28, RACC)
    c.disc(860, 490, 20, RACC_D)
    c.outlined_line((672, 514), (606, 462), 28, RACC)
    c.disc(600, 454, 19, RACC_D)
    c.line((594, 444), (586, 414), 14, RACC_D)               # thumb up!
    cookie(c, 798, 522, 28, rot=20)                          # cookie clamped in teeth
    # little motion arcs behind the cookies rolling down the ramp
    for mx, my in ((516, 682), (426, 752)):
        c.arc(mx, my, 30, 30, -50, 60, 6, (250, 240, 200))

    # cookies rolling down the ramp conveyor + crumbs
    cookie(c, 474, 706, 32, rot=15)
    cookie(c, 384, 776, 28, rot=-10)
    for cx, cy in ((528, 668), (428, 742), (338, 812)):
        c.disc(cx, cy, 6, COOKIE_D)
    # four-point sparkles of pride around the dog's cap badge
    for sx, sy, r in ((384, 188, 20), (322, 204, 13), (448, 196, 13)):
        c.polygon([(sx, sy - r), (sx + r * 0.28, sy - r * 0.28), (sx + r, sy),
                   (sx + r * 0.28, sy + r * 0.28), (sx, sy + r),
                   (sx - r * 0.28, sy + r * 0.28), (sx - r, sy),
                   (sx - r * 0.28, sy - r * 0.28)], GOLD)


def downsample(c):
    out = bytearray(W * H * 3)
    px = c.px
    for y in range(H):
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x; i1 = r1 + 6 * x; j = o + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return out


def write_png(path, rgb):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += rgb[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    c = Canvas()
    draw(c)
    out_dir = "/output" if os.path.isdir("/output") else "."
    write_png(os.path.join(out_dir, "entry.png"), downsample(c))


if __name__ == "__main__":
    main()
