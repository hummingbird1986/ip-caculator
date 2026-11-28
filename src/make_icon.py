"""Generate a 38x38 HP Prime app icon (icon.png) for IP Caculator. Pure Python."""
import math, struct, sys, zlib

W = H = 38
SS = 6  # supersampling per axis

def rrect(x, y, x0, y0, x1, y1, r):
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r and x0 <= x <= x1 and y0 <= y <= y1

def circle(x, y, cx, cy, r):
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r

def seg(x, y, ax, ay, bx, by, w):
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    px, py = ax + t * dx, ay + t * dy
    return (x - px) ** 2 + (y - py) ** 2 <= (w / 2) ** 2

OX = 1.0  # horizontal shift for the letters
def letter_I(x, y):
    return 9 + OX <= x <= 13 + OX and 4.5 <= y <= 18

def letter_P(x, y):
    x -= OX
    stem = 16 <= x <= 20 and 4.5 <= y <= 18
    cy, ro, ri = 9.5, 5.0, 1.6
    outer = (16 <= x <= 22.5 and cy - ro <= y <= cy + ro) or (x >= 22.5 and circle(x, y, 22.5, cy, ro))
    inner = (20 <= x <= 22.5 and cy - ri <= y <= cy + ri) or (x >= 22.5 and circle(x, y, 22.5, cy, ri))
    return stem or (outer and not inner)

NODES = [(9.5, 29.5), (19, 29.5), (28.5, 29.5)]

def color_at(x, y):
    """Return RGBA (floats 0-255) of a sub-sample point, or None if transparent."""
    if not rrect(x, y, 0.5, 0.5, 37.5, 37.5, 7.5):
        return None
    t = y / H
    bg = (30 + (10 - 30) * t, 120 + (70 - 120) * t, 220 + (160 - 220) * t)
    # letters
    if letter_I(x, y) or letter_P(x, y):
        return (255, 255, 255)
    # network: bus line + drop to each node
    green = (110, 235, 140)
    for i, (nx, ny) in enumerate(NODES):
        if circle(x, y, nx, ny, 3.6):
            if circle(x, y, nx, ny, 2.2):
                return green if i < 2 else (255, 200, 90)
            return (255, 255, 255)
    if seg(x, y, 9.5, 23.5, 28.5, 23.5, 1.6) or any(seg(x, y, nx, 23.5, nx, ny, 1.6) for nx, ny in NODES):
        return (255, 255, 255)
    return bg

def render():
    px = []
    for j in range(H):
        row = []
        for i in range(W):
            r = g = b = a = 0.0
            for sj in range(SS):
                for si in range(SS):
                    c = color_at(i + (si + 0.5) / SS, j + (sj + 0.5) / SS)
                    if c:
                        r += c[0]; g += c[1]; b += c[2]; a += 1
            n = SS * SS
            if a:
                row.append((round(r / a), round(g / a), round(b / a), round(255 * a / n)))
            else:
                row.append((0, 0, 0, 0))
        px.append(row)
    return px

def write_png(path, px, scale=1):
    h, w = len(px) * scale, len(px[0]) * scale
    raw = b"".join(
        b"\x00" + b"".join(bytes(px[y // scale][x // scale]) for x in range(w)) for y in range(h)
    )
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(raw, 9)))
        f.write(chunk(b"IEND", b""))

if __name__ == "__main__":
    px = render()
    write_png(sys.argv[1], px)
    if len(sys.argv) > 2:
        write_png(sys.argv[2], px, scale=8)
