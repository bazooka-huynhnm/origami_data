"""Steps 1-8: folding the triangular 3D-origami unit (same for every 3D model)."""
from core import *

DESC = {
    1: "Giấy chữ nhật, mặt trắng hướng lên. Gấp thung lũng theo đường ngang giữa: gập nửa trên xuống nửa dưới.",
    2: "Dải giấy 2 lớp (mép gấp ở trên), thấy mặt màu. Gấp đôi theo đường dọc giữa rồi mở ra để lấy nếp.",
    3: "Gấp thung lũng hai nửa trên xuống theo 2 đường chéo 45° xuất phát từ điểm giữa mép trên.",
    4: "Được hình ngôi nhà: tam giác ở trên, 2 vạt chữ nhật bên dưới. Lật mặt sau.",
    5: "Mặt sau: gấp thung lũng 2 góc dưới phía ngoài của 2 vạt lên theo đường chéo.",
    6: "Gấp thung lũng 2 vạt dưới lên trên theo cạnh đáy của tam giác.",
    7: "Gấp đôi theo đường giữa (gấp thung lũng), đưa nửa phải sang trái.",
    8: "Xong 1 mảnh ghép tam giác: 2 mũi nhọn ở một đầu, 2 túi ở đầu kia. Gấp đủ số mảnh cần dùng.",
}


def _g(inner, rot=0, sc=1.0):
    return f'<g transform="translate(400 410) rotate({rot}) scale({sc}) translate(-400 -410)">{inner}</g>'


def unit_steps(col, lite_k=1.07):
    """Return {step: body_svg} for steps 1..8 with front colour `col`."""
    edge = shade(col, 0.68)
    lite = shade(col, lite_k)
    dark = shade(col, 0.88)
    ied = shade(IVORY, 0.78)
    out = {}

    # 1 ── rectangle, white side up, valley fold the top half down
    r = [(140, 268), (660, 268), (660, 592), (140, 592)]
    paper = poly(r, IVORY, ied, 1.6, 'filter="url(#sh)"')
    # faint hint of the cream fibres along the halfway line
    body = f'<g filter="url(#tex)">{paper}</g>'
    body += valley((140, 430), (660, 430))
    body += arrow((372, 318), (478, 412), (398, 545))
    out[1] = ground(400, 600, 270, 16, 0.16) + _g(body, -3)

    # 2 ── 2-layer strip, colour outside; fold in half and unfold
    x0, x1, y0, y1 = 90, 710, 333, 527
    back = poly([(x0 + 3, y0 + 4), (x1 + 3, y0 + 4), (x1 + 3, y1 + 5), (x0 + 3, y1 + 5)], dark, edge, 1.2)
    front = poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, edge, 1.4, 'filter="url(#sh)"')
    fold_hl = line((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), lite, 3)
    body = f'<g filter="url(#tex)">{back}{front}{fold_hl}</g>'
    body += valley((400, y0), (400, y1), 18)
    body += arrow((262, 428), (400, 318), (538, 428), heads=('start', 'end'))
    out[2] = ground(400, 540, 330, 14, 0.15) + _g(body, 2)

    # 3 ── fold both upper halves down along 45° lines from the top centre
    H = y1 - y0
    left = poly([(x0, y0), (400, y0), (400, y1), (x0, y1)], lite, edge, 1.2)
    right = poly([(400, y0), (x1, y0), (x1, y1), (400, y1)], col, edge, 1.2)
    body = f'<g filter="url(#tex)"><g filter="url(#sh)">{back}{left}{right}</g>{fold_hl}</g>'
    body += crease((400, y0 + 3), (400, y1 - 3), edge)
    body += valley((400, y0), (400 - H, y1)) + valley((400, y0), (400 + H, y1))
    body += arrow((168, 392), (236, 318), (330, 468))
    body += arrow((632, 392), (564, 318), (470, 468))
    out[3] = ground(400, 540, 330, 14, 0.15) + _g(body, 2)

    # geometry of the "house" (steps 4-7)
    A = (400, 215); S = 210; base = A[1] + S; fh = round(S * 0.6); bot = base + fh
    L, R = 400 - S, 400 + S

    # 4 ── house shape, then turn over
    under = poly([(398, A[1] + 6), (402, A[1] + 6), (402, bot), (398, bot)], shade(col, 0.6))
    lf = poly([A, (L, base), (L, bot), (398, bot), (398, A[1] + 3)], lite, edge, 1.4, 'filter="url(#sh)"')
    rf = poly([A, (R, base), (R, bot), (402, bot), (402, A[1] + 3)], dark, edge, 1.4, 'filter="url(#sh)"')
    body = f'<g filter="url(#tex)">{under}{lf}{rf}</g>'
    body += turn_over(640, 210)
    out[4] = _g(ground(400, bot + 8, 230, 14, 0.18) + body, -2, 1.12)

    # 5 ── back side: triangle with the two flaps showing below; fold outer corners up
    fl = poly([(L, base - 2), (398, base - 2), (398, bot), (L, bot)], shade(col, 0.93), edge, 1.3)
    fr = poly([(402, base - 2), (R, base - 2), (R, bot), (402, bot)], shade(col, 0.86), edge, 1.3)
    tri_l = poly([A, (L, base), (400, base)], shade(col, 0.97), edge, 1.3)
    tri_r = poly([A, (400, base), (R, base)], shade(col, 0.88), edge, 1.3)
    tri = f'<g filter="url(#sh)">{tri_l}{tri_r}</g>' + line((L + 4, base - 3), (R - 4, base - 3), lite, 2)
    body = f'<g filter="url(#tex)">{fl}{fr}{tri}</g>' + crease((400, A[1] + 6), (400, base - 6), edge)
    body += valley((L, base), (L + fh, bot), 10) + valley((R, base), (R - fh, bot), 10)
    body += arrow((210, 540), (198, 468), (290, 458))
    body += arrow((590, 540), (602, 468), (510, 458))
    out[5] = _g(ground(400, bot + 8, 230, 14, 0.18) + body, 3, 1.12)

    # 6 ── corners folded; fold both flaps up along the triangle's base
    flp = poly([(L, base - 2), (398, base - 2), (398, bot), (L + fh, bot)], shade(col, 0.9), edge, 1.3)
    frp = poly([(402, base - 2), (R, base - 2), (R - fh, bot), (402, bot)], shade(col, 0.84), edge, 1.3)
    cl = poly([(L, base), (L + fh, base), (L + fh, bot)], shade(col, 1.1), edge, 1.3, 'filter="url(#shs)"')
    cr = poly([(R, base), (R - fh, base), (R - fh, bot)], shade(col, 0.97), edge, 1.3, 'filter="url(#shs)"')
    body = f'<g filter="url(#tex)">{flp}{frp}{cl}{cr}{tri}</g>' + crease((400, A[1] + 6), (400, base - 6), edge)
    body += valley((L, base), (R, base), 16)
    body += arrow((300, 540), (268, 470), (298, 372))
    body += arrow((500, 540), (532, 470), (502, 372))
    out[6] = _g(ground(400, bot + 8, 230, 14, 0.18) + body, -2, 1.12)

    # 7 ── flaps up; fold in half along the vertical centre, right half onto left
    top = base - fh
    ful = poly([(L, base), (L + fh, top), (398, top), (398, base)], shade(col, 1.16), edge, 1.8, 'filter="url(#sh)"')
    fur = poly([(402, base), (402, top), (R - fh, top), (R, base)], shade(col, 1.04), edge, 1.8, 'filter="url(#sh)"')
    body = f'<g filter="url(#tex)">{tri_l}{tri_r}{ful}{fur}</g>'
    body += valley(A, (400, base), 22)
    body += arrow((508, 388), (432, 300), (318, 372))
    out[7] = _g(ground(400, base + 10, 240, 14, 0.18) + body, -3, 1.25)

    # 8 ── finished unit (3/4 view): two points on top, pockets at the bottom
    Ap = (462, 196); Lb = (196, 566); Fb = (424, 622); Rb = (656, 548)
    lface = poly([Ap, Lb, (418, 618)], shade(col, 1.06), edge, 1.5)
    rface = poly([(470, 200), (440, 616), Rb], shade(col, 0.8), edge, 1.5)
    spine_o = poly([Ap, (470, 200), (442, 616), (430, 626), (416, 618)], shade(col, 0.95), edge, 1.3)
    spine_i = poly([(462, 214), (466, 216), (436, 606), (428, 610)], shade(col, 0.72))
    edge_w = line((463, 222), (431, 604), IVORY, 1.6, 'opacity="0.9"')
    body = f'<g filter="url(#tex)"><g filter="url(#sh)">{rface}{lface}</g>{spine_o}{spine_i}{edge_w}</g>'
    out[8] = ground(430, 612, 260, 30, 0.22) + body
    return out
