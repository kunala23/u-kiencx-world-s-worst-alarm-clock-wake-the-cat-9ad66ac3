import math
import os
import stat
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, wdt, c, a0=0, a1=360):
    for deg in range(a0, a1):
        a = math.radians(deg)
        for r2 in range(r - wdt, r + 1):
            put(int(cx + r2 * math.cos(a)), int(cy + r2 * math.sin(a)), c)


def line(x0, y0, x1, y1, wdt, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        circle(x, y, wdt, c)


def tri(p1, p2, p3, c):
    minx = min(p1[0], p2[0], p3[0]); maxx = max(p1[0], p2[0], p3[0])
    miny = min(p1[1], p2[1], p3[1]); maxy = max(p1[1], p2[1], p3[1])
    d = (p2[1] - p3[1]) * (p1[0] - p3[0]) + (p3[0] - p2[0]) * (p1[1] - p3[1])
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((p2[1] - p3[1]) * (x - p3[0]) + (p3[0] - p2[0]) * (y - p3[1])) / d
            b = ((p3[1] - p1[1]) * (x - p3[0]) + (p1[0] - p3[0]) * (y - p3[1])) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                put(x, y, c)


# room: dawn wall, floor, window with sun
rect(0, 0, W, 760, (252, 222, 178))
rect(0, 760, W, H, (196, 138, 96))
rect(60, 60, 330, 330, (255, 248, 230))
rect(76, 76, 314, 314, (168, 216, 240))
circle(250, 140, 46, (255, 205, 60))
for deg in range(0, 360, 45):
    a = math.radians(deg)
    line(int(250 + 58 * math.cos(a)), int(140 + 58 * math.sin(a)),
         int(250 + 82 * math.cos(a)), int(140 + 82 * math.sin(a)), 6, (255, 180, 40))
rect(188, 76, 202, 314, (255, 248, 230))
rect(76, 188, 314, 202, (255, 248, 230))

# bed
rect(430, 640, 1000, 700, (120, 84, 56))
rect(430, 700, 1000, 800, (90, 140, 200))
rect(430, 700, 1000, 740, (110, 165, 225))
rect(440, 600, 640, 700, (255, 255, 255))
rect(440, 600, 640, 624, (235, 235, 245))

# giant sleepy orange cat curled on bed
ORANGE = (245, 145, 45); DARK = (205, 105, 25); CREAM = (255, 230, 200)
ellipse(760, 640, 215, 105, ORANGE)          # body loaf
ellipse(760, 675, 180, 70, CREAM)            # belly
for sx in (660, 730, 800, 870):              # back stripes
    ellipse(sx, 565, 16, 34, DARK)
circle(575, 600, 88, ORANGE)                 # head on pillow
tri((512, 545), (528, 470), (568, 532), ORANGE)   # ears
tri((600, 522), (648, 458), (656, 540), ORANGE)
tri((524, 532), (533, 492), (554, 526), (250, 180, 180))
tri((614, 518), (640, 482), (646, 530), (250, 180, 180))
ellipse(575, 640, 46, 34, CREAM)             # muzzle
circle(575, 622, 9, (230, 110, 130))         # nose
ring(538, 592, 17, 5, (60, 40, 30), 15, 165)   # closed eyes (arcs)
ring(614, 592, 17, 5, (60, 40, 30), 15, 165)
for dy in (-12, 0, 12):                      # whiskers
    line(520, 632 + dy, 452, 624 + dy * 2, 3, (120, 90, 70))
    line(630, 632 + dy, 698, 624 + dy * 2, 3, (120, 90, 70))
ellipse(940, 700, 70, 34, ORANGE)            # tail draped off bed
ellipse(985, 735, 34, 58, ORANGE)
ellipse(985, 760, 34, 20, DARK)
ellipse(660, 725, 62, 30, ORANGE)            # paws
ellipse(700, 730, 40, 24, CREAM)

# sleep bubbles rising from cat
for cx, cy, r in ((500, 470, 16), (462, 412, 24), (412, 338, 34)):
    ring(cx, cy, r, 6, (150, 170, 210))

# hopeless alarm clock on floor, bells ringing, megaphone aimed at cat
RED = (220, 60, 60); FACE = (255, 252, 240)
line(180, 880, 150, 960, 12, (90, 60, 40))   # legs
line(300, 880, 335, 960, 12, (90, 60, 40))
ellipse(120, 560, 62, 44, RED)               # bells
ellipse(362, 560, 62, 44, RED)
line(150, 600, 195, 650, 10, (90, 60, 40))
line(332, 600, 288, 650, 10, (90, 60, 40))
circle(241, 740, 150, RED)                   # body
circle(241, 740, 126, FACE)                  # face
for deg in range(0, 360, 30):                # tick marks
    a = math.radians(deg)
    line(int(241 + 104 * math.cos(a)), int(740 + 104 * math.sin(a)),
         int(241 + 118 * math.cos(a)), int(740 + 118 * math.sin(a)), 5, (70, 60, 60))
line(241, 740, 241, 648, 8, (50, 45, 45))    # hands at 7:00
line(241, 740, 320, 740, 8, (50, 45, 45))
circle(241, 740, 13, RED)
circle(196, 706, 11, (50, 45, 45))           # exhausted eyes looking up at cat
circle(286, 706, 11, (50, 45, 45))
circle(200, 702, 4, (255, 255, 255))
circle(290, 702, 4, (255, 255, 255))
ring(241, 800, 30, 6, (50, 45, 45), 200, 340)  # open shouting mouth
ellipse(241, 812, 26, 16, (120, 40, 40))
line(370, 760, 452, 712, 13, RED)            # arm holding megaphone
tri((452, 652), (452, 752), (556, 792), (255, 190, 50))  # megaphone cone
tri((452, 652), (452, 752), (556, 612), (255, 190, 50))
ellipse(556, 702, 20, 90, (230, 150, 30))
for r in (46, 82, 118):                      # sound arcs toward cat
    ring(576, 702, r, 7, (230, 90, 60), -55, 55)
for r in (60, 100):                          # bell ring arcs
    ring(120, 545, r, 6, (230, 90, 60), 120, 250)
    ring(362, 545, r, 6, (230, 90, 60), 290, 60)
ellipse(150, 700, 16, 26, (140, 200, 240))   # sweat drops
ellipse(345, 690, 14, 22, (140, 200, 240))


def png_bytes():
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path):
            os.remove(path)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as fh:
        fh.write(png_bytes())
    os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
