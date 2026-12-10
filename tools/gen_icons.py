#!/usr/bin/env python3
"""Erzeugt App-Icons und iOS-Startbilder (Fuchs, Pinguin, Kueken, Frosch)."""
import math, os, sys
import cairocffi as cairo

OUT = sys.argv[1] if len(sys.argv) > 1 else "public"
os.makedirs(OUT, exist_ok=True)

COL = ["#ff5a5f", "#3ea6ff", "#ffc83d", "#4cd964"]
DK = "#10142a"


def rgb(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def circle(c, x, y, r, col):
    c.set_source_rgba(*rgb(col) if isinstance(col, str) else col)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def ellipse(c, x, y, rx, ry, col):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.set_source_rgba(*rgb(col) if isinstance(col, str) else col)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.fill()
    c.restore()


def tri(c, pts, col):
    c.set_source_rgba(*rgb(col))
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.fill()


def animal(c, i, x, y, r):
    """Gleiche Figuren wie im Spiel, auf Basis-Radius 50."""
    c.save()
    c.translate(x, y)
    s = r / 50.0
    c.scale(s, s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    col = COL[i]
    if i == 0:
        for sg in (-1, 1):
            tri(c, [(sg * 12, -36), (sg * 46, -54), (sg * 42, -10)], col)
            tri(c, [(sg * 22, -34), (sg * 40, -45), (sg * 38, -22)], DK)
    if i == 3:
        for sg in (-1, 1):
            circle(c, sg * 28, -34, 18, col)
    if i == 2:
        c.set_source_rgba(*rgb(col))
        c.set_line_width(9)
        c.move_to(-2, -44)
        c.curve_to(-4, -56, -6, -60, -16, -62)
        c.move_to(2, -44)
        c.curve_to(6, -56, 10, -62, 20, -58)
        c.stroke()
    circle(c, 0, 0, 50, col)
    c.set_source_rgba(0, 0, 0, 0.3)
    c.set_line_width(5)
    c.arc(0, 0, 50, 0, 2 * math.pi)
    c.stroke()
    if i == 0:
        ellipse(c, 0, 22, 32, 24, "#ffffff")
    if i == 1:
        ellipse(c, 0, 10, 34, 38, "#ffffff")
    ex, ey, er = (28, -34, 11) if i == 3 else ((16, -6, 10) if i == 1 else (18, -10, 10))
    for sg in (-1, 1):
        if i != 1:
            circle(c, sg * ex, ey, er, "#ffffff")
        circle(c, sg * ex + 2, ey + 1, 6 if i == 3 else 5.5, DK)
    if i == 0:
        ellipse(c, 0, 9, 8, 6, DK)
    if i in (1, 2):
        tri(c, [(-11, 10), (11, 10), (0, 26)], "#ff9f1c")
    if i == 2:
        for sg in (-1, 1):
            circle(c, sg * 34, 14, 8, (1, 0.47, 0.47, 0.55))
    if i == 3:
        c.set_source_rgba(*rgb(DK))
        c.set_line_width(5)
        c.arc(0, 4, 26, 0.25, math.pi - 0.25)
        c.stroke()
    c.restore()


def background(c, w, h):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgba(0, *rgb("#0b0e1a"))
    g.add_color_stop_rgba(1, *rgb("#1b2347"))
    c.set_source(g)
    c.paint()
    for (px, py, col) in ((0.1, -0.05, "#3ea6ff"), (1.0, 0.05, "#ff5a5f"), (0.5, 1.1, "#ffc83d")):
        rg = cairo.RadialGradient(w * px, h * py, 0, w * px, h * py, max(w, h) * 0.55)
        rg.add_color_stop_rgba(0, *rgb(col, 0.22))
        rg.add_color_stop_rgba(1, *rgb(col, 0.0))
        c.set_source(rg)
        c.paint()


def logo(c, cx, cy, size):
    """2x2 Tierkoepfe, Gesamtbreite = size."""
    r = size * 0.205
    d = size * 0.26
    pos = [(-d, -d), (d, -d), (-d, d), (d, d)]
    for i, (dx, dy) in enumerate(pos):
        animal(c, i, cx + dx, cy + dy + r * 0.12, r)


def save(name, w, h, logo_frac):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(surf)
    background(c, w, h)
    logo(c, w / 2, h / 2, min(w, h) * logo_frac)
    surf.write_to_png(os.path.join(OUT, name))


# App-Icons: Motiv bleibt in der sicheren Zone (maskable-tauglich)
save("icon-512.png", 512, 512, 0.62)
save("icon-192.png", 192, 192, 0.62)
save("apple-touch-icon.png", 180, 180, 0.62)
save("favicon-32.png", 32, 32, 0.7)

# iOS-Startbilder (Hoch- und Querformat)
devices = [
    (430, 932, 3), (393, 852, 3), (428, 926, 3), (390, 844, 3),
    (375, 812, 3), (414, 896, 3), (414, 896, 2), (375, 667, 2), (414, 736, 3),
]
lines = []
for (w, h, r) in devices:
    pw, ph = w * r, h * r
    for orient in ("portrait", "landscape"):
        W, H = (pw, ph) if orient == "portrait" else (ph, pw)
        name = f"splash-{W}x{H}.png"
        save(name, W, H, 0.34 if orient == "portrait" else 0.22)
        dw, dh = (w, h) if orient == "portrait" else (h, w)
        lines.append(
            f'<link rel="apple-touch-startup-image" media="(device-width:{w}px) and (device-height:{h}px) '
            f'and (-webkit-device-pixel-ratio:{r}) and (orientation:{orient})" href="{name}">'
        )
with open(os.path.join(OUT, "splash-links.html"), "w") as f:
    f.write("\n".join(lines))
print("ok", len(lines), "startbilder")
