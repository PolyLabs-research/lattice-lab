"""Small, decorative SVG schematics for the experiments shelf. No external assets."""

from math import cos, sin, tau

BLUE = "var(--trace)"
GOLD = "var(--spark)"
DIM = "var(--ghost)"
BASE = "var(--field)"


def dot(x, y, r=3, color=BLUE):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>'


def rect(x, y, w, h, color=BLUE, radius=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>'


def path(d, color=BLUE, stroke=1.6, dashed=False):
    dash = ' stroke-dasharray="4 5"' if dashed else ""
    return f'<path d="{d}" stroke="{color}" stroke-width="{stroke}"{dash}/>'


def line(points, *args):
    return path("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in points), *args)


def ring(n, radius, phase=0, x=160, y=72):
    angles = (phase + k * tau / n for k in range(n))
    return [(x + radius * cos(a), y + radius * sin(a)) for a in angles]


def gauges():
    # The opening view has no known links. Keep the first response a surprise.
    marks = []
    for index, x in enumerate([48, 145, 242, 339, 436, 558, 655]):
        side = -1 if index < 5 else 1
        colour = BLUE if side < 0 else GOLD
        name = f"A{index+1}" if side < 0 else f"B{index-4}"
        marks.extend([
            path(f"M{x} 107v50", DIM, 2, True),
            f'<circle cx="{x}" cy="65" r="42" fill="{BASE}" stroke="{colour}" stroke-opacity=".52" stroke-width="2"/>',
            f'<path d="M{x-33} 66a33 33 0 0 1 66 0" stroke="{colour}" stroke-width="7" stroke-linecap="butt" stroke-dasharray="2.2 5"/>',
            path(f"M{x} 64l{side*24} -16", colour, 4),
            dot(x, 64, 6, colour), dot(x, 64, 2.5, BASE),
            f'<text x="{x}" y="94" fill="{colour}" font-size="20">{name}</text>',
            f'<text x="{x}" y="181" font-size="27" fill="{colour}">?</text>',
        ])
    return "".join(marks)


def missing_line():
    points = ring(13, 58, -tau / 4)
    parts = []
    for i in range(13):
        edge = [points[(i + k) % 13] for k in (0, 1, 3, 9, 0)]
        parts.append(line(edge, DIM if i else GOLD, 1 if i else 2, not i))
    parts.extend(dot(x, y, 3.7, GOLD if i in (0, 1, 3, 9) else BLUE) for i, (x, y) in enumerate(points))
    return "".join(parts)


def waves():
    curves = [path("M25 72H295", DIM, 1, True)]
    for w, colour in [(7, BLUE), (9, GOLD)]:
        points = [(23 + 274*i/192, 72 - 39*sin(tau*w*i/192)) for i in range(193)]
        curves.append(line(points, colour, 1.8))
    return "".join(curves)


def board(kind):
    if kind == "glider":
        motif = [(1,0), (2,1), (0,2), (1,2), (2,2)]
        return (path("M66 42L247 101", DIM, 2, True)
                + "".join(rect(30 + 66*k + 16*x, 18 + 19*k + 16*y, 14, 14, c)
                          for k,c in enumerate([DIM, DIM, BLUE, GOLD]) for x,y in motif))
    if kind == "parity":
        # Successive XOR rows from one seed, with the central hole preserved.
        return "".join(rect(156 + (2*x-y)*10, 19+y*10, 8, 8, BLUE if y < 8 else GOLD, 1)
                       for y in range(11) for x in range(y+1) if x & y == x)
    if kind == "checks":
        left = [(2, 1), (5, 3), (5, 4)]
        right = [(3, 2), (6, 1), (9, 4)]
        return "".join(rect(20 + 150*k + 11*x, 40 + 11*y, 9, 9,
                            c if (x, y) in marks else DIM, 1)
                       for k, (c, marks) in enumerate([(BLUE, left), (GOLD, right)])
                       for y in range(6) for x in range(12))
    # Rotational symmetry evokes the order map, without representing a measured value.
    cells = []
    for y in range(-6,7):
        for x in range(-6,7):
            tone = (x*x + y*y) % 7
            cells.append(rect(156+x*9, 68+y*9, 7, 7, [GOLD, BLUE, DIM, DIM, BLUE, DIM, GOLD][tone], 1))
    return "".join(cells)


def cube():
    p = [(96, 50), (176, 50), (96, 124), (176, 124), (143, 20), (223, 20), (143, 94), (223, 94)]
    edges = [line([point, p[i+k]], BLUE) for i, point in enumerate(p) for k in (1,2,4) if not i & k]
    for a, b in [(0,3),(0,5),(0,6),(3,5),(3,6),(5,6)]:
        edges.append(line([p[a], p[b]], GOLD, 1.5, True))
    return "".join(edges + [dot(x, y, 5, GOLD if i in (0,3,5,6) else BLUE) for i,(x,y) in enumerate(p)])


def solid():
    p = ring(10, 58, tau / 20)
    q = ring(10, 34, 0)
    edges = [line(p+[p[0]]), line(q+[q[0]], GOLD)]
    for i in range(10):
        edges.extend([line([p[i-1], q[i], p[i]], BLUE, 1.2), line([q[i],q[(i+3)%10]], DIM, 1)])
    return "".join(edges + [dot(x, y, 3.2) for x, y in p])


def cell():
    strands = []
    for i in range(22):
        a = i*tau/22
        x, y = 160 + 61*cos(a), 72 + 32*sin(a)
        dx, dy = 34*cos(a), 22*sin(a)
        strands.append(path(f"M{x:.1f},{y:.1f}q{dx:.1f},{dy:.1f} {dx+dy*.5:.1f},{dy-dx*.21:.1f}",
                            GOLD if i in (1,2,3,4) else BLUE, 2.5))
    inner = ring(8, 18)
    return ('<ellipse cx="160" cy="72" rx="61" ry="32" stroke="var(--trace)" stroke-width="2"/>'
            + "".join(strands) + "".join(line([v, inner[i-3]], DIM, 1.4) for i,v in enumerate(inner))
            + "".join(dot(x,y,3.4,GOLD) for x,y in inner))


def chart(key):
    if key == "line":
        return missing_line()
    if key == "waves":
        return waves()
    if key in ("glider", "parity", "checks", "atlas"):
        return board(key)
    if key == "stamps":
        return (path("M160 19v106", DIM, 1, True)
                + "".join(rect(47+142*k+30*x,28+30*y,27,27,GOLD if ((y == 0) if k else x == 1) else BLUE)
                          for k in range(2) for x,y in [(0,0),(1,0),(2,0),(1,1),(1,2)]))
    if key == "solid":
        return solid()
    if key == "cell":
        return cell()
    if key == "cube":
        return cube()
    if key == "turn":
        return (path("M111 100a56 56 0 1 1 98 0l-2-15m2 15 13-6", BLUE, 2)
                + path("M120 54a44 44 0 1 0 80 0l14 9m-14-9-3 16", GOLD, 2)
                + path("M160 107V37M126 72H194", DIM, 1.2, True)
                + path("M160 72l24 -26", GOLD, 3) + dot(160,72,5))
    if key == "walk":
        lower = (11,17,29,41,59)
        rows = [f'<text x="{52+54*i}" y="{114-76*side}" fill="{c}">{n+2*side}</text>'
                for i,n in enumerate(lower) for side,c in enumerate((BLUE,GOLD))]
        route = [(52+54*i, 57 if high else 87) for i, high in enumerate((0,1,1,0,1))]
        return "".join(rows) + line(route) + "".join(dot(x,y,5,GOLD if y==57 else BLUE) for x,y in route)
    if key == "digits":
        nodes = ring(10, 55)
        return ("".join(line([nodes[i],nodes[(i*i)%10]],DIM,1.6) for i in range(10))
                + "".join(dot(x,y,11,BASE) + f'<text x="{x:.1f}" y="{y+6:.1f}" fill="{BLUE if i%3 else GOLD}">{i}</text>'
                          for i,(x,y) in enumerate(nodes)))
    if key == "quote":
        return (path("M134 38H66v71h180V87", DIM, 1.6)
                + "".join(rect(88, y, w, 6, c) for y,w,c in [(55,112,BLUE),(72,163,DIM),(89,88,GOLD)])
                + f'<text x="226" y="86" fill="{GOLD}" font-size="87" font-family="serif">”</text>')
    if key == "bank":
        return ("".join(rect(56,25+n*27,20,16, GOLD if n==2 else DIM) + rect(86,30+n*27,90+n%2*20,6,BLUE if n!=2 else GOLD)
                        for n in range(4))
                + dot(219,74,33,BASE) + path("M187 74a32 32 0 1 1 64 0a32 32 0 1 1-64 0M242 97l25 22",BLUE,3)
                + f'<text x="219" y="83" font-size="26" fill="{GOLD}">£</text>')
    raise ValueError(key)


def illustration(key):
    size = "703 207" if key == "gauges" else "320 144"
    contents = gauges() if key == "gauges" else chart(key)
    return (f'<div aria-hidden="true" class="series-art"><svg viewBox="0 0 {size}" fill="none" '
            f'text-anchor="middle" stroke-linecap="round" stroke-linejoin="round">{contents}</svg></div>')
