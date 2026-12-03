"""Kirigami models (fold, then cut).  The last step is not traced from the photo:
it is produced by unfolding the traced cutting template, so the result always
matches the template."""
import math
from diagram import Fig
from core import BG, shade, ground, pts as _pts


def clip_convex(subject, clip):
    """Sutherland-Hodgman: clip polygon to a convex polygon (any winding)."""
    def side(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    sign = 1 if side(clip[0], clip[1], clip[2]) > 0 else -1
    out = subject
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            ip, iq = sign * side(a, b, p) >= 0, sign * side(a, b, q) >= 0
            if iq:
                if not ip:
                    out.append(_inter(p, q, a, b))
                out.append(q)
            elif ip:
                out.append(_inter(p, q, a, b))
        if not out:
            break
    return out


def _inter(p, q, a, b):
    x1, y1, x2, y2 = p[0], p[1], q[0], q[1]
    x3, y3, x4, y4 = a[0], a[1], b[0], b[1]
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def template(f, wedge, holes):
    """cutting template drawn like the original: grey = cut away, white = paper kept"""
    f.paper(wedge, col=CUT, sh=True)
    for h in holes:
        c = clip_convex(h, wedge)
        if len(c) > 2:
            f.paper(c, col='#FFFFFF')
            f.gap(*(c + [c[0]]), w=2.4)


class Raw:
    def __init__(self, body): self.body = body
    def svg(self): return self.body


def unfold(wedge, holes, O, edge_ang, n, col, centre=(400, 450), radius=330, rot=0):
    """Repeat wedge-minus-holes 2n times around O (n rotations, each with its mirror)."""
    R = max(math.hypot(x - O[0], y - O[1]) for x, y in wedge)
    s = radius / R
    step = 360 / n
    d = ' '.join('M' + ' L'.join('%.1f,%.1f' % p for p in h) + ' Z' for h in holes)
    wd = 'M' + ' L'.join('%.1f,%.1f' % p for p in wedge) + ' Z'
    ox, oy = O
    piece = f'<path d="{d}" fill="{col}" clip-path="url(#wclip)"/>'
    crease = ''
    g = ''
    for k in range(n):
        rk = f'rotate({k * step:.3f} {ox} {oy})'
        mir = (f'translate({ox} {oy}) rotate({edge_ang:.3f}) scale(1 -1) rotate({-edge_ang:.3f}) translate({-ox} {-oy})')
        g += f'<g transform="{rk}">{piece}{crease}</g>'
        g += f'<g transform="{rk} {mir}"><path d="{d}" fill="{shade(col, 0.93)}" clip-path="url(#wclip)"/></g>'
    body = (f'<defs><clipPath id="wclip"><path d="{wd}"/></clipPath></defs>'
            + ground(centre[0], centre[1] + radius * 1.02, radius * 0.7, 20, 0.12)
            + f'<g filter="url(#tex)"><g filter="url(#sh)"><g transform="translate({centre[0]} {centre[1]}) rotate({rot}) scale({s:.4f}) '
              f'translate({-ox} {-oy})">{g}</g></g></g>')
    return body


CUT = '#D6D1C7'        # grey = part to cut away (as in the original template)
DIAG = '#C9C8CE'       # folding diagrams are drawn on grey paper, as in the originals
DIAG_A = '#E4E3E6'     # the double-sakura series is printed on a lighter grey

def traced_result(name, col, folds, box=(70, 120, 730, 760)):
    """Finished cut-out: outline vectorised from the original photo (data/<name>.json),
    redrawn as matte paper with the fold creases of the unfolded sheet."""
    import json, os
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', name + '.json')))
    xs = [x for p in d['polys'] for x, y in p]; ys = [y for p in d['polys'] for x, y in p]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    tx = (box[0] + box[2]) / 2 - s * (x0 + x1) / 2
    ty = (box[1] + box[3]) / 2 - s * (y0 + y1) / 2
    dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % (s * x + tx, s * y + ty) for x, y in p) + ' Z' for p in d['polys'])
    cx, cy = s * (x0 + x1) / 2 + tx, s * (y0 + y1) / 2 + ty
    R = max(x1 - x0, y1 - y0) * s * 0.75
    cr = ''.join(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + R * math.cos(math.radians(a)):.1f}" '
                 f'y2="{cy + R * math.sin(math.radians(a)):.1f}" stroke="#000" stroke-opacity="0.13" stroke-width="1.4"/>'
                 for a in folds)
    return (f'<defs><clipPath id="cut"><path d="{dd}" clip-rule="evenodd"/></clipPath></defs>'
            + ground(cx, box[3] + 4, (box[2] - box[0]) * 0.36, 18, 0.14)
            + f'<g filter="url(#sh)"><g filter="url(#tex)"><path d="{dd}" fill="{col}" fill-rule="evenodd" '
              f'stroke="{shade(col, 0.6)}" stroke-width="1.2"/><g clip-path="url(#cut)">{cr}</g></g></g>')


# ============================================================================ DOUBLE SAKURA
SAK = '#EE9DBB'        # sakura pink (one-colour paper)

SAK_DESC = {
    1: "Giấy vuông một màu. Gấp đôi theo đường chéo: nửa dưới lên trên → tam giác.",
    2: "Gấp đôi tam giác rồi mở ra để đánh dấu điểm giữa cạnh đáy.",
    3: "Gấp góc phải lên chạm đỉnh để đánh dấu điểm giữa cạnh phải, rồi mở ra.",
    4: "Gấp góc trái tới dấu trên cạnh phải để có thêm một dấu, rồi mở ra (cạnh phải chia 3).",
    5: "Gấp góc phải từ điểm giữa đáy lên theo dấu chia trên cạnh.",
    6: "Gấp phần bên trái chồng lên theo mép vừa gấp.",
    7: "Gấp phần bên phải sang trái chồng lên → hình nón hẹp nhiều lớp.",
    8: "Vẽ mẫu lên giấy đã gấp, cắt bỏ phần xám, giữ lại các dải màu.",
    9: "Mở giấy ra: được bông hoa anh đào kép.",
}

SAK_WEDGE = [(207, 383), (110, 68), (310, 45)]
SAK_HOLES = [
    [(132, 160), (143, 138), (154, 122), (170, 108), (184, 92), (190, 72), (198, 90), (214, 104), (240, 119), (259, 137),
     (271, 156), (274, 170), (262, 205), (252, 232), (244, 262), (236, 258), (243, 232), (252, 200), (258, 178), (252, 160),
     (238, 142), (214, 126), (198, 114), (190, 98), (182, 112), (166, 126), (155, 140), (150, 162), (133, 166)],
    [(170, 262), (176, 244), (188, 231), (203, 218), (214, 198), (222, 178), (230, 198), (240, 214), (250, 232), (244, 262),
     (238, 250), (230, 236), (222, 222), (216, 204), (210, 220), (198, 233), (190, 246), (186, 268), (190, 292), (198, 318),
     (204, 345), (208, 383), (200, 360), (190, 330), (180, 300)],
    [(226 + 12 * math.cos(a / 10 * math.pi), 290 + 12 * math.sin(a / 10 * math.pi)) for a in range(20)],
    [(219, 296), (229, 298), (210, 383), (205, 383)],
]


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _refl(p, a, b):
    """mirror point p in the line a-b"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    fx, fy = a[0] + t * dx, a[1] + t * dy
    return (2 * fx - p[0], 2 * fy - p[1])


def _bisect(c, p, q):
    """a point on the bisector of angle p-c-q"""
    u = [(p[i] - c[i]) / math.dist(p, c) for i in (0, 1)]
    v = [(q[i] - c[i]) / math.dist(q, c) for i in (0, 1)]
    return (c[0] + (u[0] + v[0]) * 100, c[1] + (u[1] + v[1]) * 100)


def _split(poly, a, b):
    """split polygon by the line a-b -> (left part, right part) as seen walking from a to b"""
    def side(p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    out = ([], [])
    for j in range(len(poly)):
        p, q = poly[j - 1], poly[j]
        sp, sq = side(p), side(q)
        if (sp < 0) != (sq < 0) and abs(sp - sq) > 1e-9:
            x = _inter(p, q, a, b)
            out[0].append(x); out[1].append(x)
        out[0 if sq < 0 else 1].append(q)
    return out


def double_sakura():
    F = []
    f = Fig(DIAG_A)
    f.ghost([(27, 213), (197, 383), (362, 213)])
    f.paper([(27, 213), (200, 48), (362, 213)], 'f', sh=True)
    f.edge((32, 207), (195, 47))
    f.arrow((198, 248), (183, 225), (198, 203))
    F.append(f)

    f = Fig(DIAG_A)
    f.ghost([(207, 22), (375, 190), (207, 190)])
    f.paper([(37, 188), (207, 22), (207, 188)], 'f', sh=True)
    f.valley((207, 140), (207, 188))
    f.arrow((230, 103), (212, 86), (183, 102))
    f.paper([(40, 388), (207, 218), (375, 388)], 'f', sh=True)
    f.tick((207, 358), (207, 386))
    f.arrow((195, 330), (216, 310), (240, 326))
    F.append(f)

    # steps 3-7: exact fold geometry (crease = mirror line), so every layer meets its neighbours
    # step 3: fold the right corner R up onto the apex A (crease from the base centre C), unfold
    L, A, R, C = (40, 188), (209, 19), (378, 188), (209, 188)
    M = _mid(A, R)
    f = Fig(DIAG_A)
    f.ghost([C, M, R])
    f.paper([L, A, M, C], 'f', sh=True)
    f.paper([C, A, M], 'f', k=0.93, sh=True)
    f.arrow((292, 130), (284, 99), (260, 97))
    f.paper([(40, 388), (207, 215), (378, 388)], 'f', sh=True)
    f.tick((207, 355), (207, 386)); f.tick((272, 318), (292, 298))
    f.arrow((280, 275), (306, 282), (312, 305))
    F.append(f)

    # step 4: fold the apex A down onto that mark M (crease parallel to the left edge), unfold
    L, A, R = (38, 193), (207, 24), (376, 193)
    M = _mid(A, R)
    E = _mid(A, M)                                  # crease meets the right edge here
    k = E[0] + E[1]                                 # crease: x + y = k
    N = (k - L[1], L[1])                            # crease meets the base here
    fl = [N, E] + [_refl(p, N, E) for p in (A, L)]  # the folded flap: A -> M, L -> below the base
    f = Fig(DIAG_A)
    f.ghost([L, A, E, N])
    f.paper([N, E, R], 'f', sh=True)
    f.paper(fl, 'f', k=0.93, sh=True)
    f.arrow((248, 45), (283, 52), (288, 77))
    f.paper([(42, 388), (213, 218), (380, 388)], 'f', sh=True)
    f.tick((213, 363), (213, 386)); f.tick((238, 285), (252, 270)); f.tick((275, 327), (292, 310))
    f.arrow((285, 270), (276, 242), (252, 240))
    F.append(f)

    # step 5: fold the right corner R up from C so that the base edge C-R lies on the line C-P
    L, A, R, C = (32, 290), (200, 122), (368, 290), (200, 290)
    P = _mid(A, _mid(A, R))                         # mark from step 4
    Q = _inter(C, _bisect(C, R, P), A, R)          # crease C-Q meets the right edge
    R1 = _refl(R, C, Q)
    base = [L, A, Q, C]
    flap5 = [C, R1, Q]
    f = Fig(DIAG_A)
    f.ghost([C, Q, R])
    f.paper(base, 'f', sh=True)
    f.paper(flap5, 'f', k=0.93, sh=True)
    f.tick((200, 268), (200, 290)); f.tick((226, 180), (244, 162))
    f.arrow((264, 266), (284, 240), (262, 210))
    F.append(f)

    # step 6: fold the left part over along C-K so that the base edge C-L lies on C-Q
    K = _inter(C, _bisect(C, L, Q), L, A)
    L1 = _refl(L, C, K)
    flap6 = [C, K, L1]
    f = Fig(DIAG_A)
    f.ghost([L, K, C])
    f.paper([K, A, Q, C], 'f', k=0.9, sh=True)
    f.paper(flap5, 'f', k=0.93, sh=True)
    f.paper(flap6, 'f', sh=True)
    f.arrow((160, 242), (162, 208), (194, 204))
    F.append(f)

    # step 7: fold the right part over to the left -> narrow cone (traced from the original drawing)
    C7 = (186, 367)
    RP = (274, 120)                                                         # right peak; fold line RP-C7
    T = (RP[0] + (C7[0] - RP[0]) * (167 - RP[1]) / (C7[1] - RP[1]), 167)   # front-flap corner, on the fold line
    FL = (143, 178)                                                         # front-flap left corner
    f = Fig(DIAG_A)
    f.ghost([T, (349, 261), C7])                                            # where the right part was (starts on the fold)
    f.paper([(115, 123), (150, 141), (190, 102), (228, 141), RP, C7, FL], 'f', k=0.95, sh=True)
    f.paper([(115, 123), (189, 159), FL], 'f', k=0.98, sh=True)
    f.paper([FL, RP, T], 'f', k=0.98, sh=True)
    f.paper([FL, T, C7], 'f', sh=True)                                      # the flap just folded over
    f.dotline((FL[0] - 4, FL[1] + 4), (C7[0] - 2, C7[1] - 8))              # edges of the layers behind
    f.arrow((248, 278), (240, 243), (196, 230))
    F.append(f)

    # step 8: cutting template, vectorised from the original drawing
    import kirigami2
    F.append(kirigami2.template_fig('double_sakura_8', dots=(), smooth=3, kept_w=2.6,
                                    scissors=((318, 205), 200, 1.9)))

    a1 = math.degrees(math.atan2(68 - 383, 110 - 207))
    F.append(Raw(traced_result('double_sakura_9', SAK, [-90 + 36 * i for i in range(10)])))
    return F


# ============================================================================ DIRECTIONS
DIR = '#3B404C'        # charcoal (one-colour paper)

DIR_DESC = {
    1: "Giấy vuông một màu. Gấp đôi theo đường chéo: nửa dưới lên trên.",
    2: "Gấp đôi tam giác: nửa phải sang trái.",
    3: "Gấp đôi lần nữa (nửa phải sang trái) → tam giác nhỏ 8 lớp.",
    4: "Vẽ mẫu, cắt bỏ phần xám, giữ lại dải màu; đường chấm là các mép gấp.",
    5: "Mở giấy ra: được hoa văn 8 mũi tên chỉ hướng.",
}

DIR_WEDGE = [(95, 90), (450, 90), (450, 455)]
DIR_HOLES = [[(128, 123), (318, 143), (332, 160), (325, 178), (285, 222), (283, 240), (293, 256), (358, 322), (378, 336),
              (396, 330), (400, 300), (400, 256), (375, 253), (338, 250), (323, 240), (328, 224), (452, 116), (452, 142),
              (445, 145), (385, 215), (430, 218), (430, 330), (422, 355), (400, 368), (366, 371), (360, 378), (238, 250), (245, 240), (248, 215),
              (258, 198), (278, 180), (162, 157), (156, 164), (122, 129)]]


def directions():
    F = []
    f = Fig(DIAG)
    f.ghost([(18, 268), (265, 515), (510, 268)])
    f.paper([(18, 268), (265, 20), (510, 268)], 'f', sh=True)
    f.edge((14, 262), (260, 16))
    f.arrow((275, 310), (254, 282), (272, 243))
    F.append(f)

    f = Fig(DIAG)
    f.ghost([(265, 95), (515, 343), (270, 343)])
    f.paper([(25, 335), (265, 95), (270, 343)], 'f', sh=True)
    f.arrow((312, 255), (292, 230), (245, 255))
    F.append(f)

    f = Fig(DIAG)
    f.ghost([(270, 180), (515, 180), (268, 428)])
    f.paper([(18, 180), (268, 428), (45, 172)], 'f', k=0.8, sh=True)
    f.paper([(45, 170), (270, 180), (268, 428)], 'f', sh=True)
    f.arrow((312, 292), (288, 264), (245, 290))
    F.append(f)

    f = Fig(DIAG)
    template(f, DIR_WEDGE, DIR_HOLES)
    f.scissors((470, 470), 135)
    f.dotline((95, 90), (450, 90)); f.dotline((95, 90), (450, 455)); f.dotline((450, 90), (450, 455))
    F.append(f)

    F.append(Raw(traced_result('directions_5', DIR, [45 * i for i in range(8)])))
    return F
