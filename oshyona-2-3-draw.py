"""Builder drawings of floors 2 and 3 (A4, cm), made from the data of the 3D model in khona/index.html.

usage: python3 oshyona-2-3-draw.py out.pdf [folder with 3D pictures f2.png f3.png all.png street.png]
Needs node (reads the model data) and reportlab.
"""
import json, math, os, subprocess, sys
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
JS = r"""
const s=require('fs').readFileSync(process.argv[1],'utf8');
const cut=(a,b)=>{const i=s.indexOf(a);return s.slice(i,s.indexOf(b,i))};
const f2=new Function(cut('const VARS = [','  let VAR = 0;')+';return VARS[0]')();
const f3=new Function(cut('const WET = ','  let VAR3 = ')+';return V3S[1]')();
console.log(JSON.stringify({f2,f3}));
"""
DATA = json.loads(subprocess.check_output(["node", "-e", JS, os.path.join(HERE, "khona", "index.html")]))

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
pdfmetrics.registerFont(TTFont("F", F + ".ttf")); pdfmetrics.registerFont(TTFont("B", F + "-Bold.ttf"))
W, H = landscape(A4)
RED, BLUE, GREY = (.78, .13, .13), (.07, .34, .77), (.35, .35, .35)
c = canvas.Canvas(sys.argv[1], pagesize=(W, H)); c.setTitle("Ошёнаҳои 2 ва 3 — нақша барои устоҳо")
PAGES = 6; page = 0
COLX = [(-4, -3.6), (0, .4), (4.3, 4.7), (8.6, 9), (12.6, 13)]; COLZ = [(-4, -3.6), (-.2, .2), (3.6, 4)]
SX0, SX1, SZ0, SZ1 = 5.1, 8.6, 1.6, 3.6
cm = lambda v: f"{v*100:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def frame(title, sub="Ҳамаи андозаҳо бо сантиметр (см)"):
    global page
    page += 1
    c.setStrokeColorRGB(0, 0, 0); c.setFillColorRGB(0, 0, 0); c.setLineWidth(.6)
    c.rect(7*mm, 7*mm, W-14*mm, H-14*mm); c.line(7*mm, 15*mm, W-7*mm, 15*mm)
    c.setFont("B", 10.5); c.drawString(10*mm, 9.6*mm, title)
    c.setFont("F", 7.5); c.drawString(112*mm, 9.8*mm, sub + " · Арматура ва ҳисоби конструксия — аз муҳандис")
    c.setFont("B", 10); c.drawRightString(W-10*mm, 9.6*mm, f"{page}/{PAGES}")


class V:
    def __init__(s, ox, oy, scale): s.ox, s.oy, s.k = ox*mm, oy*mm, 1000/scale*mm
    def p(s, x, y): return s.ox + x*s.k, s.oy + y*s.k
    def rect(s, x0, y0, x1, y1, fill=None, stroke=0, lw=.4):
        a, b = s.p(x0, y0); d, e = s.p(x1, y1); c.setLineWidth(lw)
        if fill: c.setFillColorRGB(*fill)
        c.rect(a, b, d-a, e-b, stroke=stroke, fill=1 if fill else 0); c.setFillColorRGB(0, 0, 0)
    def line(s, x0, y0, x1, y1, lw=.4, col=(0, 0, 0), dash=None):
        c.setLineWidth(lw); c.setStrokeColorRGB(*col); c.setDash(dash or [])
        c.line(*s.p(x0, y0), *s.p(x1, y1)); c.setDash([]); c.setStrokeColorRGB(0, 0, 0)
    def text(s, x, y, t, size=8, bold=False, col=(0, 0, 0), rot=0, halo=False):
        X, Y = s.p(x, y); c.saveState(); c.translate(X, Y); c.rotate(rot); f = "B" if bold else "F"
        if halo:
            w = pdfmetrics.stringWidth(t, f, size); c.setFillColorRGB(1, 1, 1); c.rect(-w/2-1, -size*.38, w+2, size*.95, stroke=0, fill=1)
        c.setFillColorRGB(*col); c.setFont(f, size); c.drawCentredString(0, -size*.35 if halo else 0, t); c.restoreState()
    def dim(s, a, b, at, vert=False, size=6.8, col=(0, 0, 0), t=None, bold=False, side=1):
        """dimension from a to b; at = position of the line"""
        P = (lambda v: s.p(at, v)) if vert else (lambda v: s.p(v, at))
        (x0, y0), (x1, y1) = P(a), P(b)
        c.setStrokeColorRGB(*col); c.setLineWidth(.35); c.line(x0, y0, x1, y1); q = .9*mm
        for X, Y in ((x0, y0), (x1, y1)): c.setLineWidth(.7); c.line(X-q, Y-q, X+q, Y+q)
        c.setStrokeColorRGB(0, 0, 0); t = t or cm(abs(b-a)); f = "B" if bold else "F"
        L = math.hypot(x1-x0, y1-y0); w = pdfmetrics.stringWidth(t, f, size)
        if w > L - 1: size = max(4.6, size*(L-1)/w)
        c.saveState(); c.translate((x0+x1)/2, (y0+y1)/2); c.rotate(90 if vert else 0)
        c.setFillColorRGB(*col); c.setFont(f, size); c.drawCentredString(0, 1.1*mm if side > 0 else -1.1*mm-size*.72, t); c.restoreState(); c.setFillColorRGB(0, 0, 0)
    def chain(s, pts, at, vert=False, **k):
        pts = sorted(set(round(p, 3) for p in pts))
        for a, b in zip(pts, pts[1:]): s.dim(a, b, at, vert, **k)


def is_open(r): return r[0] == "P"


def faces(r, parapet=False):
    x0, z0, x1, z1 = r[2:6]
    o = (lambda v, lim, out: out if parapet and abs(v-lim) < .01 else v)
    return (o(x0, -3.7, -3.85) if x0 < -3.6 else x0+.1, o(z0, -4.7, -4.85) if z0 < -4.6 else z0+.1,
            o(x1, 12.7, 12.85) if x1 > 12.6 else x1-.1, o(z1, 4.7, 4.85) if z1 > 4.6 else z1-.1)


FILL = {"C": (.93, .93, .93), "P": (.965, .95, .975), "W": (.86, .91, .97), "K": (.97, .94, .85), "S": (.88, .95, .95), "G": (.9, .95, .88)}
doors = {2: [], 3: []}; wins = {2: [], 3: []}


def plan(no, v, title):
    frame(title, "Ҳама бо см · сутун (сиёҳ) 40 × 40 · девор 30, дохилӣ 20")
    d = V(82, 106, 75)         # y = -z, street at the top; scale 1:75
    rooms = v["rooms"]
    for r in rooms:
        if is_open(r): d.rect(-4 if r[2] < -3.6 else r[2], -5 if r[5] > 4.6 else -r[5], 13 if r[4] > 12.6 else r[4], -r[3], fill=FILL["P"])
    for r in rooms:
        if r[0] == "C" and no == 3 or r[0] != "C":
            d.rect(r[2], -r[5], r[4], -r[3], fill=FILL.get(r[0], (.985, .975, .955)) if no == 3 else ((.97, .94, .85) if r[1] == "Ошхона" else (.88, .95, .95) if r[1] == "Ванна" else (.985, .975, .955)))
        else: d.rect(r[2], -r[5], r[4], -r[3], fill=FILL["C"])
    dark = (.2, .2, .2)
    # outer walls 30 cm (or 15 cm parapet beside the open terrace)
    for r in rooms:
        x0, z0, x1, z1 = r[2:6]; op = is_open(r); t = .15 if op else .3; col = (.72, .62, .78) if op else dark; e = -.1 if op else .1
        X0 = -4 if x0 < -3.6 else x0-e; X1 = 13 if x1 > 12.6 else x1+e; Z0 = -5 if z0 < -4.6 else z0-e; Z1 = 5 if z1 > 4.6 else z1+e
        if z0 < -4.6: d.rect(X0, 5-t, X1, 5, fill=col)
        if z1 > 4.6: d.rect(X0, -5, X1, -5+t, fill=col)
        if x0 < -3.6: d.rect(-4, -Z1, -4+t, -Z0, fill=col)
        if x1 > 12.6: d.rect(13-t, -Z1, 13, -Z0, fill=col)
    # inner walls 20 cm with openings
    for x0, z0, x1, z1, hs in v["walls"]:
        hz = z0 == z1; a0, a1 = (x0, x1) if hz else (z0, z1); cur = a0
        for h in sorted(hs)+[[a1, a1]]:
            if h[0]-cur > .005: d.rect(*((cur, -z0-.1, h[0], -z0+.1) if hz else (x0-.1, -h[0], x0+.1, -cur)), fill=dark)
            cur = h[1]
    # columns
    for a, b in COLX:
        for z0, z1 in COLZ:
            if a == 4.3 and z0 == -.2: continue
            x, z = (a+b)/2, (z0+z1)/2
            if no == 3 and not any(r[0] != "P" and r[2]-.35 < x < r[4]+.35 and r[3]-.1 <= z <= r[5]+.1 for r in rooms): continue
            d.rect(a, -z1, b, -z0, fill=(0, 0, 0))
    # stair
    d.rect(SX0, -SZ1, SX1, -SZ0, fill=(1, 1, 1), stroke=1, lw=.4)
    for i in range(10):
        d.line(5.25+i*.26, -2.5, 5.25+i*.26, -1.6, .3); d.line(5.51+i*.26, -3.6, 5.51+i*.26, -2.7, .3)
    d.rect(5.25, -2.7, 7.85, -2.5, fill=(.6, .6, .6))
    d.text(6.9, -3.82, "зина 350 × 200", 6)
    if no == 2: d.text(6.55, -2.12, "боло ↑ / поён ↓", 6, True, halo=True)
    else: d.text(6.55, -2.12, "поён ↓", 6, True, halo=True)
    # windows
    n = 0
    for side, hz, at in (("street", 1, 4.85), ("back", 1, -4.85), ("left", 0, -3.85), ("right", 0, 12.85)):
        for w in v["win"][side]:
            n += 1; a, b = w[0], w[1]; lo, hi = (w[2], w[3]) if len(w) > 2 else (.9, 2.3)
            if hz: d.rect(a, at-.15, b, at+.15, fill=(1, 1, 1), stroke=1); d.line(a, at, b, at); d.text((a+b)/2, at+(.21 if side == "street" else .26), f"Т-{n}", 6, True)
            else: d.rect(at-.15, -b, at+.15, -a, fill=(1, 1, 1), stroke=1); d.line(at, -b, at, -a); d.text(at+(.38 if side == "left" else -.38), -(a+b)/2, f"Т-{n}", 6.5, True)
            rm = next(r for r in rooms if not is_open(r) and ((side == "street" and r[3] < -4.6 or side == "back" and r[5] > 4.6) and r[2] <= (a+b)/2 <= r[4] or (side == "left" and r[2] < -3.6 or side == "right" and r[4] > 12.6) and r[3] <= (a+b)/2 <= r[5]))
            wins[no].append([f"Т-{n}", "Хол" if rm[0] == "C" and no == 2 else rm[1], f"{cm(b-a)} × {cm(hi-lo)}", cm(lo)])
    # doors: number, and distance from the nearest cross wall
    n = 0
    vw = [(w[0], w[1], w[3]) for w in v["walls"] if w[0] == w[2]] + [(-3.8, -4.7, 4.7), (12.8, -4.7, 4.7)]
    hw = [(w[1], w[0], w[2]) for w in v["walls"] if w[1] == w[3]] + [(-4.8, -3.7, 12.7), (4.8, -3.7, 12.7)]
    for x0, z0, x1, z1, hs in v["walls"]:
        hz = z0 == z1; base = z0 if hz else x0
        for h in sorted(hs):
            n += 1; best = None
            for s in (-1, 1):
                for pos, lo, hi in (vw if hz else hw):
                    if not lo-.05 <= base+s*.2 <= hi+.05: continue
                    for f in (pos-.1, pos+.1):
                        for edge in (h[0], h[1]):
                            dist = edge-f if edge == h[0] else f-edge
                            if dist > -.001 and (best is None or dist < best[0]-.001): best = (dist, f, edge, s)
            m = (h[0]+h[1])/2; s = best[3]
            if hz: d.text(m, -base, f"Д-{n}", 6, True, halo=True)
            else: d.text(base, -m, f"Д-{n}", 6, True, halo=True)
            if best[0] > .12:
                at = base+s*.24
                if hz: d.dim(min(best[1], best[2]), max(best[1], best[2]), -at, size=5.4, side=-s)
                else: d.dim(-max(best[1], best[2]), -min(best[1], best[2]), at, True, size=5.4, side=-s)
            near = [r for r in rooms if (abs(r[3]-base) < .01 or abs(r[5]-base) < .01) and r[2]-.01 <= m <= r[4]+.01] if hz else [r for r in rooms if (abs(r[2]-base) < .01 or abs(r[4]-base) < .01) and r[3]-.01 <= m <= r[5]+.01]
            nm = lambda r: {"C": "Хол" if no == 2 else "Зина", "P": "Пентхаус"}.get(r[0], r[1])
            doors[no].append([f"Д-{n}", " – ".join(dict.fromkeys(nm(r) for r in near)), f"{cm(h[1]-h[0])} × 210", cm(best[0])])
    # rooms: red = length, blue = depth, both between the walls
    for r in rooms:
        if is_open(r) and not r[1]: continue
        x0, z0, x1, z1 = faces(r, is_open(r)); w, h = x1-x0, z1-z0; small = w < 2
        if not (no == 3 and r[0] == "C"):
            d.dim(x0, x1, -z0-.22, col=RED, size=7 if small else 8.5, bold=True, side=-1)
            d.dim(-z1, -z0, x0+.2, True, col=BLUE, size=7 if small else 8.5, bold=True, side=-1)
        mx, mz = (x0+x1)/2+.15, (z0+z1)/2
        if no == 2 and r[1] == "Ҳуҷраи 1": mx = -1.8             # keep the name clear of the column
        if r[0] == "C" and no == 2: d.text(4.6, -.1, "Хол", 10, True)
        elif r[0] == "C": d.text(6.9, -4.3, "Зина (баста)", 7.5, True)
        elif small: d.text(mx+.12, -mz-.25, r[1], 6 if len(r[1]) > 6 else 7, True, rot=90 if w < 1.4 else 0)
        else:
            nm = r[1]; d.text(mx, -mz-.02, nm, 7.5 if w < 3 else 9.5, True)
            if not is_open(r): d.text(mx, -mz-.38, f"{w*h:.1f} м²".replace(".", ","), 7, col=GREY)
        if r[0] == "W":
            X, Y = d.p(-2.9 if x0 < 0 else 11.9, 3.9); c.setStrokeColorRGB(*BLUE); c.circle(X, Y, .65*d.k); c.setStrokeColorRGB(0, 0, 0)
    if no == 3:
        d.dim(-1.4, 1.5, 11.9, True, col=BLUE, size=8.5, bold=True); d.dim(3.8, 12.85, -.15, col=RED, size=8.5, bold=True)
        d.text(-.2, -3.9, "панҷара 110 см, ғафсӣ 15", 6.5, col=(.45, .2, .55))
    if no == 2:
        d.dim(3.1, 5.1, -3.1, size=6.5); d.dim(-4.7, -3.6, 7.6, True, size=6.5); d.dim(-1.6, 1.5, 7.6, True, size=6.5)
    # house line below and axes
    for z in (-4, 4): d.line(-4, z, 13, z, .35, GREY, [3, 2])
    for x, t in ((-4, "1"), (0, "2"), (4.5, "3"), (9, "4"), (13, "5")):
        d.line(x, 5.1, x, 6.78, .25, RED, [5, 1.5, 1, 1.5]); X, Y = d.p(x, 6.97); c.setStrokeColorRGB(*RED); c.circle(X, Y, 2.5*mm); c.setStrokeColorRGB(0, 0, 0); d.text(x, 6.87, t, 7.5, True, RED)
    for z, t in ((-4, "А"), (0, "Б"), (4, "В")):
        d.line(13.1, -z, 14.9, -z, .25, RED, [5, 1.5, 1, 1.5]); X, Y = d.p(15.15, -z); c.setStrokeColorRGB(*RED); c.circle(X, Y, 2.5*mm); c.setStrokeColorRGB(0, 0, 0); d.text(15.15, -z-.1, t, 7.5, True, RED)
    row = lambda z: [f for r in rooms if r[3] < z < r[5] for f in (faces(r, is_open(r))[0], faces(r, is_open(r))[2])] + [-4, 13]
    openings = lambda side: [e for w in v["win"][side] for e in w[:2]] + [-4, 13]
    d.chain(openings("street"), 5.36); d.chain(row(-3), 5.76); d.chain([-4, 0, 4.5, 9, 13], 6.15); d.dim(-4, 13, 6.5, bold=True, size=7.5)
    d.chain(openings("back"), -5.4); d.chain(row(3), -5.82); d.dim(-4, 13, -6.25, bold=True, size=7.5)
    col = [-5, 5] + [-f for r in rooms if r[2] < -3 < r[4] for f in (faces(r, is_open(r))[1], faces(r, is_open(r))[3])]
    d.chain(col, -4.5, True); 
    left = [-e for w in v["win"]["left"] for e in w[:2]]
    d.dim(-5, 5, -5.1, True, bold=True, size=7.5)
    colr = [-5, 5] + [-f for r in rooms if r[2] < 12.2 < r[4] for f in (faces(r, is_open(r))[1], faces(r, is_open(r))[3])]
    d.chain(colr, 13.55, True); d.chain([-5, -4, 0, 4, 5], 14.15, True)
    d.text(-4.9, 5.5, "КӮЧА ↑", 8, True); d.text(-4.9, -5.7, "ҲАВЛӢ ↓", 8, True)
    c.showPage()


plan(2, DATA["f2"], "ОШЁНАИ 2 — нақша, 1:75")
plan(3, DATA["f3"], "ОШЁНАИ 3 — нақша, 1:75")

# ---------------- section 1-1 across the depth (street on the left) ----------------
frame("БУРИШИ 1-1 — баландиҳо, 1:75", "Буриш аз ҳуҷраҳои чап (Ҳуҷраи 3, Ҳуҷраи 1, ошхона), см")
s = V(118, 66, 75); conc, dark, lite = (.6, .6, .6), (.2, .2, .2), (.97, .95, .9)
s.rect(-5, -.3, 5, 0, fill=conc); s.rect(-5, 3, 5, 3.3, fill=conc); s.rect(-5, 6.3, -1.5, 6.55, fill=conc)
for y in (0, 3.3):                                       # street wall with a window
    s.rect(-5, y, -4.7, y+3, fill=dark); s.rect(-5, y+.9, -4.7, y+2.3, fill=(1, 1, 1), stroke=1)
s.rect(4.7, 0, 5, 3, fill=dark); s.rect(4.7, .9, 5, 2.3, fill=(1, 1, 1), stroke=1)
for z in (-1.6, 1.6): s.rect(z-.1, 0, z+.1, 3, fill=dark)
s.rect(-1.7, 3.3, -1.5, 6.3, fill=dark); s.rect(4.85, 3.3, 5, 4.4, fill=(.72, .62, .78))
for z in (-4, 0, 4): s.rect(z-.2 if z == 0 else (z if z < 0 else z-.4), -.5, z+.2 if z == 0 else (z+.4 if z < 0 else z), -.3, fill=conc); s.rect(z-.2 if z == 0 else (z if z < 0 else z-.4), 2.8, z+.2 if z == 0 else (z+.4 if z < 0 else z), 3, fill=conc)
s.rect(-4, -1.6, -3.6, -.5, fill=lite, stroke=1); s.rect(3.6, -1.6, 4, -.5, fill=lite, stroke=1); s.text(0, -1.25, "ошёнаи 1", 8, col=GREY)
for x, y, t in ((-3.15, 1.4, "Ҳуҷраи 3"), (0, 1.4, "Ҳуҷраи 1"), (3.15, 1.4, "Ошхона"), (-3.15, 4.7, "Ҳуҷраи калон"), (1.7, 4.7, "Пентхаус (кушода)")): s.text(x, y, t, 8.5, True)
s.text(-7.2, 1.4, "ОШЁНАИ 2", 9, True); s.text(-7.2, 4.7, "ОШЁНАИ 3", 9, True)
s.chain([-.3, 0, 3, 3.3, 6.3, 6.55], 6.1, True, size=7.5); s.dim(0, 3.3, 6.8, True, bold=True, size=8); s.dim(3.3, 6.55, 6.8, True, bold=True, size=8)
s.chain([0, .9, 2.3, 3], -5.5, True, size=7); s.chain([3.3, 4.2, 5.6, 6.3], -5.5, True, size=7); s.dim(3.3, 4.4, 5.4, True, size=7)
s.chain([-5, -4.7, -1.7, -1.5, 1.5, 1.7, 4.7, 5], -2.0, size=7); s.chain([-5, -4, 4, 5], -2.55, size=7.5); s.dim(-5, 5, -3.1, bold=True, size=8)
s.text(-4.5, 7.05, "кӯча", 8, col=GREY); s.text(4.5, 7.05, "ҳавлӣ", 8, col=GREY)
c.setFont("F", 7.5)
for i, t in enumerate(["Аз фарши ошёнаи 2 то фарши ошёнаи 3 — 330", "Баландии ҳуҷра (соф) — 300", "Плита бо фарш — 30, бом — 25", "Тиреза: аз фарш 90, баландӣ 140", "Дарҳо: баландӣ 210", "Пеш ва пушт — консол 100", "Ригелҳо — аз рӯи ҳисоби муҳандис"]): c.drawString(222*mm, (150-i*5.5)*mm, t)
c.showPage()

# ---------------- stair 2 -> 3 ----------------
frame("ЗИНА аз ошёнаи 2 ба ошёнаи 3, 1:40", "Ҳамон шахтаи ошёнаи 1 ва таҳхона, см")
a = V(18-4.2*25, 74+3.6*25+4, 40)
a.rect(SX0, -SZ1, SX1, -SZ0, fill=(.95, .95, .95), stroke=1)
for i in range(10): a.line(5.25+i*.26, -2.5, 5.25+i*.26, -1.6, .4); a.line(5.51+i*.26, -3.6, 5.51+i*.26, -2.7, .4)
a.rect(5.25, -2.7, 7.85, -2.5, fill=(.6, .6, .6))
for i in range(9): a.text(5.38+i*.26, -2.42, str(i+1), 5.5); a.text(7.72-i*.26, -3.52, str(i+11), 5.5)
a.text(8.1, -2.1, "10", 6, True); a.text(5.3, -3.52, "20", 5.5, True)
for p, q in (((5.0, -1.95), (8.25, -1.95)), ((8.25, -1.95), (8.25, -3.1)), ((8.25, -3.1), (5.2, -3.1))): a.line(*p, *q, .8, RED)
X, Y = a.p(5.2, -3.1); c.setFillColorRGB(*RED); pth = c.beginPath(); pth.moveTo(X-2*mm, Y); pth.lineTo(X+1*mm, Y+1*mm); pth.lineTo(X+1*mm, Y-1*mm); pth.close(); c.drawPath(pth, stroke=0, fill=1); c.setFillColorRGB(0, 0, 0)
a.text(6.6, -1.85, "боло ↑", 7.5, True, RED, halo=True); a.text(6.6, -1.1, "НАҚША", 9, True)
a.chain([5.1, 5.25, 7.59, 8.6], -1.4, size=7); a.chain([5.1, 5.51, 7.85, 8.6], -3.9, size=7); a.dim(5.1, 8.6, -4.25, bold=True, size=8)
a.chain([-3.6, -2.7, -2.5, -1.6], 8.85, True, size=7); a.dim(-3.6, -1.6, 9.2, True, bold=True, size=8)
b = V(150-4.6*25, 62, 40); r = .165
b.rect(4.6, -.3, 9, 0, fill=conc); b.rect(4.6, 3, 5.1, 3.3, fill=conc); b.rect(8.6, 3, 9, 3.3, fill=conc)
pts = [(5.25, 0)]
for i in range(9): pts += [(5.25+i*.26, (i+1)*r), (5.25+(i+1)*.26, (i+1)*r)]
pts += [(7.59, 10*r), (8.6, 10*r), (8.6, 10*r-.2), (7.7, 10*r-.2), (5.5, 0)]
def poly(pp, dash=None, fill=None, close=True):
    q = c.beginPath(); q.moveTo(*b.p(*pp[0])); [q.lineTo(*b.p(*t)) for t in pp[1:]]
    if close: q.close()
    c.setLineWidth(.6); c.setDash(dash or []); c.setFillColorRGB(*(fill or (1, 1, 1))); c.drawPath(q, stroke=1, fill=1 if fill else 0); c.setDash([]); c.setFillColorRGB(0, 0, 0)
poly(pts, fill=(.75, .75, .75)); p2 = [(7.85, 10*r)]
for i in range(9): p2 += [(7.85-i*.26, (11+i)*r), (7.85-(i+1)*.26, (11+i)*r)]
p2 += [(5.51, 20*r), (5.1, 20*r)]; poly(p2, dash=[2, 1.5], close=False)
b.chain([0, 1.65, 3.3], 9.25, True, size=8); b.dim(0, 3.3, 9.6, True, bold=True, size=8.5); b.chain([5.25, 7.59, 8.6], -.55, size=7.5); b.dim(5.1, 8.6, 3.6, t="сӯрохии шифт 350", size=7.5)
b.text(6.8, 4.1, "БУРИШ", 9, True); b.text(4.85, .12, "ош. 2", 7); b.text(4.85, 3.4, "ош. 3", 7)
c.setFont("F", 8.5)
for i, t in enumerate(["20 пиллакон × 16,5 = 330", "умқи пиллакон 26", "бари марш 90, байни маршҳо 20", "майдонча дар баландии 165", "дастак (панҷара) 90–100", "", "Дар ошёнаи 3 зина бо девори 20 пурра баста мешавад,", "дар 90 × 210 (Д — дар нақшаи ошёнаи 3)."]): c.drawString(18*mm, (54-i*4.9)*mm, t)
c.showPage()

# ---------------- tables ----------------
def table(x, y, title, head, widths, rows, rh=4.75):
    c.setFont("B", 8.5); c.drawString(x*mm, (y+1.6)*mm, title)
    for i, row in enumerate([head]+rows):
        yy = y-(i+1)*rh; xx = x
        for t, w in zip(row, widths):
            c.setLineWidth(.3)
            if i == 0: c.setFillColorRGB(.9, .9, .9); c.rect(xx*mm, yy*mm, w*mm, rh*mm, stroke=0, fill=1); c.setFillColorRGB(0, 0, 0)
            c.rect(xx*mm, yy*mm, w*mm, rh*mm); f = "B" if i == 0 else "F"; z = 6.6
            while pdfmetrics.stringWidth(t, f, z) > (w-1.6)*mm: z -= .2
            c.setFont(f, z); c.drawString((xx+.9)*mm, (yy+1.4)*mm, t); xx += w
    return y-(len(rows)+1)*rh-8

def sizes(v, no):
    out, prev = [], ""
    for q in v["rooms"]:
        if is_open(q): continue
        x0, z0, x1, z1 = faces(q); nm = {"C": "Хол (бо зина)" if no == 2 else "Зина (баста)"}.get(q[0], q[1])
        if q[1] == "Ванна": nm = f"Ванна ({prev})"
        if q[0] == "W": nm = "Анбори об " + ("чап" if x0 < 0 else "рост")
        prev = q[1]; out.append([nm, cm(x1-x0), cm(z1-z0), f"{(x1-x0)*(z1-z0):.2f}".replace(".", ",")])
    return out
frame("ҶАДВАЛҲО — ҳуҷраҳо, дарҳо, тирезаҳо")
for no, x in ((2, 11), (3, 152)):
    v = DATA[f"f{no}"]; y = table(x, 194, f"ОШЁНАИ {no} — ҳуҷраҳо (байни деворҳо)", ["Ҷой", "Дарозӣ", "Умқ", "м²"], [62, 23, 23, 23], sizes(v, no))
    y = table(x, y, "Дарҳо (сӯрохӣ)", ["№", "Байни", "Бар × баландӣ", "Аз девор"], [12, 68, 30, 21], doors[no])
    table(x, y, "Тирезаҳо", ["№", "Ҷой", "Бар × баландӣ", "Аз фарш"], [12, 68, 30, 21], wins[no])
c.showPage()

# ---------------- 3D pictures ----------------
frame("РАСМҲОИ 3D", "Рақамҳои расм бе ҳисоби девор; барои сохтан — варақҳои 1–5")
if len(sys.argv) > 2:
    for i, (f, t) in enumerate((("f2", "Ошёнаи 2"), ("f3", "Ошёнаи 3"), ("all", "Хона аз тарафи ҳавлӣ"), ("street", "Хона аз тарафи кӯча"))):
        x, y = (10+(i % 2)*139)*mm, (108-(i//2)*92)*mm
        c.drawImage(os.path.join(sys.argv[2], f + ".png"), x, y, 137*mm, 86*mm, preserveAspectRatio=True); c.setFont("B", 9); c.drawString(x+2*mm, y+87*mm, t)
c.showPage(); c.save()
