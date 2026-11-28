# ipcalc.py - IP Caculator: multi-IP subnet calculator for the HP Prime Python app
# Started from main.py:  from ipcalc import main; main()
# Main screen menu:  [+] [Edit] [Del] [Info] [Calc] [Quit]
# Keys: + add, Enter info, Del delete, Up/Down select, Esc quit

import hpprime as h

FULL = 0xFFFFFFFF
ROWS = 11          # IP rows visible on the main screen
LINES = 12         # text lines visible on a result screen

# ---------- IP logic ----------

def octets(n):
    return [str((n >> 24) & 255), str((n >> 16) & 255), str((n >> 8) & 255), str(n & 255)]

def i2s(n):
    return ".".join(octets(n))

def i2l(n):
    return "{" + ",".join(octets(n)) + "}"

def parse_ip(s):
    s = s.strip().strip("{}").replace(",", ".")
    parts = s.split(".")
    if len(parts) != 4:
        return None
    n = 0
    for p in parts:
        p = p.strip()
        if not p.isdigit() or int(p) > 255:
            return None
        n = (n << 8) | int(p)
    return n

def p2mask(p):
    return (FULL << (32 - p)) & FULL

def parse_mask(s):
    """'24', '/24' or '255.255.255.0' -> prefix length, or None."""
    s = s.strip().lstrip("/")
    if s.isdigit():
        p = int(s)
        return p if p <= 32 else None
    n = parse_ip(s)
    if n is None:
        return None
    inv = ~n & FULL
    if inv & (inv + 1):          # mask bits not contiguous
        return None
    return bin(n).count("1")

def network(e):
    ip, p = e
    return ip & p2mask(p)

def details(e):
    ip, p = e
    mask = p2mask(p)
    wild = ~mask & FULL
    net = ip & mask
    bc = net | wild
    if p >= 31:                  # /31 point-to-point, /32 single host
        hmin, hmax, hosts = net, bc, pow(2, 32 - p)
    else:
        hmin, hmax, hosts = net + 1, bc - 1, pow(2, 32 - p) - 2
    return ip, mask, p, wild, net, hmin, hmax, bc, hosts

def groups(ents):
    """Group entry indexes by (network, prefix), keeping first-seen order."""
    keys, members = [], {}
    for k, e in enumerate(ents):
        key = (network(e), e[1])
        if key not in members:
            keys.append(key)
            members[key] = []
        members[key].append(k)
    return [(key, members[key]) for key in keys]

def group_lines(ents):
    gs = groups(ents)
    shared = [g for g in gs if len(g[1]) >= 2]
    alone = [g for g in gs if len(g[1]) == 1]
    lines = ["%d IPs in %d subnet(s)" % (len(ents), len(gs))]
    if not shared:
        lines.append("No two IPs are in the same subnet.")
    for (net, p), ks in shared:
        lines.append("")
        lines.append("*%s/%d   (%d IPs)" % (i2s(net), p, len(ks)))
        for k in ks:
            lines.append("    #%d   %s" % (k + 1, i2s(ents[k][0])))
    if alone:
        lines.append("")
        lines.append("*Alone in their subnet:")
        for (net, p), ks in alone:
            k = ks[0]
            lines.append("    #%d   %s/%d  → %s" % (k + 1, i2s(ents[k][0]), p, i2s(net)))
    return lines

# ---------- screen helpers (PPL drawing through hpprime.eval) ----------

def rgb(r, g, b):
    return "RGB(%d,%d,%d)" % (r, g, b)

WHITE = rgb(255, 255, 255)
BLACK = rgb(0, 0, 0)
GRAY = rgb(110, 110, 110)
BLUE = rgb(0, 70, 140)
SELBG = rgb(200, 225, 255)
ACCENT = rgb(0, 90, 200)

def q(s):
    return '"' + str(s).replace('"', "'") + '"'

def text(s, x, y, col=BLACK, font=2):
    h.eval("TEXTOUT_P(%s,G0,%d,%d,%d,%s)" % (q(s), x, y, font, col))

def box(x1, y1, x2, y2, col):
    h.eval("RECT_P(G0,%d,%d,%d,%d,%s,%s)" % (x1, y1, x2, y2, col, col))

def titlebar(t):
    h.fillrect(0, 0, 0, 320, 240, 0xFFFFFF, 0xFFFFFF)   # clear G0
    h.fillrect(0, 0, 0, 320, 18, 0x00468C, 0x00468C)
    text(t, 4, 3, WHITE)

def menu(*items):
    h.eval("DRAWMENU(%s)" % ",".join([q(i) for i in items]))

def msgbox(s, okcancel=False):
    return h.eval("MSGBOX(%s%s)" % (q(s), ",1" if okcancel else ""))

def touch():
    """First finger [x, y, ...] or None. eval('mouse') gives [f1, f2]."""
    m = h.eval("mouse")
    if m and len(m) > 0 and m[0] and len(m[0]) >= 2:
        return m[0]
    return None

def get_event():
    """Wait for a key or a tap. Returns ('key', code) or ('tap', x, y)."""
    while touch():                   # wait until the screen is released
        h.eval("wait(0.05)")
    while h.eval("getkey") >= 0:     # drop queued keys
        pass
    while True:
        k = h.eval("getkey")
        if k >= 0:
            return ("key", int(k))
        f = touch()
        if f:
            x, y = int(f[0]), int(f[1])
            while touch():           # act on release, so one tap = one action
                h.eval("wait(0.05)")
            return ("tap", x, y)
        h.eval("wait(0.1)")

def menu_button(ev):
    """Menu button 1-6 for a tap on the menu bar, else 0."""
    if ev and ev[0] == "tap" and ev[2] >= 220:
        return min(6, ev[1] // 53 + 1)
    return 0

KEY_UP, KEY_DOWN, KEY_ESC, KEY_ENTER, KEY_DEL, KEY_PLUS = 2, 12, 4, 30, 19, 50

def show_lines(title, lines):
    """Scrollable text screen. Items: str, or (label, value). '*' prefix = highlight."""
    top = 0
    n = len(lines)
    while True:
        titlebar(title)
        for i, s in enumerate(lines[top:top + LINES]):
            y = 22 + i * 16
            if isinstance(s, tuple):
                text(s[0], 4, y, GRAY)
                text(s[1], 100, y)          # wide enough for "Usable hosts"
            elif s.startswith("*"):
                text(s[1:], 4, y, ACCENT)
            else:
                text(s, 4, y)
        if top > 0:
            text("▲", 306, 22, GRAY)
        if top + LINES < n:
            text("▼", 306, 198, GRAY)
        menu("", "", "", "", "", "Back")
        ev = get_event()
        if menu_button(ev) == 6:
            return
        if ev and ev[0] == "key":
            if ev[1] in (KEY_ESC, KEY_ENTER):
                return
            if ev[1] == KEY_UP and top > 0:
                top -= 1
            if ev[1] == KEY_DOWN and top + LINES < n:
                top += 1

def draw_main(ents, sel, top):
    titlebar("IP Calculator")
    text("%d IP(s)" % len(ents), 260, 3, WHITE)
    text("#", 4, 20, GRAY, 1)
    text("IP / prefix", 30, 20, GRAY, 1)
    text("Network", 190, 20, GRAY, 1)
    if not ents:
        text("No IPs yet. Tap + to add one.", 30, 100, GRAY)
    for i in range(ROWS):
        k = top + i
        if k >= len(ents):
            break
        y = 36 + i * 16
        if k == sel:
            box(0, y - 1, 319, y + 14, SELBG)
        ip, p = ents[k]
        text(str(k + 1), 4, y)
        text("%s/%d" % (i2s(ip), p), 30, y)
        text(i2s(network(ents[k])), 190, y, GRAY)
    if top > 0:
        text("▲", 306, 20, GRAY, 1)
    if top + ROWS < len(ents):
        text("▼", 306, 208, GRAY, 1)
    menu("+", "Edit", "Del", "Info", "Calc", "Quit")

# ---------- input ----------

def ask(title, ip_def=None, p_def=None):
    """Ask for IP and mask in the terminal. Empty input keeps the default
    shown in [brackets]; empty input with no default cancels."""
    h.eval("PRINT()")
    print(title)
    print("Mask: 255.255.255.0 or 24")
    print("Empty input = keep [default] / cancel")
    try:
        while True:
            s = input("IP%s: " % (" [%s]" % i2s(ip_def) if ip_def is not None else ""))
            # the Prime does not echo input; print what will be used
            print(s.strip() or (i2s(ip_def) if ip_def is not None else ""))
            if not s.strip():
                if ip_def is None:
                    return None
                ip = ip_def
            else:
                ip = parse_ip(s)
            if ip is not None:
                break
            print("Invalid IP, e.g. 192.168.1.10")
        while True:
            s = input("Mask%s: " % (" [/%d]" % p_def if p_def is not None else ""))
            print(s.strip() or ("/%d" % p_def if p_def is not None else ""))
            if not s.strip():
                if p_def is None:
                    return None
                p = p_def
            else:
                p = parse_mask(s)
            if p is not None:
                return (ip, p)
            print("Invalid mask, e.g. 255.255.255.0 or 24")
    except KeyboardInterrupt:
        return None

def info(e):
    ip, mask, p, wild, net, hmin, hmax, bc, hosts = details(e)
    h.eval("L0:={%s,%s,%d,%s,%s,%s,%s,%s,%d}" % (
        i2l(ip), i2l(mask), p, i2l(wild), i2l(net), i2l(hmin), i2l(hmax), i2l(bc), hosts))
    show_lines("IP Details", [
        ("Address", i2s(ip)),
        ("Netmask", "%s → %d" % (i2s(mask), p)),
        ("Wildcard", i2s(wild)),
        "",
        ("Network", "%s/%d" % (i2s(net), p)),
        ("First usable", i2s(hmin)),
        ("Last usable", i2s(hmax)),
        ("Broadcast", i2s(bc)),
        ("Usable hosts", str(hosts)),
        "",
        "*Saved to L0. After exit, type in Home:",
        "L0(5) Network  L0(8) Bcast  L0(9) Hosts",
    ])

# ---------- main ----------

def main():
    ents = []
    sel, top = 0, 0
    e = ask("Add IP #1")
    if e:
        ents.append(e)
    while True:
        n = len(ents)
        sel = max(0, min(sel, n - 1))
        if sel < top:
            top = sel
        if sel >= top + ROWS:
            top = sel - ROWS + 1
        draw_main(ents, sel, top)

        ev = get_event()
        b = menu_button(ev)
        if ev and ev[0] == "tap" and b == 0:
            y = ev[2]
            if 35 <= y < 35 + ROWS * 16:
                k = top + (y - 35) // 16
                if k < n:
                    sel = k
        elif ev and ev[0] == "key":
            key = ev[1]
            b = {KEY_PLUS: 1, KEY_DEL: 3, KEY_ENTER: 4, KEY_ESC: 6}.get(key, 0)
            if key == KEY_UP and sel > 0:
                sel -= 1
            if key == KEY_DOWN and sel < n - 1:
                sel += 1

        if b == 1:
            last = ents[-1] if ents else (None, None)
            e = ask("Add IP #%d" % (n + 1), None, last[1])
            if e:
                ents.append(e)
                sel = len(ents) - 1
        elif b == 2 and n:
            e = ask("Edit IP #%d" % (sel + 1), ents[sel][0], ents[sel][1])
            if e:
                ents[sel] = e
        elif b == 3 and n:
            if msgbox("Delete #%d  %s ?" % (sel + 1, i2s(ents[sel][0])), True):
                ents.pop(sel)
        elif b == 4 and n:
            info(ents[sel])
        elif b == 5 and n:
            show_lines("Same Subnet", group_lines(ents))
        elif b == 6:
            break
    h.eval("PRINT()")
