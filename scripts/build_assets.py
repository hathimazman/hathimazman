"""Generate the pixel-art SVGs used by the profile README.

Run:  python3 scripts/build_assets.py
Everything is drawn with <rect>/<path> pixels and SMIL animation, so the
images need no web fonts or external services and render inside GitHub's
image proxy.  Edit the text below and re-run to update the art.
"""
import os, random
from pixel_font import pixel_text, text_width

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

# Sweetie-16 palette
C = dict(ink="#1a1c2c", plum="#5d275d", red="#b13e53", orange="#ef7d57",
         gold="#ffcd75", lime="#a7f070", green="#38b764", teal="#257179",
         navy="#29366f", blue="#3b5dc9", sky="#41a6f6", cyan="#73eff7",
         white="#f4f4f4", fog="#94b0c2", slate="#566c86", dusk="#333c57",
         skin="#f2b98d", bg="#0d0e1a")

def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges" role="img">'
            f'<title>{title}</title>{body}</svg>\n')

def save(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)
    print("wrote", name)

# ---------- sprites -------------------------------------------------------
DOCTOR = [
    "...KKKKKK...",
    "..KHHHHHHK..",
    ".KHHHHHHHHK.",
    ".KHSSSSSSHK.",
    ".KSSESSESSK.",
    ".KSSSSSSSSK.",
    ".KSSSMMSSSK.",
    "..KSSSSSSK..",
    ".KWWKSSKWWK.",
    "KWGWWKKWWGWK",
    "KWGWWWWWWGWK",
    "KWWGWWWWGWWK",
    "KWWWGGGGWRWK",
    "KSWWWWGWWWSK",
    "KKWWWWOWWWKK",
    ".KWWWWWWWWK.",
    ".KBBBKKBBBK.",
    ".KBBK..KBBK.",
    ".KKKK..KKKK.",
]
DOCTOR_WALK = DOCTOR[:16] + [".KBBBKKBBBK.", "..KBBKKBBK..", "..KKKKKKKK.."]
SPRITE_COL = dict(K=C["ink"], H=C["dusk"], S=C["skin"], E=C["ink"], M=C["red"],
                  W=C["white"], G=C["slate"], R=C["red"], O=C["sky"], B=C["navy"])

HEART = [".KK.KK.", "KRRKRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."]
TROPHY = [
    "KKKKKKKKKK",
    "KGGGGGGGGK",
    "GKGGYGGGKG",
    "GKGYYYGGKG",
    ".KGGYGGGK.",
    "..KGGGGK..",
    "...KGGK...",
    "....KK....",
    "...KGGK...",
    "..KKKKKK..",
    "..KDDDDK..",
    "..KKKKKK..",
]
TROPHY_COL = dict(K=C["ink"], G=C["gold"], Y=C["white"], D=C["orange"])
STAR = ["..Y..", ".YYY.", "YYYYY", ".YYY.", "..Y.."]

def sprite(rows, x, y, px, cols, extra=""):
    by = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in cols:
                by.setdefault(cols[ch], []).append(f"M{x+c*px} {y+r*px}h{px}v{px}h-{px}z")
    return "".join(f'<path fill="{k}" d="{"".join(v)}" {extra}/>' for k, v in by.items())

def bob(inner, dy=-4, dur="1s"):
    return (f'<g>{inner}<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 {dy};0 0" dur="{dur}" calcMode="discrete" repeatCount="indefinite"/></g>')

def blink(inner, dur="1s", begin="0s"):
    return (f'<g>{inner}<animate attributeName="opacity" values="1;0" dur="{dur}" begin="{begin}" '
            f'calcMode="discrete" repeatCount="indefinite"/></g>')

def stars(w, h, n, seed, top=0):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = rnd.randrange(0, w // 4) * 4
        y = rnd.randrange(top // 4, h // 4) * 4
        s = rnd.choice([2, 2, 4])
        col = rnd.choice([C["white"], C["cyan"], C["gold"], C["fog"]])
        d = rnd.choice([1.6, 2.2, 3.0])
        b = rnd.random() * 3
        out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}">'
                   f'<animate attributeName="opacity" values="1;.15;1" dur="{d}s" begin="{b:.2f}s" '
                   f'calcMode="discrete" repeatCount="indefinite"/></rect>')
    return "".join(out)

def frame(w, h, border=C["sky"], fill=C["bg"], px=4):
    """Chunky pixel frame with notched corners."""
    return (f'<rect x="{px}" y="0" width="{w-2*px}" height="{h}" fill="{border}"/>'
            f'<rect x="0" y="{px}" width="{w}" height="{h-2*px}" fill="{border}"/>'
            f'<rect x="{px}" y="{px}" width="{w-2*px}" height="{h-2*px}" fill="{fill}"/>'
            f'<rect x="{2*px}" y="{2*px}" width="{w-4*px}" height="{px}" fill="#ffffff" opacity=".06"/>')

def ecg(x0, y0, width, px, color):
    beat = [0]*10 + [1, 1, 1] + [0]*3 + [-1, 9, 4, -3, -1] + [0]*4 + [1, 2, 2, 2, 1] + [0]*6
    cols = width // px
    hs = [beat[i % len(beat)] for i in range(cols)]
    d = []
    prev = 0
    for i, h in enumerate(hs):
        lo, hi = min(prev, h), max(prev, h)
        x = x0 + i*px
        d.append(f"M{x} {y0 - hi*px}h{px}v{(hi-lo+1)*px}h-{px}z")
        prev = h
    return f'<path fill="{color}" d="{"".join(d)}"/>'

# ---------- banner ---------------------------------------------------------
def typed_lines(phrases, x, y, px, color, slot=4.0):
    total = slot * len(phrases)
    out = []
    for i, p in enumerate(phrases):
        n = len(p)
        cw = 6 * px
        type_t = min(2.0, slot * 0.5)
        vals, keys = [0], [0.0]
        start = i * slot
        for k in range(1, n + 1):
            vals.append(k * cw); keys.append((start + type_t * k / n) / total)
        vals.append(0); keys.append(min((start + slot - 0.25) / total, 0.999))
        if keys[1] == 0.0:
            keys[1] = 0.0001
        v = ";".join(map(str, vals)); kt = ";".join(f"{k:.4f}" for k in keys)
        cid = f"tc{i}"
        out.append(
            f'<clipPath id="{cid}"><rect x="{x}" y="{y-2}" width="0" height="{8*px+4}">'
            f'<animate attributeName="width" values="{v}" keyTimes="{kt}" dur="{total}s" '
            f'calcMode="discrete" repeatCount="indefinite"/></rect></clipPath>'
            f'<g clip-path="url(#{cid})">{pixel_text(p, x, y, px, color)}</g>'
            # cursor follows the typed text
            f'<rect y="{y}" width="{px*5}" height="{7*px}" fill="{C["lime"]}" x="{x}" opacity="0">'
            f'<animate attributeName="x" values="{";".join(str(x+vv) for vv in vals)}" keyTimes="{kt}" '
            f'dur="{total}s" calcMode="discrete" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{start/total:.4f};{(start+slot)/total:.4f}" '
            f'dur="{total}s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    return "".join(out)

def banner():
    W, H = 1000, 340
    b = [frame(W, H, C["sky"])]
    b.append(f'<g transform="translate(20 0)">{stars(W - 40, 220, 55, 7, top=56)}</g>')
    # HUD
    b.append(pixel_text("1UP", 32, 28, 3, C["red"]))
    b.append(blink(pixel_text("PLAYER", 92, 28, 3, C["white"]), "1.2s"))
    b.append(pixel_text("HI-SCORE  MD 2021 + MSC 2026", 330, 28, 3, C["gold"]))
    for i in range(3):
        b.append(sprite(HEART, W - 140 + i*36, 26, 4, dict(K=C["ink"], R=C["red"])))
    # doctor sprite
    b.append(bob(sprite(DOCTOR, 70, 92, 8, SPRITE_COL), -8, "0.9s"))
    # name
    name = "HATHIM AZMAN"
    nx = 210
    b.append(pixel_text(name, nx + 6, 96, 8, C["navy"]))      # drop shadow
    b.append(pixel_text(name, nx, 90, 8, C["white"]))
    b.append(pixel_text("DOCTOR", nx, 168, 4, C["cyan"]))
    b.append(blink(pixel_text(">>", nx + text_width("DOCTOR ", 4), 168, 4, C["gold"]), "0.8s"))
    b.append(pixel_text("DATA SCIENTIST", nx + text_width("DOCTOR >> ", 4), 168, 4, C["lime"]))
    b.append(pixel_text(">", nx, 212, 3, C["lime"]))
    b.append(typed_lines(["AI SOFTWARE FOR HEALTHCARE",
                          "TECH FOR MEDICAL EDUCATION",
                          "FROM DATA PIPELINE TO DEPLOYMENT",
                          "TRAINEE MEDICAL LECTURER @ UKM"], nx + 24, 212, 3, C["white"]))
    # ECG monitor strip with a sweeping eraser like a bedside monitor
    ey = 296
    b.append(f'<rect x="8" y="252" width="{W-16}" height="80" fill="#08130f"/>')
    b.append(f'<path fill="{C["teal"]}" opacity=".35" d="' +
             "".join(f"M{x} 252h1v80h-1z" for x in range(24, W - 8, 40)) + '"/>')
    b.append(ecg(12, ey, W - 24, 4, C["lime"]))
    b.append(f'<g><rect x="-60" y="252" width="60" height="80" fill="#08130f"/>'
             f'<rect x="0" y="252" width="4" height="80" fill="{C["lime"]}" opacity=".5"/>'
             f'<animateTransform attributeName="transform" type="translate" from="8 0" to="{W} 0" '
             f'dur="3.2s" repeatCount="indefinite"/></g>')
    b.append(pixel_text("HR", W - 132, 262, 2, C["lime"]))
    b.append(blink(sprite(HEART, W - 104, 260, 2, dict(K="#08130f", R=C["red"])), "0.8s"))
    b.append(pixel_text("72", W - 80, 262, 2, C["lime"]))
    b.append(f'<rect x="8" y="252" width="{W-16}" height="4" fill="{C["sky"]}"/>')
    save("banner.svg", svg(W, H, "".join(b), "Hathim Azman: doctor to data scientist"))

# ---------- section headers -----------------------------------------------
def header(fname, title, stage, accent):
    W, H = 1000, 64
    px = 4
    b = [frame(W, H, accent)]
    b.append(blink(pixel_text(">", 28, 18, px, accent), "0.9s"))
    b.append(pixel_text(title, 64 + px, 18 + px, px, C["navy"]))
    b.append(pixel_text(title, 64, 18, px, C["white"]))
    sw = text_width(stage, 3)
    b.append(pixel_text(stage, W - 32 - sw, 22, 3, accent))
    # marching dots between title and stage label
    tx = 64 + text_width(title, px) + 24
    ex = W - 32 - sw - 24
    dots = "".join(f'<rect x="{x}" y="30" width="4" height="4"/>' for x in range(tx, ex, 16))
    b.append(f'<g fill="{C["slate"]}">{dots}<animateTransform attributeName="transform" type="translate" '
             f'values="0 0;4 0;8 0;12 0" dur="0.8s" calcMode="discrete" repeatCount="indefinite"/></g>')
    save(fname, svg(W, H, "".join(b), title.title()))

# ---------- character sheet ------------------------------------------------
def player_card():
    W, H = 1000, 250
    b = [frame(W, H, C["lime"])]
    b.append(f'<rect x="28" y="28" width="150" height="194" fill="{C["dusk"]}"/>')
    b.append(f'<g transform="translate(28 28)">{stars(150, 194, 10, 3)}</g>')
    b.append(bob(sprite(DOCTOR, 55, 50, 8, SPRITE_COL), -4, "1.1s"))
    rows = [("NAME", "HATHIM AZMAN", C["white"]),
            ("CLASS", "DOCTOR + DATA SCI", C["cyan"]),
            ("GUILD", "MED EDUCATION, UKM", C["gold"]),
            ("ROLE", "TRAINEE MED LECTURER", C["lime"]),
            ("LOOT", "MD 2021  MSC DSA 2026", C["orange"])]
    for i, (k, v, col) in enumerate(rows):
        y = 36 + i * 38
        b.append(pixel_text(k, 204, y, 3, C["fog"]))
        b.append(pixel_text(v, 204 + text_width("CLASS ", 3) + 6, y, 3, col))
    # stat bars
    stats = [("MED", 10, C["red"]), ("DATA", 9, C["sky"]), ("ML/AI", 9, C["plum"]),
             ("TEACH", 9, C["gold"]), ("BUILD", 10, C["lime"])]
    bx = 720
    b.append(pixel_text("STATS", bx, 36, 3, C["white"]))
    for i, (k, n, col) in enumerate(stats):
        y = 74 + i * 30
        b.append(pixel_text(k, bx, y, 2, C["fog"]))
        for s in range(10):
            x = bx + 80 + s * 16
            b.append(f'<rect x="{x}" y="{y-2}" width="12" height="16" fill="{C["dusk"]}"/>')
            if s < n:
                t = 0.15 * s + 0.1 * i
                b.append(f'<rect x="{x}" y="{y-2}" width="12" height="16" fill="{col}" opacity="0">'
                         f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></rect>')
                b.append(f'<rect x="{x}" y="{y-2}" width="12" height="4" fill="#fff" opacity="0">'
                         f'<set attributeName="opacity" to=".35" begin="{t:.2f}s" fill="freeze"/></rect>')
    save("player.svg", svg(W, H, "".join(b), "Player 1: Hathim Azman"))

# ---------- achievements ---------------------------------------------------
def achievement(fname, lines, accent):
    W, H = 490, 140
    b = [frame(W, H, accent)]
    b.append(f'<rect x="24" y="24" width="92" height="92" fill="{C["dusk"]}"/>')
    b.append(bob(sprite(TROPHY, 30, 22, 8, TROPHY_COL), -4, "1.2s"))
    b.append(blink(pixel_text("ACHIEVEMENT UNLOCKED", 134, 26, 2, accent), "1.4s"))
    b.append(pixel_text(lines[0], 134, 52, 3, C["white"]))
    b.append(pixel_text(lines[1], 134, 84, 2, C["fog"]))
    b.append(pixel_text(lines[2], 134, 104, 2, C["fog"]))
    # shine sweep
    b.append(f'<clipPath id="cl"><rect x="8" y="8" width="{W-16}" height="{H-16}"/></clipPath>'
             f'<g clip-path="url(#cl)"><g opacity=".12">'
             f'<path fill="#fff" d="M0 0h24l-60 {H}h-24z"/>'
             f'<animateTransform attributeName="transform" type="translate" values="-80 0;{W+120} 0;{W+120} 0" '
             f'keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></g></g>')
    for i, (sx, sy) in enumerate([(W - 50, 18), (W - 74, 28), (W - 30, 24)]):
        b.append(blink(sprite(STAR, sx, sy, 3, dict(Y=C["gold"])), "1.2s", f"{i*0.4:.1f}s"))
    save(fname, svg(W, H, "".join(b), lines[0].title()))

# ---------- pixel buttons --------------------------------------------------
def button(fname, label, accent):
    px = 3
    W = text_width(label, px) + 48
    H = 46
    b = [f'<rect x="4" y="8" width="{W-4}" height="{H-8}" fill="{C["ink"]}"/>',
         frame(W - 4, H - 4, accent, C["dusk"]),
         pixel_text(label, 22, 12, px, C["white"]),
         f'<rect x="12" y="{H-14}" width="{W-28}" height="2" fill="{accent}" opacity=".5"/>']
    save(fname, svg(W, H, "".join(b), label.title()))

# ---------- footer ---------------------------------------------------------
def footer():
    W, H = 1000, 150
    b = [f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>', stars(W, 90, 30, 11)]
    # ground
    b.append(f'<rect x="0" y="118" width="{W}" height="32" fill="{C["green"]}"/>')
    b.append(f'<rect x="0" y="118" width="{W}" height="4" fill="{C["lime"]}"/>')
    b.append(f'<path fill="{C["teal"]}" d="' + "".join(f"M{x} 130h8v4h-8z M{x+20} 140h8v4h-8z" for x in range(0, W, 48)) + '"/>')
    # walking doctor (two-frame walk + travel)
    f1 = sprite(DOCTOR, 0, 0, 4, SPRITE_COL)
    f2 = sprite(DOCTOR_WALK, 0, 0, 4, SPRITE_COL)
    b.append(f'<g><g>{f1}<animate attributeName="opacity" values="1;0" dur="0.4s" calcMode="discrete" repeatCount="indefinite"/></g>'
             f'<g opacity="0">{f2}<animate attributeName="opacity" values="0;1" dur="0.4s" calcMode="discrete" repeatCount="indefinite"/></g>'
             f'<animateTransform attributeName="transform" type="translate" from="-60 42" to="{W+20} 42" dur="14s" repeatCount="indefinite"/></g>')
    msg = "THANKS FOR VISITING!"
    b.append(pixel_text(msg, (W - text_width(msg, 4)) // 2, 28, 4, C["white"]))
    sub = "CONTINUE?  YES"
    sx = (W - text_width(sub, 3)) // 2
    b.append(pixel_text("CONTINUE?", sx, 70, 3, C["fog"]))
    b.append(blink(pixel_text("YES", sx + text_width("CONTINUE?  ", 3), 70, 3, C["lime"]), "1s"))
    save("footer.svg", svg(W, H, "".join(b), "Thanks for visiting"))

if __name__ == "__main__":
    banner()
    player_card()
    header("h-player.svg", "PLAYER 1", "STAGE 01", C["lime"])
    header("h-achievements.svg", "ACHIEVEMENTS", "STAGE 02", C["gold"])
    header("h-pubs.svg", "PUBLICATIONS", "STAGE 03", C["cyan"])
    header("h-quests.svg", "MAIN QUESTS", "STAGE 04", C["sky"])
    header("h-inventory.svg", "INVENTORY", "STAGE 05", C["orange"])
    header("h-next.svg", "NEXT LEVELS", "STAGE 06", C["green"])
    header("h-contact.svg", "MULTIPLAYER", "PRESS START", C["red"])
    achievement("ach-aim.svg", ["EXCELLENCE AWARD", "AI IN MEDICINE BOOTCAMP 2026", "UNIVERSITI MALAYA"], C["gold"])
    achievement("ach-knovasi.svg", ["KNOVASI 2025 WINNER", "UKM LEVEL: ALT. ASSESSMENT", "INVITED TO NATIONAL LEVEL"], C["lime"])
    button("btn-linkedin.svg", "LINKEDIN", C["sky"])
    button("btn-gmail.svg", "GMAIL", C["red"])
    button("btn-ukm.svg", "UKM MAIL", C["gold"])
    footer()
