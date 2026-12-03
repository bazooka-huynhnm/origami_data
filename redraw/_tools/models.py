"""Assembly steps (9-20) for each model + model registry."""
import math
from core import *
from engine import Camera, Ovoid, blade, rosette, ucol, norm, add, mul

# =========================================================================== POKEBALL 3D
PB_K = 6                     # band row (black) that holds the white button
PB_TH = [30 + i * 11.6 for i in range(12)]
PB_N = 24


def pb_colour(i, d):
    k = PB_K
    if i < k - 1:
        return 'white'
    if i == k - 1:
        return 'black' if abs(d) < 0.6 else 'white'
    if i == k:
        return 'white' if abs(d) < 0.4 else 'black'
    if i == k + 1:
        return 'black' if abs(d) < 0.6 else 'red'
    return 'red'


def pb_exists(state):
    k = PB_K
    def f(i, d):
        if state == 13: return i <= k - 1
        if state == 14: return i <= k - 1 or (i == k and abs(d) < 1.1)
        if state in (15, 16): return i <= k - 1 or (i == k and abs(d) < 1.1) or (i == k + 1 and abs(d) < 0.6)
        if state == 17: return i <= k or (i == k + 1 and abs(d) < 0.6)
        if state == 18: return i <= k + 1
        if state == 19: return i <= k + 3
        return True
    return f


def pb_ball(state, axis, ref, centre=(0, 0, 0), closed=False):
    return Ovoid(1.0, 1.0, PB_TH, PB_N, list(centre), axis, ref, pb_exists(state), pb_colour,
                 closed=closed, kw=1.1, kh=0.78)


PB_DESC = {
    9: "Ghép mảnh: cắm 2 mũi của mỗi mảnh vào 2 túi của 2 mảnh hàng dưới, so le nhau như xếp gạch.",
    10: "Tiếp tục ghép thành chuỗi 2 hàng cong dần thành vòng cung.",
    11: "Nối kín chuỗi thành vòng tròn (2 hàng), mũi nhọn hướng ra ngoài.",
    12: "Thêm các hàng trắng tiếp theo, vòng tròn lớn dần thành đế.",
    13: "Đẩy vòng thành hình chén; hàng trên cùng gắn 2 mảnh đen sát nhau (chỗ sẽ làm nút bấm).",
    14: "Hàng kế tiếp: gắn đen – trắng – đen, mảnh trắng nằm giữa 2 mảnh đen phía dưới.",
    15: "Gắn thêm 2 mảnh đen phía trên ôm lấy mảnh trắng (nút bấm).",
    16: "Nhìn chính diện: nút trắng được bao quanh bởi các mảnh đen.",
    17: "Hoàn thành hàng đen vòng quanh quả bóng (giữ mảnh trắng ở giữa).",
    18: "Hàng tiếp theo dùng mảnh đỏ, riêng 2 mảnh phía trên nút vẫn là đen.",
    19: "Thêm các hàng đỏ, thu nhỏ dần miệng để bo tròn quả bóng.",
    20: "Hoàn thành Pokeball: nửa trên đỏ, đai đen, nút trắng, nửa dưới trắng.",
}


def pokeball():
    out = {}
    W_ = 'white'
    # 9 ── start: first unit + three units fanned out
    s = ground(470, 640, 210, 22, 0.18)
    g = blade((470, 612), (395, 222), 118, W_, 0.97)
    for base, tip, f in [((560, 590), (628, 214), 0.9), ((586, 600), (742, 292), 0.86), ((600, 612), (752, 420), 0.8)]:
        g += blade(base, tip, 36, W_, f, notch=True)
    g += blade((540, 615), (476, 300), 40, W_, 1.0, notch=True)
    s += f'<g filter="url(#tex)"><g filter="url(#sh)">{g}</g></g>'
    out[9] = s

    # 10 ── chain growing in an arc (two rows)
    O = (210, 470)
    inner, outer = '', ''
    angs_out = [-62, -44, -26, -8, 10, 28, 46]
    for k, a in enumerate(angs_out):
        r = math.radians(a)
        base = (O[0] + 190 * math.cos(r), O[1] + 190 * math.sin(r))
        tip = (O[0] + (420 - abs(a - 0) * 0.6) * math.cos(r), O[1] + (420 - abs(a) * 0.6) * math.sin(r))
        outer += blade(base, tip, 38, W_, 0.82 + 0.15 * math.cos(r + 1.0), notch=True)
    for a in [-53, -35, -17, 1, 19, 37]:
        r = math.radians(a)
        base = (O[0] + 120 * math.cos(r), O[1] + 120 * math.sin(r))
        tip = (O[0] + 250 * math.cos(r), O[1] + 250 * math.sin(r))
        inner += blade(base, tip, 34, W_, 0.72, notch=True)
    s = ground(430, 700, 190, 20, 0.16)
    s += f'<g filter="url(#tex)"><g filter="url(#sh)">{inner}</g><g filter="url(#sh)">{outer}</g></g>'
    out[10] = s

    # 11 ── closed ring seen from above
    c = (400, 430)
    s = ground(400, 470, 280, 40, 0.14)
    ro = rosette(c, [(10, 34, 118, 0, False), (10, 90, 262, 0.5, True)], W_)
    s += f'<g filter="url(#tex)"><circle cx="{c[0]}" cy="{c[1]}" r="36" fill="#3B342C"/>{ro}</g>'
    s += f'<circle cx="{c[0]}" cy="{c[1]}" r="16" fill="#1E1A16"/>'
    out[11] = s

    # 12 ── more rows: the base grows
    s = ground(400, 470, 320, 44, 0.14)
    ro = rosette(c, [(22, 42, 128, 0, False), (22, 104, 200, 0.5, False), (22, 172, 268, 0, False),
                     (22, 236, 330, 0.5, True)], W_, squash=0.97)
    s += f'<g filter="url(#tex)"><circle cx="{c[0]}" cy="{c[1]}" r="46" fill="#3B342C"/>{ro}</g>'
    s += f'<circle cx="{c[0]}" cy="{c[1]}" r="18" fill="#1E1A16"/>'
    out[12] = s

    # 13-15 ── bowl lying on its side, opening to the right; black units start the button
    for st, ref, yaw in [(13, [0.05, 0.62, 0.78], 24), (14, [0.0, 0.3, 0.95], 28), (15, [0.0, 0.15, 0.99], 32)]:
        cam = Camera(400, 420, 235, yaw=yaw, pitch=8)
        ball = pb_ball(st, [1, 0.12, 0.0], ref, centre=(-0.35, 0, 0))
        s = ground(380, 690, 230, 26, 0.18)
        s += f'<g filter="url(#tex)">{ball.svg(cam)}</g>'
        out[st] = s

    # 16-19 ── bowl standing, button facing us
    for st, pitch, yaw, sc, cy in [(16, 4, 0, 250, 470), (17, 6, 14, 250, 470), (18, 6, -8, 250, 460), (19, 9, 6, 255, 440)]:
        cam = Camera(400, cy, sc, yaw=yaw, pitch=pitch)
        ball = pb_ball(st, [0, 1, 0], [0, 0, 1])
        s = ground(400, cy + 250, 240, 26, 0.2)
        s += f'<g filter="url(#tex)">{ball.svg(cam)}</g>'
        out[st] = s

    # 20 ── finished ball, slightly turned
    cam = Camera(400, 410, 270, yaw=-16, pitch=16, roll=-8)
    ball = pb_ball(20, [0, 1, 0], [-0.25, 0.0, 1], closed=True)
    s = ground(400, 700, 250, 28, 0.22)
    s += f'<g filter="url(#tex)">{ball.svg(cam)}</g>'
    out[20] = s
    return out


# =========================================================================== SPIDER 3D
SP_TH = [22 + i * 9.0 for i in range(16)]
SP_N = 30
SP_MID = 7


def sp_colour(i, d):
    k = abs(i - SP_MID)
    if k <= 3 and abs(d) <= 0.55 + 0.8 * k:
        return 'red'
    return 'black'


def sp_abdomen(centre, axis, ref, exists=None, closed=True):
    return Ovoid(1.3, 0.95, SP_TH, SP_N, list(centre), axis, ref, exists, sp_colour, closed=closed, kw=1.08, kh=0.8,
                 cap_start=closed)


def sp_head(centre, axis, ref):
    th = [48 + i * 13 for i in range(9)]
    return Ovoid(0.62, 0.58, th, 22, list(centre), axis, ref, None, lambda i, d: 'black', closed=False,
                 kw=1.1, kh=0.8, cap_start=True)


def fangs(cam, centre, axis, length=70):
    """Short pointed units sticking out at the front of the head (chelicerae)."""
    (fx, fy), _ = cam.proj(add(centre, mul(axis, 0.5)))
    (gx, gy), _ = cam.proj(add(centre, mul(axis, 0.9)))
    a0 = math.atan2(gy - fy, gx - fx)
    s = ''
    for da, L in [(-0.5, 0.75), (-0.18, 1.0), (0.18, 1.0), (0.5, 0.75)]:
        a = a0 + da
        b = (fx + math.cos(a) * 8, fy + math.sin(a) * 8)
        t = (fx + math.cos(a) * length * L, fy + math.sin(a) * length * L)
        s += blade(b, t, 13, 'black', 0.95)
    return f'<g filter="url(#shs)">{s}</g>'


def leg_arch(root, ang, reach, h, drop):
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    return [root, (root[0] + d[0] * reach * 0.2, root[1] + d[1] * reach * 0.2 - h),
            (root[0] + d[0] * reach * 0.85, root[1] + d[1] * reach * 0.85 - h * 0.9),
            (root[0] + d[0] * reach, root[1] + d[1] * reach + drop)]


def leg(pts_, n, w0, w1, f=1.0):
    """A leg = single column of stacked units along a cubic curve; serrated top edge."""
    p0, p1, p2, p3 = pts_
    def B(t):
        u = 1 - t
        return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])
    P = [B(k / n) for k in range(n + 1)]
    s = ''
    for k in range(n):
        a, b = P[k], P[k + 1]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1; tx, ty = tx / L, ty / L
        nx, ny = -ty, tx
        if ny > 0:  # keep the serrated side on top of the curve
            nx, ny = -nx, -ny
        w = w0 + (w1 - w0) * k / n
        w2 = w0 + (w1 - w0) * (k + 1) / n
        A = (a[0] + nx * w, a[1] + ny * w)
        T = (b[0] + nx * w2 * 1.25 + tx * L * 0.55, b[1] + ny * w2 * 1.25 + ty * L * 0.55)
        C = (b[0] - nx * w2, b[1] - ny * w2)
        D = (a[0] - nx * w, a[1] - ny * w)
        Mb = (b[0] + tx * L * 0.3, b[1] + ty * L * 0.3)
        top = ucol('black', 0.95 * f); low = ucol('black', 0.5 * f)
        s += poly([A, T, Mb, C, D], low, '#111318', 0.9)
        s += poly([A, T, Mb, (a[0] + tx * L * 0.25, a[1] + ty * L * 0.25)], top)
        s += line((a[0] + nx * w * 0.2, a[1] + ny * w * 0.2), Mb, '#15171C', 0.8, 'opacity="0.8"')
    return f'<g filter="url(#shs)">{s}</g>'


SP_DESC = {
    9: "Ghép các mảnh đen thành chuỗi: 2 mũi của mảnh trên cắm vào túi của 2 mảnh dưới.",
    10: "Nối thành vòng nhỏ đầu tiên, các mũi xoè ra như chong chóng.",
    11: "Thêm hàng: vòng lớn dần, mũi nhọn hướng ra ngoài.",
    12: "Tiếp tục thêm hàng đen, vòng tròn rộng ra.",
    13: "Đủ số hàng cho đáy bụng nhện, vòng tròn lớn dày đặc.",
    14: "Dựng thành hình chén; các hàng trên ở mặt trước dùng mảnh đỏ (nửa hình đồng hồ cát).",
    15: "Hoàn thành phần bụng hình bầu dục, hoa văn đỏ hình đồng hồ cát ở mặt trên.",
    16: "Ghép phần đầu nhỏ hơn nối vào phía trước bụng, đầu có các mũi nhọn làm răng nanh.",
    17: "Nhìn nghiêng: thân gồm bụng lớn và đầu thon nhọn phía trước.",
    18: "Ghép 8 chân: mỗi chân là một chuỗi mảnh xếp chồng, uốn cong.",
    19: "Gắn 4 chân mỗi bên vào phần đầu – ngực.",
    20: "Hoàn thành nhện góa phụ đen với hoa văn đồng hồ cát đỏ.",
}


def spider():
    out = {}
    B = 'black'
    # 9 ── first units fanned out
    s = ground(430, 700, 230, 22, 0.2)
    g = ''
    base0 = (262, 664)
    for k, (ang, L, wb) in enumerate([(-104, 430, 40), (-80, 470, 40), (-62, 450, 38), (-45, 440, 37),
                                      (-28, 440, 36), (-6, 430, 40)]):
        r = math.radians(ang)
        b = (base0[0] + 30 * k, base0[1] - 6 * k + (12 if k == 5 else 0))
        t = (b[0] + 0.88 * L * math.cos(r), b[1] + 0.88 * L * math.sin(r))
        g += blade(b, t, wb, B, 0.9 - 0.04 * k, notch=True)
    s += f'<g filter="url(#tex)"><g filter="url(#sh)">{g}</g></g>'
    out[9] = s

    # 10 ── first small ring: pinwheel of 3 units
    c = (410, 440)
    s = ground(410, 650, 230, 22, 0.18)
    g = ''
    for k, ang in enumerate([-128, -8, 112]):
        for da, L in [(-11, 330), (11, 300)]:
            r = math.radians(ang + da)
            b = (c[0] + 34 * math.cos(r), c[1] + 34 * math.sin(r))
            t = (c[0] + L * math.cos(r), c[1] + L * math.sin(r))
            g += blade(b, t, 34, B, 0.8 + 0.18 * math.cos(r + 2.2))
    hub = ''.join(blade((c[0], c[1]), (c[0] + 60 * math.cos(math.radians(a)), c[1] + 60 * math.sin(math.radians(a))),
                        22, B, 0.7) for a in (-70, 50, 170))
    s += f'<g filter="url(#tex)"><g filter="url(#sh)">{hub}{g}</g></g>'
    out[10] = s

    c = (400, 430)
    # 11-13 ── ring grows
    for st, rows, gr in [
        (11, [(8, 26, 100, 0, False), (8, 70, 330, 0.5, True)], 300),
        (12, [(12, 34, 116, 0, False), (12, 92, 196, 0.5, False), (12, 165, 345, 0, True)], 330),
        (13, [(15, 38, 110, 0, False), (15, 88, 168, 0.5, False), (30, 145, 226, 0, False),
              (30, 202, 282, 0.5, False), (30, 258, 352, 0, True)], 345),
    ]:
        s = ground(400, 470, gr, 44, 0.16)
        s += f'<g filter="url(#tex)"><circle cx="{c[0]}" cy="{c[1]}" r="30" fill="#14161B"/>{rosette(c, rows, B)}</g>'
        out[st] = s

    # 14 ── bowl (abdomen half) with the red pattern starting at the front-top
    cam = Camera(400, 450, 235, yaw=0, pitch=6)
    ab = sp_abdomen([0, 0, 0], [0, 1, 0], [0, 0, 1], exists=lambda i, d: i <= SP_MID, closed=False)
    s = ground(400, 700, 250, 24, 0.2) + f'<g filter="url(#tex)">{ab.svg(cam)}</g>'
    out[14] = s

    # 15 ── finished abdomen (closed oval), red hourglass on top
    cam = Camera(400, 440, 230, yaw=0, pitch=38)
    ab = sp_abdomen([0, 0, 0], [0.92, 0.0, -0.38], [0.15, 1, 0.55])
    s = ground(400, 610, 300, 40, 0.22) + f'<g filter="url(#tex)">{ab.svg(cam)}</g>'
    out[15] = s

    # 16-17 ── head attached in front of the abdomen
    for st, axis, up, cam in [
        (16, [0.94, 0.05, -0.33], [0, 1, 0.2], Camera(320, 440, 170, yaw=0, pitch=28)),
        (17, [0.93, -0.36, 0.1], [0.2, 1, 0.3], Camera(310, 380, 165, yaw=-14, pitch=8)),
    ]:
        ax = norm(axis)
        ab = sp_abdomen([0, 0, 0], ax, up)
        hc = mul(ax, 1.3 + 0.32)
        hd = sp_head(hc, ax, up)
        s = ground(430, 640, 330, 34, 0.2)
        s += f'<g filter="url(#tex)">{ab.svg(cam)}{hd.svg(cam)}{fangs(cam, hc, ax)}</g>'
        out[st] = s

    # 18 ── eight legs made, laid next to the body
    s = ground(420, 730, 300, 30, 0.2)
    legs = ''
    for k in range(8):
        x0 = 92 + k * 74
        legs += leg([(x0, 470), (x0 - 24, 330), (x0 + 30, 200), (x0 + 120, 176)], 18, 15, 10, 0.95)
    cam = Camera(430, 600, 120, yaw=0, pitch=30)
    ax = norm([0.94, 0.0, -0.3]); up = [0, 1, 0.25]
    body = (sp_abdomen([0, 0, 0], ax, up).svg(cam) + sp_head(mul(ax, 1.62), ax, up).svg(cam) +
            fangs(cam, mul(ax, 1.62), ax, 34))
    s += f'<g filter="url(#tex)">{legs}{body}</g>'
    out[18] = s

    # 19-20 ── legs attached, finished spider (4 legs each side, attached to the head-thorax)
    def arch(R, E, h):
        return [R, (R[0] + (E[0] - R[0]) * 0.12, R[1] + (E[1] - R[1]) * 0.12 - h),
                (R[0] + (E[0] - R[0]) * 0.78, R[1] + (E[1] - R[1]) * 0.78 - h * 0.85), E]
    for st, yaw, scale, cxy, dx in [(19, 0, 132, (300, 530), 0), (20, -8, 138, (310, 520), 12)]:
        cam = Camera(cxy[0], cxy[1], scale, yaw=yaw, pitch=38)
        ax = norm([0.72, 0.0, -0.69]); up = [0.45, 0.75, 0.75]
        hc = mul(ax, 1.62)
        (hx, hy), _ = cam.proj(hc)
        R = (hx - 4, hy + 8)
        far = ''.join(leg(arch(R, (E[0] + dx, E[1]), 120), 18, 14, 8, 0.78)
                      for E in [(700, 200), (540, 140), (330, 175), (130, 330)])
        near = ''.join(leg(arch(R, (E[0] + dx, E[1]), 150), 20, 19, 10, 1.0)
                       for E in [(770, 400), (750, 575), (650, 690), (530, 728)])
        ab = sp_abdomen([0, 0, 0], ax, up)
        hd = sp_head(hc, ax, up)
        s = ground(430, 690, 340, 46, 0.2)
        s += f'<g filter="url(#tex)">{far}{ab.svg(cam)}{hd.svg(cam)}{fangs(cam, hc, ax, 46)}{near}</g>'
        out[st] = s
    return out


import insects
import kirigami

MODELS = {
    'pokeball_3d': dict(unit_color='#D9463B', accent='#D9463B', assembly=pokeball, desc=PB_DESC),
    'spider_3d': dict(unit_color='#4B5263', accent='#C9302C', assembly=spider, desc=SP_DESC),
    'bee': dict(figs=insects.bee, accent=insects.BEE_Y, desc=insects.BEE_DESC),
    'beetle': dict(figs=insects.beetle, accent=insects.BTL, desc=insects.BTL_DESC),
    'caterpillar': dict(figs=insects.caterpillar, accent=insects.CAT, desc=insects.CAT_DESC),
    'cicada': dict(figs=insects.cicada, accent=insects.CIC, desc=insects.CIC_DESC),
    'ladybug': dict(figs=insects.ladybug, accent=insects.LDB, desc=insects.LDB_DESC),
    'mantis': dict(figs=insects.mantis, accent=insects.MNT, desc=insects.MNT_DESC),
    'double_sakura': dict(figs=kirigami.double_sakura, plain=True, accent=kirigami.SAK, desc=kirigami.SAK_DESC),
    'directions': dict(figs=kirigami.directions, plain=True, accent='#6B7280', desc=kirigami.DIR_DESC),
}
import kirigami2
kirigami2.register(MODELS)
import threed, flat as _flat
threed.register(MODELS, _flat.DESC)
import xmas
xmas.register(MODELS)
import product
product.register(MODELS)


# =========================================================================== v2 redraws (closer to the originals)
from diagram import Fig
from engine import rosette2, ring_row, feather_svg

WHITE_U = '#F3EFE6'
POCKET = '#CDBDB2'


def _pb9():
    f = Fig(WHITE_U)
    f.paper([(515, 505), (625, 222), (565, 478)], 'f', k=0.9, sh=True)
    f.paper([(515, 505), (625, 222), (538, 492)], 'f', k=1.0)
    f.paper([(565, 478), (745, 302), (585, 520)], 'f', k=0.86, sh=True)
    f.paper([(565, 478), (745, 302), (572, 500)], 'f', k=0.98)
    f.paper([(298, 625), (527, 236), (505, 585)], 'f', k=1.0, sh=True)
    f.paper([(505, 585), (527, 236), (524, 582)], 'f', k=0.82)
    f.paper([(298, 625), (545, 600), (545, 612), (302, 632)], 'f', k=0.78)
    f.paper([(505, 585), (532, 500), (580, 520), (565, 600), (540, 612)], col=POCKET, sh=True)
    f.paper([(528, 515), (562, 505), (575, 560), (548, 588)], 'f', k=0.92)
    f.paper([(548, 528), (733, 405), (565, 598)], 'f', k=0.88, sh=True)
    f.paper([(548, 528), (733, 405), (556, 560)], 'f', k=1.0)
    f.ground = True
    return f.svg()


def _pb10():
    f = Fig(WHITE_U)
    f.paper([(218, 500), (377, 242), (362, 470), (330, 505)], 'f', k=1.0, sh=True)
    f.paper([(362, 470), (377, 242), (372, 470)], 'f', k=0.8)
    for poly_ in ([(335, 505), (380, 470), (398, 520), (350, 535)], [(398, 520), (445, 500), (458, 545), (405, 562)],
                  [(405, 562), (452, 572), (448, 612), (410, 602)], [(410, 602), (442, 640), (432, 690), (414, 650)]):
        f.paper(poly_, col=POCKET, sh=True)
    blades = [((362, 468), (503, 238), (432, 456)), ((418, 455), (628, 330), (472, 492)), ((378, 530), (608, 457), (455, 568)),
              ((403, 600), (648, 528), (470, 618)), ((438, 640), (683, 585), (452, 712))]
    for k, (a, t, b) in enumerate(blades):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        f.paper([a, t, b], 'f', k=0.84 - 0.02 * k, sh=True)
        f.paper([a, t, m], 'f', k=1.0)
    f.ground = True
    return f.svg()


def _leaf(a, t, b, bulge=0.22):
    def side(p, sgn):
        dx, dy = t[0] - p[0], t[1] - p[1]
        L = math.hypot(dx, dy)
        q = (p[0] + dx * 0.38, p[1] + dy * 0.38)
        nx, ny = -dy / L, dx / L
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if (q[0] - mx) * nx + (q[1] - my) * ny < 0:
            nx, ny = -nx, -ny
        return (q[0] + nx * L * bulge * 0.18, q[1] + ny * L * bulge * 0.18)
    return [a, side(a, 1), t, side(b, -1), b]


def _sp9():
    f = Fig('#2F333D')
    blades = [((288, 700), (235, 242), (345, 600)), ((340, 560), (510, 175), (425, 520)), ((385, 585), (640, 243), (462, 548)),
              ((420, 605), (720, 318), (495, 580)), ((448, 635), (800, 408), (505, 650))]
    for a, t, b in blades:
        lf = _leaf(a, t, b)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        f.paper(lf, 'f', k=0.95, sh=True)
        f.paper([lf[0], lf[1], t, mid], 'f', k=1.35)
    f.paper([(300, 700), (325, 610), (360, 555), (420, 548), (470, 575), (500, 640), (420, 660), (365, 758), (338, 702)], 'f', k=0.75, sh=True)
    for k in range(4):
        f.edge((330 + 12 * k, 690 - 30 * k), (480 - 6 * k, 640 - 28 * k))
    f.paper([(410, 640), (600, 670), (795, 742), (365, 758)], 'f', k=1.0, sh=True)
    f.paper([(410, 640), (600, 670), (795, 742), (388, 700)], 'f', k=1.3)
    f.ground = True
    return f.svg()


def _sp10():
    c = (410, 440)
    g = ''
    for ang, L, dl in [(-142, 360, 0), (-119, 340, 0), (-12, 265, 0), (13, 283, 0), (144, 322, 0), (118, 306, 0)]:
        r = math.radians(ang)
        b = (c[0] + 30 * math.cos(r), c[1] + 30 * math.sin(r))
        t = (c[0] + L * 0.95 * math.cos(r), c[1] + L * 0.95 * math.sin(r))
        g += blade(b, t, 30, 'black', 0.8 + 0.18 * math.cos(r + 2.2), notch=True)
    hub = ''.join(blade(c, (c[0] + 75 * math.cos(math.radians(a)), c[1] + 75 * math.sin(math.radians(a))), 26, 'black', 0.7)
                  for a in (-130, 0, 130))
    return ground(410, 690, 230, 22, 0.18) + f'<g filter="url(#tex)"><g filter="url(#sh)">{hub}{g}</g></g>'


def _rose(units, col, disk, disk_col, shape, hole=None, gr=300):
    c = (400, 440)
    return ground(400, 470, gr, 40, 0.14) + f'<g filter="url(#tex)">{rosette2(c, units, col, disk, disk_col, shape, hole=hole)}</g>'


def _dome(state, ref, yaw, pitch=4):
    cam = Camera(440, 440, 245, yaw=yaw, pitch=pitch)
    th = [30 + i * 11.6 for i in range(12)]
    ov = Ovoid(1.0, 1.0, th, 18, [-0.25, 0, 0], [1, 0.12, 0.0], ref, pb_exists(state), pb_colour, kw=1.0, kh=0.95)
    return ground(400, 720, 240, 26, 0.18) + f'<g filter="url(#tex)">{feather_svg(ov, cam)}</g>'


def pokeball2():
    out = pokeball()
    out[9] = _pb9()
    out[10] = _pb10()
    out[11] = _rose([ring_row(18, 14, 130, 20, jit=0.05, seed=2),
                     ring_row(18, 80, 225, 23, off=0.5, jit=0.06, seed=21),
                     ring_row(9, 130, 318, 24, off=0.25, pairs=True, spread=0.17, jit=0.08, seed=3, cluster=3)],
                    'white', 120, shade(WHITE_U, 0.7), 'blunt', hole=10)
    out[12] = _rose([ring_row(16, 14, 110, 18, seed=4), ring_row(26, 70, 180, 20, off=0.5, jit=0.05, seed=41),
                     ring_row(34, 130, 255, 22, jit=0.06, seed=5), ring_row(40, 195, 332, 24, off=0.5, jit=0.06, seed=51)],
                    'white', 250, shade(WHITE_U, 0.7), 'blunt', hole=12, gr=320)
    out[13] = _dome(13, [0.05, 0.62, 0.78], -6)
    out[14] = _dome(14, [0.0, 0.3, 0.95], -8)
    out[15] = _dome(15, [0.0, 0.15, 0.99], -10)
    return out


def _spider_final(scale_k=1.0, dx=0, dy=0, yaw=0):
    S = 800 / 956 * scale_k
    T = lambda p: (p[0] * S + dx, p[1] * S + dy)
    cam = Camera(*T((640, 560)), 132 * scale_k, yaw=yaw, pitch=35)
    ax = norm([-0.62, 0.12, -0.78]); up = [0.3, 0.45, -0.12]
    ab = sp_abdomen([0, 0, 0], ax, up)
    hc = mul(ax, 1.95)
    hd = sp_head(hc, ax, [0, 1, 0.2])
    def L(pts_, w0, w1, f=1.0, n=20):
        return leg([T(p) for p in pts_], n, w0 * S, w1 * S, f)
    right = (L([(448, 270), (430, 120), (515, 110), (530, 240)], 26, 18, 0.8, 16) +
             L([(560, 330), (575, 180), (630, 120), (640, 200)], 26, 18, 0.8, 16) +
             L([(592, 345), (630, 210), (710, 150), (718, 225)], 26, 18, 0.8, 16) +
             L([(620, 370), (760, 250), (900, 280), (855, 425)], 30, 20, 0.85, 20))
    left = (L([(425, 345), (300, 260), (110, 270), (120, 378)], 30, 20, 1.0) +
            L([(425, 375), (300, 320), (60, 350), (150, 492)], 30, 20, 1.0) +
            L([(435, 400), (300, 380), (40, 470), (110, 585)], 30, 20, 1.0) +
            L([(470, 420), (330, 450), (150, 600), (180, 835)], 32, 20, 1.0, 24))
    return (ground(*T((560, 760)), 330 * scale_k, 40, 0.2) +
            f'<g filter="url(#tex)">{right}{hd.svg(cam)}{fangs(cam, hc, ax, 40)}{ab.svg(cam)}{left}</g>')


def spider2():
    out = spider()
    out[9] = _sp9()
    out[10] = _sp10()
    out[11] = _rose([ring_row(14, 12, 150, 22, jit=0.06, seed=6),
                     ring_row(7, 60, 345, 34, off=0.3, pairs=True, spread=0.11, jit=0.08, seed=7)],
                    'black', 110, '#15171C', 'spike')
    out[12] = _rose([ring_row(13, 18, 120, 16), ring_row(13, 80, 200, 19, off=0.5, seed=8, jit=0.05),
                     ring_row(13, 140, 345, 20, pairs=True, spread=0.1, jit=0.06, seed=9)], 'black', 150, '#15171C', 'spike', gr=320)
    out[13] = _rose([ring_row(16, 18, 110, 14), ring_row(24, 80, 190, 15, off=0.5, seed=10, jit=0.05),
                     ring_row(36, 150, 275, 15, seed=11, jit=0.06), ring_row(48, 215, 352, 15, off=0.5, seed=12, jit=0.06)],
                    'black', 250, '#15171C', 'spike', gr=330)
    out[19] = _spider_final()
    out[20] = _spider_final(1.06, -30, -40, yaw=-4)
    return out


MODELS['pokeball_3d']['assembly'] = pokeball2
MODELS['spider_3d']['assembly'] = spider2


# =========================================================================== v3: redraws placed exactly like the photos
WP = dict(lt='#F6F6FB', md='#E1E2F1', sh='#C5C8E4', dk='#9EA2CB', br='#BEA7A0', ed='#9FA3C8')
BP = dict(lt='#4C505C', md='#363944', sh='#272930', dk='#17181D', ed='#0B0C0F', br='#202228')
PHOTO = (800 / 956, 0, 0)


def _unit(f, h, tip, w, d0=0.0, pal=WP, blunt=True, f_light=1.0, notch=True):
    """one 3D-origami unit seen from above/side: tapered body, lit facet, dark base"""
    dx, dy = tip[0] - h[0], tip[1] - h[1]
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    b = (h[0] + ux * d0, h[1] + uy * d0)
    Lr = L - d0
    def P(a, t):   # a across (-1..1), t along (0..1)
        return (b[0] + ux * Lr * t + nx * w * a, b[1] + uy * Lr * t + ny * w * a)
    if blunt:
        outl = [P(-1, 0), P(-1.08, 0.4), P(-0.95, 0.8), P(-0.6, 0.97), P(-0.2, 1.0), P(0, 0.95), P(0.2, 1.0),
                P(0.6, 0.97), P(0.95, 0.8), P(1.08, 0.4), P(1, 0)]
        lite = [P(-1, 0), P(-1.08, 0.4), P(-0.95, 0.8), P(-0.6, 0.97), P(-0.2, 1.0), P(-0.05, 0.3), P(0, 0)]
    else:
        outl = [P(-1, 0), P(-1.1, 0.35), P(-0.7, 0.7), P(-0.15, 0.98), P(0, 1.0), P(0.15, 0.98), P(0.7, 0.7), P(1.1, 0.35), P(1, 0)]
        lite = [P(-1, 0), P(-1.1, 0.35), P(-0.7, 0.7), P(-0.15, 0.98), P(0, 1.0), P(0, 0)]
    main = mix(pal['md'], pal['sh'], max(0.0, min(1.0, 1.15 - f_light)))
    litc = mix(pal['lt'], main, 0.45 if pal is WP else 0.3)
    f.paper(outl, col=main, ecol=pal['ed'], ew=1.2, sh=True)
    f.paper(lite, col=litc, edge=False)
    f.paper([P(-1, 0), P(-1.02, 0.08), P(0, 0.11), P(1.02, 0.08), P(1, 0)], col=mix(main, pal['dk'], 0.6), edge=False)
    f.edge(P(0, 0.12), P(0, 0.9 if blunt else 0.95), w=0.9)
    if notch and blunt:
        f.edge(P(-0.2, 1.0), P(0, 0.95), P(0.2, 1.0), w=1.0)


def _ring(f, c, units, pal, blunt):
    for ang, r0, r1, hw in units:
        a = math.radians(ang)
        lightf = 0.75 + 0.3 * math.cos(a - math.radians(-130))
        _unit(f, (c[0] + math.cos(a) * r0, c[1] + math.sin(a) * r0), (c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1),
              hw, 0, pal, blunt, lightf)


def _ring_units(n, r0, r1, hw, a0=0.0, jit=0.0, seed=1):
    import random
    rnd = random.Random(seed)
    return [(a0 + 360 * k / n + rnd.uniform(-jit, jit) * 4, r0, r1 * (1 + rnd.uniform(-jit, jit) * 0.08), hw) for k in range(n)]


def _photo_fig(pal=WP):
    f = Fig(pal['md'])
    return f


def pb9_v3():
    f = _photo_fig()
    W = WP
    f.paper([(515, 500), (523, 361), (625, 222), (562, 480)], col=W['lt'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(515, 500), (523, 361), (531, 365), (523, 500)], col=W['sh'], edge=False)
    f.paper([(577, 392), (745, 302), (600, 462), (570, 478)], col=W['md'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(577, 392), (745, 302), (590, 420)], col=W['lt'], edge=False)
    f.paper([(565, 500), (733, 405), (585, 595), (565, 600)], col=W['sh'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(565, 500), (733, 405), (575, 540)], col=W['md'], edge=False)
    f.paper([(298, 625), (523, 236), (510, 585)], col=W['lt'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(510, 585), (523, 236), (529, 241), (519, 590)], col=W['md'], edge=False)
    f.paper([(298, 625), (510, 585), (545, 600), (520, 613), (320, 631)], col=W['sh'], ecol=W['ed'], ew=1.2)
    f.paper([(530, 505), (568, 500), (585, 560), (560, 602), (535, 585)], col=W['dk'], ecol=W['ed'], ew=1.2, sh=True)
    f.paper([(540, 520), (565, 512), (572, 560), (552, 585)], col=W['md'], edge=False)
    return ground(*[v * 800 / 956 for v in (500, 640)], 190, 16, 0.14) + f.svg(PHOTO)


def pb10_v3():
    f = _photo_fig()
    W = WP
    f.paper([(218, 503), (374, 241), (366, 464), (356, 503)], col=W['lt'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(314, 503), (372, 542), (343, 522)], col=W['sh'], edge=False)
    f.paper([(368, 395), (503, 238), (430, 457), (385, 460), (368, 440)], col=W['lt'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(372, 400), (400, 345), (398, 452), (378, 458)], col=W['br'], edge=False)
    f.paper([(444, 392), (626, 329), (512, 449), (430, 498), (438, 450)], col=W['md'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(444, 392), (626, 329), (470, 420)], col=W['lt'], edge=False)
    f.paper([(387, 457), (429, 451), (424, 503), (395, 498)], col=W['md'], ecol=W['ed'], ew=1.1)
    for p in ([(460, 470), (496, 483), (460, 501)], [(343, 522), (382, 519), (372, 542)], [(533, 537), (543, 558), (491, 568)]):
        f.paper(p, col=W['br'], edge=False)
    f.paper([(372, 540), (608, 457), (476, 585), (405, 595)], col=W['lt'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(405, 595), (476, 585), (560, 500), (470, 568)], col=W['md'], edge=False)
    f.paper([(405, 603), (647, 527), (560, 605), (420, 622)], col=W['lt'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(400, 605), (425, 620), (444, 714), (420, 690)], col=W['dk'], ecol=W['ed'], ew=1.1)
    f.paper([(425, 620), (684, 584), (512, 688), (444, 714), (440, 660)], col=W['sh'], ecol=W['ed'], ew=1.3, sh=True)
    f.paper([(425, 620), (684, 584), (450, 640)], col=W['md'], edge=False)
    return ground(*[v * 800 / 956 for v in (450, 725)], 170, 16, 0.14) + f.svg(PHOTO)


def pb11_v3():
    f = _photo_fig()
    c = (473, 460)
    f.paper([(c[0] + 125 * math.cos(math.radians(a)), c[1] + 125 * math.sin(math.radians(a))) for a in range(0, 360, 20)], col=WP['md'], edge=False)
    arms = [-83.7, -122.7, -43.7, -164.8, 13.8, 147.2, 111.3, 66.4]
    _ring(f, c, [(a + 22.5, 60, 190, 26) for a in arms], WP, True)
    _ring(f, c, _ring_units(16, 10, 128, 21, a0=11, jit=0.3, seed=3), WP, True)
    pairs = []
    for k, a in enumerate(arms):
        for d in (-6.5, 6.5):
            pairs.append((a + d, 105, 352 - 14 * ((k * 5 + (d > 0)) % 3), 28))
    _ring(f, c, pairs, WP, True)
    f.paper([(c[0] + 12 * math.cos(math.radians(a)), c[1] + 12 * math.sin(math.radians(a))) for a in range(0, 360, 45)], col='#1E2030', edge=False)
    return ground(400, 690, 250, 26, 0.12) + f.svg(PHOTO)


def pb12_v3():
    f = _photo_fig()
    c = (492, 504)
    f.paper([(c[0] + 220 * math.cos(math.radians(a)), c[1] + 220 * math.sin(math.radians(a))) for a in range(0, 360, 15)], col=WP['md'], edge=False)
    _ring(f, c, _ring_units(14, 10, 110, 19, a0=5, jit=0.4, seed=4), WP, True)
    _ring(f, c, _ring_units(24, 55, 215, 25, a0=7.5, jit=0.5, seed=5), WP, True)
    _ring(f, c, _ring_units(32, 130, 330, 30, a0=0, jit=0.6, seed=6), WP, True)
    f.paper([(c[0] + 16 * math.cos(math.radians(a)), c[1] + 16 * math.sin(math.radians(a))) for a in range(0, 360, 45)], col='#1E2030', edge=False)
    return ground(410, 720, 260, 26, 0.12) + f.svg(PHOTO)


def sp9_v3():
    f = _photo_fig(BP)
    B = BP
    blades = [((288, 700), (235, 242), (345, 600), 1.0), ((340, 560), (510, 175), (425, 520), 0.95), ((385, 585), (640, 243), (462, 548), 0.9),
              ((420, 605), (720, 318), (495, 580), 0.85), ((448, 635), (800, 408), (505, 650), 0.8)]
    for a, t, b2, lf in blades:
        lfp = _leaf(a, t, b2, 0.3)
        mid = ((a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2)
        f.paper(lfp, col=B['md'], ecol=B['ed'], ew=1.3, sh=True)
        f.paper([lfp[0], lfp[1], t, mid], col=mix(B['lt'], B['md'], 1 - lf), edge=False)
    f.paper([(300, 700), (325, 610), (360, 555), (420, 548), (470, 575), (500, 640), (420, 660), (365, 758), (338, 702)], col=B['sh'], ecol=B['ed'], ew=1.3, sh=True)
    for k in range(4):
        f.edge((330 + 12 * k, 690 - 30 * k), (480 - 6 * k, 640 - 28 * k), w=1.4)
    f.paper([(410, 640), (600, 670), (795, 742), (365, 758)], col=B['md'], ecol=B['ed'], ew=1.3, sh=True)
    f.paper([(410, 640), (600, 670), (795, 742), (388, 700)], col=B['lt'], edge=False)
    return ground(*[v * 800 / 956 for v in (520, 770)], 230, 18, 0.16) + f.svg(PHOTO)


def sp10_v3():
    f = _photo_fig(BP)
    h = (460, 505)
    for tip, w in [((335, 200), 30), ((217, 276), 38), ((760, 445), 30), ((775, 565), 30), ((240, 690), 32), ((355, 775), 30)]:
        _unit(f, h, tip, w, 40, BP, False, 0.9 + 0.15 * math.cos(math.atan2(tip[1] - h[1], tip[0] - h[0]) + 2.3))
    for a in (-120, 0, 120, 60, 180, -60):
        r = math.radians(a)
        _unit(f, (h[0] - 10 * math.cos(r), h[1] - 10 * math.sin(r)), (h[0] + 62 * math.cos(r), h[1] + 62 * math.sin(r)), 16, 0, BP, False, 0.8)
    return ground(*[v * 800 / 956 for v in (480, 800)], 200, 16, 0.15) + f.svg(PHOTO)


def sp11_v3():
    f = _photo_fig(BP)
    c = (441, 516)
    f.paper([(c[0] + 95 * math.cos(math.radians(a)), c[1] + 95 * math.sin(math.radians(a))) for a in range(0, 360, 20)], col=BP['dk'], edge=False)
    _ring(f, c, _ring_units(12, 14, 118, 16, a0=10, jit=0.3, seed=7), BP, False)
    tips = [(471, 135), (575, 142), (269, 164), (187, 232), (792, 366), (822, 433), (822, 680), (785, 755), (262, 852), (179, 807),
            (60, 568), (75, 628)]
    for t in tips:
        a = math.atan2(t[1] - c[1], t[0] - c[0])
        _unit(f, (c[0] + 80 * math.cos(a), c[1] + 80 * math.sin(a)), t, 23, 0, BP, False, 0.85 + 0.25 * math.cos(a + 2.3))
    return ground(*[v * 800 / 956 for v in (450, 880)], 260, 18, 0.14) + f.svg(PHOTO)


def sp12_v3():
    f = _photo_fig(BP)
    c = (441, 448)
    f.paper([(c[0] + 180 * math.cos(math.radians(a)), c[1] + 180 * math.sin(math.radians(a))) for a in range(0, 360, 15)], col=BP['dk'], edge=False)
    _ring(f, c, _ring_units(10, 10, 105, 13, a0=4, jit=0.3, seed=8), BP, False)
    _ring(f, c, _ring_units(13, 65, 215, 23, a0=14, jit=0.3, seed=9), BP, False)
    outer = []
    for k in range(13):
        a = 360 * k / 13 + 2
        for d in (-5.5, 5.5):
            outer.append((a + d, 150, 395 - 18 * ((k * 7) % 3), 24))
    _ring(f, c, outer, BP, False)
    return ground(*[v * 800 / 956 for v in (450, 860)], 260, 18, 0.14) + f.svg(PHOTO)


def sp_colour_v3(i, d):
    k = abs(i - SP_MID)
    return 'red' if k <= 3 and abs(d) <= 0.9 + 0.55 * k else 'black'


def sp14_v3():
    th = [20 + i * 6.2 for i in range(14)]
    rim = len(th) - 1
    def col(i, d):
        k = rim - i
        return 'red' if k <= 3 and abs(d) <= 0.9 + 0.55 * k else 'black'
    cam = Camera(378, 500, 300, yaw=0, pitch=9)
    ov = Ovoid(1.22, 1.0, th, 36, [0, 0, 0], [0, 1, 0], [0, 0, 1], None, col, closed=False, kw=1.08, kh=0.85)
    return ground(380, 770, 300, 26, 0.2) + f'<g filter="url(#tex)">{ov.svg(cam)}</g>'


def _spider_v3(S, dx, dy, abdomen_c, ab_scale, head_c, head_scale, legs_l, legs_r):
    T = lambda p: (p[0] * S + dx, p[1] * S + dy)
    ax = norm([-0.62, 0.12, -0.78]); up = [0.3, 0.45, -0.12]
    cam = Camera(*T(abdomen_c), ab_scale, yaw=0, pitch=35)
    hcam = Camera(*T(head_c), head_scale, yaw=0, pitch=35)
    ab = Ovoid(1.3, 0.95, SP_TH, SP_N, [0, 0, 0], ax, up, None, sp_colour_v3, closed=True, kw=1.08, kh=0.8, cap_start=True)
    hd = Ovoid(0.8, 0.62, [40 + i * 14 for i in range(9)], 22, [0, 0, 0], ax, [0, 1, 0.2], None, lambda i, d: 'black',
               closed=False, kw=1.1, kh=0.8, cap_start=True)
    def L(pts_, w0, w1, f=1.0, n=22):
        return leg([T(p) for p in pts_], n, w0 * S, w1 * S, f)
    right = ''.join(L(p, 38, 26, 0.82, 11 if k < 3 else 18) for k, p in enumerate(legs_r))
    left = ''.join(L(p, 42, 26, 1.0, 22) for p in legs_l)
    return (ground(*T((560, 770)), 330 * S / 0.837, 40, 0.2) +
            f'<g filter="url(#tex)">{right}{hd.svg(hcam)}{fangs(hcam, [0, 0, 0], ax, 50)}{ab.svg(cam)}{left}</g>')


def sp19_v3():
    S = 800 / 956
    legs_l = [[(430, 345), (300, 260), (110, 270), (120, 378)], [(430, 375), (300, 320), (60, 350), (150, 492)],
              [(440, 400), (300, 380), (40, 470), (110, 585)], [(470, 420), (330, 450), (150, 600), (180, 835)]]
    legs_r = [[(470, 300), (440, 150), (510, 110), (530, 240)], [(530, 320), (575, 180), (630, 120), (640, 200)],
              [(570, 340), (630, 210), (710, 150), (718, 225)], [(600, 370), (760, 250), (900, 280), (855, 425)]]
    return _spider_v3(S, 0, 0, (640, 565), 122, (488, 345), 118, legs_l, legs_r)


def sp20_v3():
    S = 800 / 926
    legs_l = [[(430, 385), (300, 300), (120, 230), (110, 348)], [(420, 400), (250, 340), (60, 340), (74, 469)],
              [(430, 425), (250, 410), (40, 470), (56, 543)], [(445, 450), (300, 500), (160, 620), (148, 802)]]
    legs_r = [[(470, 280), (450, 120), (510, 100), (518, 200)], [(540, 290), (590, 140), (640, 110), (630, 200)],
              [(580, 320), (660, 180), (715, 150), (713, 265)], [(600, 370), (760, 240), (900, 260), (861, 395)]]
    return _spider_v3(S, 0, 41, (630, 575), 130, (515, 330), 160, legs_l, legs_r)


def pokeball3():
    out = pokeball2()
    out[9], out[10], out[11], out[12] = pb9_v3(), pb10_v3(), pb11_v3(), pb12_v3()
    return out


def spider3():
    out = spider2()
    out[9], out[10], out[11], out[12] = sp9_v3(), sp10_v3(), sp11_v3(), sp12_v3()
    out[14], out[19], out[20] = sp14_v3(), sp19_v3(), sp20_v3()
    return out


MODELS['pokeball_3d']['assembly'] = pokeball3
MODELS['spider_3d']['assembly'] = spider3


# =========================================================================== v4: tone-layer illustrations for the complex photos
RAMP_WHITE = ['#5E5F9E', '#8E95D8', '#AEB4F0', '#C7CDFA', '#E2E8FD']   # periwinkle-tinted white paper, as in the photos
RAMP_BW = ['#121318', '#24262E', '#3A3D48', '#B9BDD6', '#D8DBEC', '#F3F4FB']   # step 20: black units, then white units
RAMP_RED6 = ['#5E1210', '#8C1A15', '#B82822', '#D63A31', '#E8584B', '#F28472']
RAMP_BLACK = ['#0E0F13', '#1C1E25', '#2B2E37', '#3E424E', '#5A5F6E']
RAMP_RED = ['#7C1D18', '#A82920', '#CA3B31', '#E35B4D', '#F18B7C']


def illus(name, neutral_ramp, red_ramp=RAMP_RED, rot=0.0):
    """flat tone-layer redraw of a photo (data/<name>.json from posterize.py), house palette + paper grain"""
    import json, os
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', name + '.json')))
    w, h = d['size']
    s = 800 / max(w, h)
    ox, oy = (800 - w * s) / 2, (800 - h * s) / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def P(x, y):
        X, Y = x * s + ox - 400, y * s + oy - 420
        return 400 + X * ca - Y * sa, 420 + X * sa + Y * ca
    body, base = '', ''
    xs, ys = [], []
    for L in d['layers']:
        ramp = red_ramp if L['family'] == 'red' else neutral_ramp
        col = ramp[min(L['level'], len(ramp) - 1)]
        dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + ' Z' for p in L['polys'])
        if L['level'] == 0:
            for p in L['polys']:
                for x, y in p:
                    X, Y = P(x, y); xs.append(X); ys.append(Y)
            base += f'<path d="{dd}" fill="{col}" fill-rule="evenodd"/>'
        else:
            body += f'<path d="{dd}" fill="{col}" fill-rule="evenodd"/>'
    gx, gy, gw = (min(xs) + max(xs)) / 2, max(ys), (max(xs) - min(xs)) * 0.4
    return (ground(gx, gy - 6, gw, 18, 0.16) +
            f'<g filter="url(#tex)"><g filter="url(#sh)">{base}</g>{body}</g>')


def pokeball4():
    out = pokeball3()
    out[9] = illus('pokeball_3d_9', RAMP_WHITE)
    out[10] = illus('pokeball_3d_10', RAMP_WHITE)
    out[11] = illus('pokeball_3d_11', RAMP_WHITE)
    out[12] = illus('pokeball_3d_12', RAMP_WHITE)
    out[20] = illus('pokeball_3d_20', RAMP_BW, RAMP_RED6)
    return out


def spider4():
    out = spider3()
    out[9] = illus('spider_3d_9', RAMP_BLACK)
    out[10] = illus('spider_3d_10', RAMP_BLACK)
    out[11] = illus('spider_3d_11', RAMP_BLACK)
    out[12] = illus('spider_3d_12', RAMP_BLACK)
    out[14] = illus('spider_3d_14', RAMP_BLACK)
    out[16] = illus('spider_3d_16', RAMP_BLACK)
    out[17] = illus('spider_3d_17', RAMP_BLACK)
    out[18] = illus('spider_3d_18', RAMP_BLACK)
    out[19] = illus('spider_3d_19', RAMP_BLACK)
    out[20] = illus('spider_3d_20', RAMP_BLACK)
    import threed                              # own composition, as for the other 3D models
    for i in range(15, 21):
        out[i] = threed.body3(f'spider_3d_{i}', 14)
    return out


MODELS['pokeball_3d']['assembly'] = pokeball4
MODELS['spider_3d']['assembly'] = spider4
