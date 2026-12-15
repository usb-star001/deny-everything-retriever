#!/usr/bin/env python3
"""Deny Everything: a golden retriever denies the exploded sofa cushion.

Draws one square editorial cartoon with a tiny pure-stdlib rasterizer and
writes it as a PNG. No network, no randomness without a fixed seed, so two
runs produce identical bytes.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2  # supersampling factor, downsampled for anti-aliasing
W = SIZE * SS
H = SIZE * SS

# Palette: limited and punchy, editorial-cartoon style.
OUT = (59, 47, 47)        # warm near-black outline
WALL = (246, 231, 200)    # cream wall
FLOOR = (217, 154, 91)    # warm floor
FLOOR_LINE = (190, 128, 70)
RUG = (200, 85, 61)
RUG_EDGE = (168, 64, 45)
TEAL = (42, 157, 143)
TEAL_LIGHT = (59, 179, 162)
TEAL_DARK = (35, 130, 118)
CORAL = (231, 111, 81)
CORAL_LIGHT = (244, 141, 110)
CORAL_DARK = (122, 46, 31)
GOLD = (233, 161, 59)     # golden retriever coat
GOLD_LIGHT = (247, 208, 138)
GOLD_DARK = (196, 123, 40)
CREAM = (255, 243, 214)
FLUFF = (255, 255, 255)
FLUFF_SHADE = (232, 228, 218)
NOSE = (59, 47, 47)
COLLAR = (214, 69, 69)
TAG = (244, 197, 66)
FRAME = (122, 79, 44)
SKY = (168, 216, 234)

canvas = [bytearray(W * 3) for _ in range(H)]


def _span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    row = canvas[y]
    px = bytes(color)
    row[x0 * 3:(x1 + 1) * 3] = px * (x1 - x0 + 1)


def fill_rect(x, y, w, h, color):
    x0, y0 = int(x * SS), int(y * SS)
    x1, y1 = int((x + w) * SS) - 1, int((y + h) * SS) - 1
    for yy in range(y0, y1 + 1):
        _span(yy, x0, x1, color)


def fill_circle(cx, cy, r, color):
    fill_ellipse(cx, cy, r, r, color)


def fill_ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry)
    for yy in range(y0, y1 + 1):
        t = (yy - cy) / ry
        if t < -1.0 or t > 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        _span(yy, int(cx - dx), int(cx + dx), color)


def ellipse_points(cx, cy, rx, ry, rot_deg=0.0, n=40):
    rot = math.radians(rot_deg)
    pts = []
    for i in range(n):
        a = 2.0 * math.pi * i / n
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + ex * math.cos(rot) - ey * math.sin(rot),
                    cy + ex * math.sin(rot) + ey * math.cos(rot)))
    return pts


def fill_polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(pts)
    for yy in range(y0, y1 + 1):
        yc = yy + 0.5
        nodes = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                nodes.append(x1 + (yc - y1p) * (x2 - x1) / (y2p - y1p))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, int(nodes[i]), int(nodes[i + 1]), color)


def stroke_segment(p1, p2, width, color):
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length == 0:
        fill_circle(x1, y1, width / 2.0, color)
        return
    nx, ny = -dy / length * width / 2.0, dx / length * width / 2.0
    fill_polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                  (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    fill_circle(x1, y1, width / 2.0, color)
    fill_circle(x2, y2, width / 2.0, color)


def stroke_polyline(points, width, color, closed=False):
    seq = list(points)
    if closed and seq:
        seq = seq + [seq[0]]
    for i in range(len(seq) - 1):
        stroke_segment(seq[i], seq[i + 1], width, color)


def rounded_rect_points(x, y, w, h, r, n=8):
    pts = []
    corners = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
               (x + r, y + h - r, 90), (x + r, y + r, 180)]
    for cx, cy, start in corners:
        for i in range(n + 1):
            a = math.radians(start + 90.0 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def fill_rounded_rect(x, y, w, h, r, color):
    fill_polygon(rounded_rect_points(x, y, w, h, r), color)


def outlined_rounded_rect(x, y, w, h, r, color, ow=6):
    fill_rounded_rect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, OUT)
    fill_rounded_rect(x, y, w, h, r, color)


def outlined_ellipse(cx, cy, rx, ry, color, ow=6, rot=0.0):
    if rot == 0.0:
        fill_ellipse(cx, cy, rx + ow, ry + ow, OUT)
        fill_ellipse(cx, cy, rx, ry, color)
    else:
        fill_polygon(ellipse_points(cx, cy, rx + ow, ry + ow, rot), OUT)
        fill_polygon(ellipse_points(cx, cy, rx, ry, rot), color)


def outlined_polygon(points, color, ow=6):
    fill_polygon(points, color)
    stroke_polyline(points, ow, OUT, closed=True)


def puff(cx, cy, r):
    """One cloud of cushion stuffing: shaded rim, white lobes."""
    lobes = [(0, 0, 1.0), (-0.55, 0.18, 0.62), (0.55, 0.18, 0.62),
             (-0.28, -0.3, 0.55), (0.3, -0.32, 0.58), (0, 0.32, 0.6)]
    for ox, oy, s in lobes:
        fill_circle(cx + ox * r, cy + oy * r + 3, r * s + 3, FLUFF_SHADE)
    for ox, oy, s in lobes:
        fill_circle(cx + ox * r, cy + oy * r, r * s, FLUFF)


def rot_rect(cx, cy, w, h, deg):
    rot = math.radians(deg)
    pts = []
    for dx, dy in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        pts.append((cx + dx * math.cos(rot) - dy * math.sin(rot),
                    cy + dx * math.sin(rot) + dy * math.cos(rot)))
    return pts


def draw_room():
    fill_rect(0, 0, SIZE, SIZE, WALL)
    fill_rect(0, 720, SIZE, SIZE - 720, FLOOR)
    for i in range(5):
        fill_rect(0, 720 + i * 62, SIZE, 4, FLOOR_LINE)
    # Rug under the sofa front.
    outlined_ellipse(512, 892, 392, 92, RUG, ow=5)
    fill_ellipse(512, 892, 330, 66, RUG_EDGE)
    fill_ellipse(512, 892, 330, 66, RUG)
    # Crooked picture frame: the blast knocked it askew.
    frame = rot_rect(178, 168, 168, 124, -9)
    outlined_polygon(frame, FRAME, ow=7)
    inner = rot_rect(178, 168, 140, 96, -9)
    fill_polygon(inner, SKY)
    stroke_polyline(inner, 4, OUT, closed=True)
    fill_circle(150, 150, 16, TAG)
    hill = [(120, 205), (175, 168), (225, 200), (240, 215), (125, 218)]
    fill_polygon(hill, TEAL)


def draw_sofa():
    # Legs first, then back, cushions, arms and seat base.
    fill_rect(178, 752, 26, 46, OUT)
    fill_rect(820, 752, 26, 46, OUT)
    outlined_rounded_rect(140, 302, 744, 300, 42, TEAL, ow=7)
    outlined_rounded_rect(176, 332, 292, 224, 30, TEAL_LIGHT, ow=6)
    outlined_rounded_rect(556, 332, 292, 224, 30, TEAL_LIGHT, ow=6)
    # Back-cushion buttons and seams, visible either side of the dog.
    for bx, by in [(250, 420), (790, 420), (250, 500), (790, 500)]:
        fill_circle(bx, by, 7, TEAL_DARK)
    stroke_polyline([(196, 444), (448, 444)], 4, TEAL_DARK)
    stroke_polyline([(576, 444), (828, 444)], 4, TEAL_DARK)
    # Seat base.
    outlined_rounded_rect(196, 596, 632, 168, 26, TEAL_DARK, ow=7)
    # Intact side seat cushions.
    outlined_rounded_rect(214, 566, 188, 96, 22, TEAL_LIGHT, ow=6)
    outlined_rounded_rect(622, 566, 188, 96, 22, TEAL_LIGHT, ow=6)
    # Arms with rolled tops.
    outlined_rounded_rect(104, 476, 128, 272, 30, TEAL, ow=7)
    outlined_rounded_rect(792, 476, 128, 272, 30, TEAL, ow=7)
    outlined_ellipse(168, 488, 62, 30, TEAL_LIGHT, ow=6)
    outlined_ellipse(856, 488, 62, 30, TEAL_LIGHT, ow=6)


def star_points(cx, cy, rx, ry, spikes, rot=0.0):
    pts = []
    for i, s in enumerate(spikes):
        a = 2.0 * math.pi * i / len(spikes) + rot
        pts.append((cx + rx * s * math.cos(a), cy + ry * s * math.sin(a)))
    return pts


def draw_exploded_cushion():
    # Explosion glow behind the dog: pale burst rays, still radiating.
    burst = star_points(512, 596, 316, 158,
                        [1.0, 0.62, 0.95, 0.58, 1.05, 0.6, 0.9, 0.55,
                         1.0, 0.6, 0.92, 0.58, 1.02, 0.62, 0.9, 0.56])
    fill_polygon(burst, (250, 214, 165))
    # The victim: centre seat cushion, wider than the dog, burst open.
    outlined_rounded_rect(310, 536, 404, 180, 26, CORAL, ow=7)
    # Torn holes low on each side, clear of where the dog will sit.
    for cx in (356, 668):
        hole = star_points(cx, 652, 50, 36,
                           [1.0, 0.55, 0.92, 0.5, 1.05, 0.6, 0.9, 0.52, 0.98, 0.56])
        fill_polygon(hole, CORAL_DARK)
    # Fabric flaps peeled back, sticking out past the dog's silhouette.
    flaps = [
        [(352, 572), (282, 514), (390, 544)],
        [(672, 572), (742, 514), (634, 544)],
        [(362, 686), (292, 730), (420, 700)],
        [(662, 686), (732, 730), (604, 700)],
        [(470, 552), (444, 500), (508, 536)],
        [(554, 552), (580, 500), (516, 536)],
    ]
    for flap in flaps:
        outlined_polygon(flap, CORAL_LIGHT, ow=5)
    # Torn seams: ripped white stitching along both cushion edges.
    seam_l = [(330, 566), (352, 582), (374, 566), (396, 582), (418, 566)]
    seam_r = [(606, 566), (628, 582), (650, 566), (672, 582), (694, 566)]
    stroke_polyline(seam_l, 5, CREAM)
    stroke_polyline(seam_r, 5, CREAM)
    # Cushion front face below the seat line, seam ripped open.
    outlined_rounded_rect(344, 684, 336, 40, 14, CORAL, ow=6)
    front_seam = [(372, 704), (396, 718), (420, 704), (444, 718), (468, 704),
                  (492, 718), (516, 704), (540, 718), (564, 704), (588, 718),
                  (612, 704), (636, 718), (656, 704)]
    stroke_polyline(front_seam, 5, CREAM)


def draw_fluff_field():
    # Stuffing everywhere: piles, drifts and mid-air puffs.
    piles = [
        (264, 630, 38), (760, 630, 38),          # seat piles either side
        (168, 470, 30), (856, 470, 30),          # on the arm tops
        (250, 800, 52), (774, 800, 52),          # floor piles
        (512, 848, 58),                          # drift in front
        (120, 620, 34), (904, 620, 34),          # spilling off the sides
        (330, 430, 26), (694, 430, 26),          # mid-air, still settling
        (250, 300, 20), (774, 300, 20),          # high floaters
        (420, 250, 16), (604, 250, 16),
        (512, 180, 18),                          # one puff at the top
    ]
    for cx, cy, r in piles:
        puff(cx, cy, r)
    # Small stray bits trailing the blast.
    bits = [(210, 520, 10), (814, 520, 10), (360, 760, 12), (664, 760, 12),
            (180, 720, 9), (844, 720, 9), (300, 180, 8), (724, 180, 8)]
    for cx, cy, r in bits:
        puff(cx, cy, r)


def draw_dog():
    # Tail sweeping along the seat to the viewer's right, tip up, wagging.
    stroke_polyline([(626, 652), (700, 648), (748, 612), (758, 562)], 36, OUT)
    stroke_polyline([(626, 652), (700, 648), (748, 612), (758, 562)], 24, GOLD_DARK)
    fill_circle(758, 562, 19, GOLD_DARK)
    fill_circle(766, 548, 11, CREAM)
    stroke_polyline([(776, 560), (792, 592)], 6, OUT)
    stroke_polyline([(788, 540), (808, 566)], 6, OUT)
    # Haunches: sitting squarely in the wreckage.
    outlined_ellipse(430, 646, 88, 66, GOLD, ow=7)
    outlined_ellipse(594, 646, 88, 66, GOLD, ow=7)
    # Hind paws splayed wide at the base.
    outlined_ellipse(378, 702, 54, 24, GOLD_LIGHT, ow=6)
    outlined_ellipse(646, 702, 54, 24, GOLD_LIGHT, ow=6)
    stroke_polyline([(378, 690), (378, 708)], 5, OUT)
    stroke_polyline([(646, 690), (646, 708)], 5, OUT)
    # Body and cream chest.
    outlined_ellipse(512, 516, 152, 158, GOLD, ow=7)
    fill_ellipse(512, 562, 88, 112, CREAM)
    # Standing front leg (viewer's left), paw planted forward in fluff.
    outlined_rounded_rect(422, 590, 44, 108, 20, GOLD, ow=6)
    outlined_ellipse(444, 710, 38, 20, GOLD_LIGHT, ow=6)
    stroke_polyline([(444, 700), (444, 716)], 5, OUT)
    # Retriever feathering: soft ticks along the chest's lower edge.
    for fx in (478, 500, 522, 544):
        stroke_polyline([(fx, 618), (fx + 5, 634)], 4, (240, 205, 150))
    # Raised front leg (viewer's right): the classic "wasn't me" paw.
    stroke_polyline([(580, 560), (636, 586), (652, 536)], 44, OUT)
    stroke_polyline([(580, 560), (636, 586), (652, 536)], 32, GOLD)
    outlined_ellipse(654, 512, 34, 40, GOLD_LIGHT, ow=6)
    # Paw pads facing the viewer.
    fill_ellipse(654, 522, 15, 12, CORAL)
    fill_circle(636, 498, 6, CORAL)
    fill_circle(654, 492, 6, CORAL)
    fill_circle(672, 498, 6, CORAL)
    # Ears, floppy and unbothered; the head tilts a touch, chin up.
    outlined_ellipse(384, 362, 48, 98, GOLD_DARK, ow=7, rot=14)
    outlined_ellipse(640, 374, 48, 98, GOLD_DARK, ow=7, rot=-14)
    # Head, chin up, tilted toward the raised paw.
    outlined_ellipse(512, 348, 142, 126, GOLD, ow=7, rot=-4)
    fill_ellipse(438, 388, 44, 36, GOLD_LIGHT)
    fill_ellipse(582, 396, 44, 36, GOLD_LIGHT)
    # Muzzle, nose and the smirk of total innocence.
    fill_ellipse(510, 406, 78, 56, GOLD_LIGHT)
    outlined_ellipse(510, 382, 30, 21, NOSE, ow=4)
    fill_circle(500, 375, 6, FLUFF)
    for wx, wy in [(472, 404), (482, 414), (470, 416),
                   (548, 408), (538, 418), (550, 420)]:
        fill_circle(wx, wy, 2, GOLD_DARK)
    stroke_polyline([(510, 403), (510, 418)], 6, OUT)
    # One-sided smirk: the corner lifts, nothing to see here.
    stroke_polyline([(510, 418), (532, 428), (562, 421)], 7, OUT)
    stroke_polyline([(510, 418), (498, 424)], 6, OUT)
    stroke_polyline([(568, 413), (576, 405)], 5, OUT)
    # Eyes: open, pupils slid sideways in a guilty-but-calm glance.
    for ex, ey in [(454, 330), (566, 338)]:
        outlined_ellipse(ex, ey, 20, 23, FLUFF, ow=5)
        fill_circle(ex - 8, ey + 2, 10, NOSE)
        fill_circle(ex - 11, ey - 2, 3, FLUFF)
        # Heavy upper lid line: smug, not sleepy.
        stroke_polyline([(ex - 20, ey - 8), (ex - 4, ey - 16), (ex + 14, ey - 14),
                         (ex + 20, ey - 6)], 6, OUT)
        # Brows raised high and flat: pure innocence.
        stroke_polyline([(ex - 26, ey - 46), (ex - 2, ey - 55),
                         (ex + 24, ey - 48)], 7, GOLD_DARK)
    # Collar and tag.
    collar = [(446, 452), (480, 470), (512, 476), (544, 470), (578, 452)]
    stroke_polyline(collar, 16, OUT)
    stroke_polyline(collar, 9, COLLAR)
    outlined_ellipse(512, 488, 15, 15, TAG, ow=4)
    # Fluff evidence worn with pride: tuft on the head, bit on the ear,
    # and a wad stuck to the raised paw.
    puff(466, 238, 26)
    puff(648, 300, 16)
    puff(684, 494, 11)
    puff(512, 664, 24)


def draw_evidence():
    # Stuffing still erupting around the dog, over the cushion tears,
    # leaving the dark burst holes peeking out behind it.
    puff(336, 644, 24)
    puff(688, 644, 24)
    puff(398, 718, 17)
    puff(626, 718, 17)
    puff(512, 722, 18)
    # Fluff jets streaking out of the blast.
    for p1, p2 in [((330, 560), (296, 536)), ((694, 560), (728, 536)),
                   ((322, 700), (288, 716)), ((702, 700), (736, 716))]:
        stroke_polyline([p1, p2], 6, FLUFF)
    # A torn scrap of cushion fabric on the floor: exhibit A, frayed edges.
    scrap = [(698, 818), (724, 796), (742, 812), (764, 792), (780, 814),
             (800, 806), (792, 838), (762, 850), (738, 838), (712, 848)]
    outlined_polygon(scrap, CORAL, ow=6)
    stroke_polyline([(720, 822), (740, 810), (760, 824), (780, 812)], 4, CREAM)
    puff(748, 820, 13)
    # Stuffing trail from sofa to scrap.
    puff(668, 780, 13)
    puff(640, 736, 11)
    # Blast accent ticks around the burst cushion.
    for p1, p2 in [((352, 540), (330, 516)), ((672, 540), (694, 516)),
                   ((352, 700), (328, 718)), ((672, 700), (696, 718))]:
        stroke_polyline([p1, p2], 7, OUT)


def draw_scene():
    draw_room()
    draw_sofa()
    draw_exploded_cushion()
    draw_fluff_field()
    draw_dog()
    draw_evidence()


def downsample():
    rows = []
    for y in range(SIZE):
        row = bytearray(SIZE * 3)
        r0 = canvas[2 * y]
        r1 = canvas[2 * y + 1]
        for x in range(SIZE):
            i = x * 6
            o = x * 3
            row[o] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3] + 2) // 4
            row[o + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4] + 2) // 4
            row[o + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5] + 2) // 4
        rows.append(bytes(row))
    return rows


def png_bytes(rows):
    raw = b"".join(b"\x00" + r for r in rows)
    comp = zlib.compress(raw, 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    draw_scene()
    data = png_bytes(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        out_dir = os.getcwd()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
