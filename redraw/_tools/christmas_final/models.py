"""The 22 finished Christmas models. Outlines follow the last step picture (800x800 space)."""
from kit import *
WHITE, ICE = '#F6F3EE', '#DCEBF8'

def angel():
    p = Pic('#F3C9DC'); c = 380; K = '#EF9FD0'
    p.begin(); w = [(84, 420), (250, 443), (205, 555)]
    p.face(w, K, .18, pat=('line', '#FFFFFF', 1, 12), pop=.55); p.face(mir(w, c), K, .08, pat=('line', '#FFFFFF', 1, -12), pop=.55); p.end(2)
    p.begin()
    sk = [(277, 360), (380, 364), (380, 664), (178, 617)]
    p.face(sk, K, .1, d=((230, 400), (400, 640)), pat=('star', '#FFF3C4', 1.05), pop=.8)
    p.face(mir(sk, c), K, -.08, d=((380, 400), (560, 640)), pat=('star', '#FFF3C4', 1.05), pop=.7)
    p.goldline((186, 594), (380, 641), (574, 594), w=5)
    p.end(3)
    p.begin(); h = [(323, 236), (380, 236), (380, 365), (276, 361)]
    p.face(h, K, .3); p.face(mir(h, c), K, .18); p.end(1)
    p.out('<g fill="none" stroke="#7A3560" stroke-width="4" stroke-linecap="round"><path d="M345,296q8,9 16,0M399,296q8,9 16,0M371,318q9,9 18,0"/></g><g fill="#F2688F" opacity=".45"><ellipse cx="338" cy="318" rx="13" ry="8"/><ellipse cx="422" cy="318" rx="13" ry="8"/></g>')
    f = p.grad((310, 180), (450, 215), [(0, '#FFE9A6'), (.4, '#D99A22'), (.65, '#FFE08A'), (1, '#B97812')])
    p.raw(f'<ellipse cx="380" cy="205" rx="66" ry="17" fill="none" stroke="{f}" stroke-width="8" filter="url(#sh1)"/>', [(320, 185)])
    p.bow(380, 366, .42)
    return p

def _box_faces(p, top, sides, col, rib, pat):
    p.begin()
    for q, l in sides: p.face(q, col, l, pat=pat, pop=.4)
    for (q, l), ax in zip(sides, 'uu'): p.ribbon(q, ax, rib)
    p.face(top, col, .12, pat=pat, pop=.6)
    p.ribbon(top, 'u', rib); p.ribbon(top, 'v', rib)
    p.end(3)

def box():
    p = Pic('#BFD3F2', 610); B, V = '#6E9BEA', '#B871D6'
    p.ground((420, 690), 250, 26)
    p.begin()
    p.face([(500, 300), (674, 353), (592, 460), (430, 430)], V, -.3)
    p.face([(430, 430), (592, 460), (503, 577), (420, 545)], V, -.45)
    p.face([(674, 353), (676, 492), (513, 715), (503, 577)], V, -.12, pat=('dot', '#FFFFFF', .9), pop=.35)
    p.face([(300, 480), (503, 577), (513, 715), (300, 608)], V, .08, pat=('dot', '#FFFFFF', .9), pop=.4)
    p.end(2)
    A, Bb, C, D, E_, F, G = (141, 363), (412, 183), (508, 310), (538, 483), (209, 679), (88, 554), (425, 342)
    _box_faces(p, [A, Bb, G, F], [([F, G, D, E_], -.03), ([Bb, G, D, C], -.18)], B, '#F0B93E', ('snow', '#FFFFFF', .9))
    p.bow(*quad([A, Bb, G, F], .5, .5), .95, rot=-24)
    return p

def box_shallow_lid():
    p = Pic('#D5CDF2', 600); B, V = '#5F8FDB', '#C27BE0'
    p.ground((440, 700), 300, 28)
    A, T, C, D = (106, 368), (355, 151), (734, 264), (507, 535)
    p.begin()
    p.face([(127, 430), (516, 610), (524, 736), (150, 547)], V, .06, pat=('dot', '#FFFFFF', .95), pop=.4)
    p.face([(516, 610), (733, 325), (735, 448), (524, 736)], V, -.15, pat=('dot', '#FFFFFF', .95), pop=.35)
    p.ribbon([(127, 430), (516, 610), (524, 736), (150, 547)], 'u', '#F0B93E'); p.ribbon([(516, 610), (733, 325), (735, 448), (524, 736)], 'u', '#E0A52E')
    p.end(1)
    _box_faces(p, [A, T, C, D], [([A, D, (513, 619), (122, 438)], -.05), ([D, C, (736, 326), (513, 619)], -.2)], B, '#F0B93E', ('snow', '#FFFFFF', 1))
    p.bow(*quad([A, T, C, D], .5, .5), 1.25, rot=4)
    return p

def candle():
    p = Pic('#F6D9B4', 620); L, R, c = 243, 519, 381
    p.ground((c, 716), 200, 22)
    p.begin()
    p.raw(f'<ellipse cx="{c}" cy="284" rx="138" ry="43" fill="{p.grad((243, 250), (519, 320), [(0, "#C2262E"), (.5, "#8E1420"), (1, "#5E0A18")])}" stroke="#7A3B2A" stroke-width="1.5"/>')
    p.end(0)
    p.begin()
    fl = p.grad((383, 146), (383, 325), [(0, '#FFE680'), (.3, '#FFAE3B'), (.65, '#F0512F'), (1, '#D3202F')])
    p.raw(f'<path d="M383,140C352,176 322,246 303,312Q380,340 452,311C436,266 410,190 383,140Z" fill="{fl}" stroke="#A82018" stroke-width="1.5"/><path d="M383,196C366,226 354,268 350,318Q382,326 412,318C408,276 398,226 383,196Z" fill="#FFF0A8" opacity=".55"/><path d="M383,150L379,324" stroke="#fff" opacity=".35" stroke-width="2"/>', [(303, 140)])
    p.end(2)
    body = f'M{L},284A138,43 0 0 0 {R},284V682A138,40 0 0 1 {L},682Z'
    cl = 'candlebody'; p.defs.append(f'<clipPath id="{cl}"><path d="{body}"/></clipPath>')
    f = p.grad((L, 0), (R, 0), [(0, '#E9DDC9'), (.3, '#FFFFFF'), (.6, '#F8F1E4'), (1, '#CDB9A3')])
    sh = p.grad((L, 0), (R, 0), [(0, '#5A1030', .12), (.3, '#FFFFFF', .22), (.6, '#5A1030', 0), (1, '#5A1030', .38)])
    band = lambda y, h, col: f'<path d="M{L},{y}A138,42 0 0 0 {R},{y}V{y+h}A138,42 0 0 1 {L},{y+h}Z" fill="{col}"/>'
    o = f'<path d="{body}" fill="{f}"/>'
    o += band(490, 92, '#D3202F')+band(484, 7, GOLD)+band(582, 7, GOLD)+band(312, 5, GOLD)+band(668, 5, GOLD)+f'<path d="M{c+58},200H{R+2}V760H{c+58}Z" fill="#5A3A30" opacity=".07"/><path d="M{c+96},200H{R+2}V760H{c+96}Z" fill="#5A3A30" opacity=".07"/>'
    p.begin(); p.raw(f'<g clip-path="url(#{cl})">{o}</g><path d="{body}" fill="none" stroke="#9C7F63" stroke-width="1.6"/>', [(L, 290), (R, 722)]); p.end(2)
    p.bow(381, 570, 1.0)
    return p

def candy_box():
    """Opened out: square base (side 455), walls leaning in to a 300 mouth, as steps 20-22 lead to."""
    p = Pic('#F9D3D6', 600); K = '#EE7F9B'
    def P(x, y, z):
        a = math.radians(32); X, Y = x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a)
        return (400+X, 430+Y*.5-z*.87)
    b, t, h = 227, 178, 172
    sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    B, T = [P(x*b, y*b, 0) for x, y in sq], [P(x*t, y*t, h) for x, y in sq]
    I = [P(x*b*.8, y*b*.8, 14) for x, y in sq]
    p.ground((400, 560), 300, 34)
    p.begin(); p.face(T, K, -.5)
    for i, l in ((0, -.3), (1, -.4), (2, -.32), (3, -.22)): j = (i+1) % 4; p.face([T[i], T[j], I[j], I[i]], K, l)
    p.end(0)
    cols = ['#E63946', '#F4B942', '#3FA66B', '#4C8FD6', '#F27AB0', '#FFFFFF']; R = random.Random(4)
    cid = 'mouth'; cx, cy = 400, 430-h*.87
    p.defs.append(f'<clipPath id="{cid}"><path d="M{T[3][0]:.0f},{T[3][1]:.0f}L{T[0][0]:.0f},{T[0][1]-90:.0f}L{T[1][0]:.0f},{T[1][1]-90:.0f}L{T[1][0]:.0f},{T[1][1]:.0f}L{T[2][0]:.0f},{T[2][1]:.0f}Z"/></clipPath>')
    p.out(f'<g clip-path="url(#{cid})">')
    pts = [(cx+dx+R.uniform(-6, 6), cy+dy) for dy, xs in ((-34, (-70, -20, 30, 75)), (-4, (-140, -92, -44, 6, 56, 104)), (26, (-150, -108, -62, -12, 38, 88, 130)), (56, (-90, -40, 10, 60, 100)), (84, (-40, 10, 50))) for dx in xs]
    for i, (x, y) in enumerate(pts):
        col = cols[i*5 % 6 if i % 7 else 5]; p.ball(x, y, 30, col)
        p.out(f'<path d="M{x-24:.0f},{y+12:.0f}Q{x-4:.0f},{y-2:.0f} {x+4:.0f},{y-28:.0f}M{x-6:.0f},{y+29:.0f}Q{x+16:.0f},{y+10:.0f} {x+25:.0f},{y-14:.0f}" stroke="#fff" stroke-width="5" opacity=".6" fill="none" stroke-linecap="round"/>')
    p.out('</g>')
    p.begin()
    for i, l in ((1, -.12), (2, .1)):
        j = (i+1) % 4; q = [T[i], T[j], B[j], B[i]]
        L1, R1 = lerp(B[i], B[j], .31), lerp(B[i], B[j], .69)
        p.face([T[i], L1, B[i]], K, l-.06); p.face([T[j], B[j], R1], K, l-.1)
        p.face([T[i], T[j], R1, L1], K, l+.1, pat=('star', '#FFF6D6', 1.05), pop=.75)
        p.goldline(lerp(T[i], L1, .06), lerp(T[j], R1, .06), w=4)
    p.end(3)
    return p

def christmas_envelope():
    p = Pic('#D9D2F4', 590); V = '#8E7CE0'; L, R, c = 123, 720, 421.5
    p.begin()
    p.face([(L, 364), (R, 364), (R, 739), (L, 739)], V, -.05, line=0)
    p.face([(L, 364), (346, 590), (346, 666), (272, 739), (L, 739)], V, .1); p.face([(R, 364), (498, 590), (498, 666), (571, 739), (R, 739)], V, -.12)
    p.face([(346, 666), (498, 666), (571, 739), (272, 739)], V, .02); p.end(3)
    p.begin(); p.face([(L, 364), (R, 364), (R, 436), (607, 548), (236, 548), (L, 436)], V, .18, d=((L, 364), (R, 600)), pat=('snow', '#FFFFFF', 1.15), pop=.75)
    p.goldline((L+3, 434), (237, 544), (606, 544), (R-3, 434), w=5); p.end(2)
    p.begin(); p.face([(346, 514), (498, 514), (498, 666), (346, 666)], V, -.02, pat=('grid', '#FFE7A8', 1), pop=.4); p.goldline((352, 520), (492, 520), (492, 660), (352, 660), w=4, close=True); p.end(2)
    p.begin(); p.out(f'<circle cx="{c}" cy="590" r="50" fill="{p.rad((405, 572), 80, [(0, "#F0606A", 1), (.6, "#C81F35", 1), (1, "#8C0F25", 1)])}"/><circle cx="{c}" cy="590" r="39" fill="none" stroke="#8C0F25" stroke-width="2.5" opacity=".6"/>'); p.end(2)
    p.out(snowflake(c, 590, 30, '#FFE3A0', 3.4))
    return p

def christmas_snowflake():
    p = Pic('#A9CBEA', 610); c = (409, 430)
    p.begin()
    for k in range(6):
        a = 60*k; V, I, T = pol(c, 180, a), pol(c, 83, a), pol(c, 284, a)
        for s in (-1, 1):
            S, M, E_ = pol(c, 220, a+s*21.3), pol(c, 156, a+s*30), pol(c, 163, a+s*17.4)
            l = .5*math.cos(math.radians(a+s*28+35))
            p.face([S, M, E_], '#4FA9E0', .08+l*.25, line=1.3)
            p.face([T, S, E_], ICE, .3+l*.35, line=1); p.face([T, E_, V], ICE, .12+l*.4, line=1)
            p.face([c, I, E_, M], ICE, .15-l*.45, line=1); p.face([I, E_, V], '#BFDDF4', .25+l*.45, line=1.2)
    p.end(3)
    p.out(star(*c, 17, GOLD, 6, .5)); p.ball(*c, 9, '#FFF1C2')
    return p

def christmas_stocking():
    p = Pic('#F3CDCB', 610); G = '#2BA36B'
    p.begin(); p.raw(f'<path d="M232,216C196,150 262,120 262,176C262,196 250,208 240,216" fill="none" stroke="{GOLD}" stroke-width="9" stroke-linecap="round"/>', [(215, 140)]); p.end(1)
    p.begin(); p.face([(249, 172), (431, 209), (245, 209)], WHITE, -.12); p.end(1)
    p.begin(); p.face([(599, 553), (633, 632), (612, 686), (472, 727), (450, 700)], G, -.32); p.end(1)
    p.begin()
    p.face([(211, 320), (431, 320), (431, 459), (211, 594)], G, .08, pat=('snow', '#FFFFFF', 1.1), pop=.8)
    p.face([(211, 594), (431, 459), (599, 553), (624, 627), (600, 682), (448, 725)], G, -.06, d=((300, 480), (560, 740)), pat=('snow', '#FFFFFF', 1.1, 30), pop=.75)
    p.end(3)
    p.begin(); p.face([(211, 209), (431, 209), (431, 322), (211, 322)], '#FFFFFF', .0, g=.07, pat=('dot', '#C9DBEA', .8), pop=.5)
    p.goldline((213, 316), (429, 316), w=5); p.end(2)
    p.holly(321, 268, .95)
    return p

def christmas_tree():
    p = Pic('#CFE3CB', 620); G, c = '#6FA83F', 414
    p.ground((c, 726), 130, 14)
    p.begin(); q = [(316, 604), (411, 604), (411, 727), (366, 727)]
    p.face(q, WHITE, 0, pat=('line', '#D3202F', 1.6, 0), pop=.55); p.face(mir(q, c), WHITE, -.12, pat=('line', '#D3202F', 1.6, 0), pop=.55); p.end(1)
    p.begin(); T = (c, 172)
    p.face([T, (c, 610), (225, 610)], G, .06, d=((300, 300), (420, 620))); p.face([T, (602, 610), (c, 610)], G, -.14, d=((414, 300), (600, 620))); p.end(3)
    X = lambda y, f: c+(y-172)*.431*f
    for y0, dr in ((300, 26), (398, 34), (500, 40)):
        a, b = (X(y0, -.98), y0), (X(y0+22, .98), y0+22)
        n = int((b[0]-a[0])/11)
        for i in range(n+1):
            t = i/n; x, y = lerp(a, b, t); p.ball(x, y+dr*4*t*(1-t), 4.6, '#F2C04A')
    for (x, y), cl in zip([(395, 268), (432, 372), (360, 385), (475, 470), (408, 480), (330, 482), (292, 580), (368, 577), (452, 580), (533, 582)], ['#E0303E', '#4C8FD6', '#F27AB0', '#E0303E', '#F4B942', '#4C8FD6', '#E0303E', '#F4B942', '#F27AB0', '#4C8FD6']): p.ball(x, y, 15, cl, cap=True)
    p.raw('<g filter="url(#sh2)">'+star(c, 166, 38, '#F6BE36')+star(c, 163, 20, '#FFE9A0')+'</g>', [(c, 130)])
    return p

def crystal_ornament():
    p = Pic('#C9E0EE', 620); Y, B, R = '#F2C53D', '#2F9BD6', '#DC2B3B'
    T, L, Rr, Bt, N, C = (378, 172), (123, 421), (641, 486), (378, 727), (270, 546), (381, 452)
    p.goldline((378, 100), (378, 172), w=4)
    p.out('<circle cx="378" cy="96" r="12" fill="none" stroke="#D99A22" stroke-width="5"/>')
    p.begin()
    p.face([T, (561, 303), (519, 340)], B, -.22); p.face([(561, 303), Rr, (519, 340)], R, -.25)
    st = ('star', '#FFFBE6', 1.2)
    p.face([T, (300, 443), L], Y, .18, pat=st, pop=.7); p.face([T, Rr, C], Y, 0, pat=st, pop=.6)
    p.face([L, (300, 443), N], R, .1); p.face([T, C, N], B, .12)
    p.face([L, N, Bt], Y, -.2); p.face([N, (378, 528), Bt], B, -.12); p.face([(378, 528), Rr, Bt], Y, -.1, pat=st, pop=.5)
    p.face([N, C, Rr], R, -.04)
    p.end(3)
    p.goldline((378, 727), (378, 748), w=4); p.ball(378, 758, 12, GOLD)
    p.raw(''.join(f'<path d="M378,768Q{378+d*1.2},790 {378+d*1.7},826" stroke="{GOLD if i%2 else "#C98B1C"}" stroke-width="3" fill="none"/>' for i, d in enumerate(range(-10, 11, 2))), [(378, 826)])
    return p

def dove():
    p = Pic('#BFD9EC', 620); W = '#FFF3DA'
    p.begin(); p.face([(366, 287), (605, 147), (583, 200), (400, 292), (320, 436), (304, 430)], W, -.16); p.end(1)
    p.begin(); p.face([(519, 676), (540, 700), (690, 740), (530, 727)], W, -.3); p.end(0)
    p.begin(); p.face([(187, 474), (200, 460), (244, 560), (522, 660), (525, 681), (240, 574)], W, -.2); p.end(1)
    p.begin(); p.face([(478, 475), (690, 740), (533, 714), (490, 540)], W, .02, d=((480, 500), (680, 740)), pat=('line', '#C9A86A', 1.5, 52), pop=.3); p.end(2)
    p.begin(); p.face([(163, 431), (178, 427), (138, 483)], W, -.25)
    p.face([(174, 427), (322, 430), (244, 565), (195, 472)], W, .2); p.end(2)
    p.begin(); p.face([(400, 287), (244, 565), (474, 477)], W, .3); p.face([(244, 565), (474, 477), (497, 558), (522, 665)], W, .08); p.end(2)
    p.begin(); p.face([(400, 287), (650, 163), (478, 475)], W, .42, d=((480, 230), (560, 420)), pat=('line', '#C9A86A', 1.6, -27), pop=.32); p.end(3)
    p.face([(174, 427), (196, 472), (138, 483)], '#F0A640', .05)
    p.out('<circle cx="213" cy="462" r="7" fill="#3B2A3F"/><circle cx="210.500" cy="459.500" r="2.200" fill="#fff"/>')
    o = '<path d="M146,478C122,500 104,528 98,572" fill="none" stroke="#4F7A3A" stroke-width="4" stroke-linecap="round"/>'
    for x, y, r in ((128, 496, 200), (122, 503, 75), (112, 522, 205), (108, 532, 80), (101, 552, 200), (99, 566, 92)):
        o += f'<path d="M0,0Q16,-13 38,0Q16,13 0,0Z" transform="translate({x},{y}) rotate({r})" fill="#69A24C" stroke="#3F6B2C" stroke-width="1"/><path d="M4,0H32" transform="translate({x},{y}) rotate({r})" stroke="#CFE8B4" stroke-width="1.2"/>'
    p.raw(f'<g filter="url(#sh1)">{o}</g>', [(70, 604)])
    return p

def _nstar(p, n, Ro, Ri, cols, c=(400, 400), pat=None, pop=.6, sh=3):
    p.begin()
    for k in range(n):
        a = 360*k/n; T = pol(c, Ro, a)
        for s in (-1, 1):
            I = pol(c, Ri, a+s*180/n); l = .27*math.cos(math.radians(a+s*(90-180/n*.6)+34))
            p.face([c, T, I], cols[k % len(cols)], l+.03, d=(lerp(c, T, .5), I) if l < 0 else (I, lerp(c, T, .5)), g=.1, pat=pat, pop=pop)
    p.end(sh)

def five_pointed_star():
    p = Pic('#F6E2B8', 610)
    _nstar(p, 5, 300, 118, ['#F2D23C', '#5CB4E4', '#E586BA', '#EC5560', '#F29556'], pat=('dot', '#FFFFFF', .75), pop=.33)
    p.ball(400, 400, 13, GOLD)
    return p

def four_pointed_star():
    p = Pic('#C6CDEB', 640); c = (400, 400)
    _nstar(p, 4, 282, 113, ['#F0B01E'], pat=('star', '#FFF6D0', 1), pop=.5)
    p.begin()
    for k in range(8):
        a = 45*k; p.face([c, pol(c, 48, a), pol(c, 48, a+45)], '#F6C443', .12+.32*math.cos(math.radians(a+22.5+34)), line=1.2)
    p.end(1)
    return p

def heart_with_wings():
    p = Pic('#F7CBD3', 650); c = 382; H = '#E8364F'
    for sgn in (-1, 1):
        a0, piv = [-9, 2, 13, 24, 35], (c+sgn*96, 500)
        for i in range(4, -1, -1):
            L = 262-i*22
            tip = lambda a, l: (piv[0]+sgn*l*math.cos(math.radians(a)), piv[1]+l*math.sin(math.radians(a)))
            A, B_, D = tip(a0[i]-5, L), tip(a0[i]+1, L-14), tip(a0[i]+6.5, L-34)
            p.begin(); p.face([piv, A, B_], '#FFFFFF', -.02 if sgn < 0 else -.08, g=.05, line=1.2); p.face([piv, B_, D], '#E3EAF6', -.05 if sgn < 0 else -.12, g=.06, line=1.2); p.end(1)
    p.begin()
    h = [(c, 411), (335, 365), (281, 365), (235, 411), (235, 526), (c, 673)]
    p.face(h, H, .1, d=((260, 380), (390, 640)), pat=('star', '#FFE9C4', 1.1), pop=.5); p.face(mir(h, c), H, -.13, d=((382, 380), (520, 640)), pat=('star', '#FFE9C4', 1.1), pop=.42)
    p.end(3)
    return p

def kusudama_chrysanthemum():
    p = Pic('#F2D3E6', 620); K, Y = '#E35FA8', '#F6D667'
    p.ground((420, 700), 260, 26)
    F = [(250, 278), (426, 278), (549, 398), (549, 572), (428, 696), (253, 696), (130, 577), (130, 402)]
    T = [(251, 222), (418, 201), (592, 201), (667, 224), (600, 254), (426, 278), (250, 278), (181, 253)]
    R = [(600, 254), (667, 224), (715, 325), (715, 502), (667, 647), (600, 673), (549, 572), (549, 398)]
    p.begin()
    for a, b, c_ in ((F[1], T[4], F[2]), (T[7], F[0], F[7]), (F[6], F[5], (178, 674)), (F[4], F[3], R[5])):
        m = ((a[0]+b[0]+c_[0])/3, (a[1]+b[1]+c_[1])/3)
        for q, l in (((a, b, m), -.5), ((b, c_, m), -.32), ((c_, a, m), -.42)): p.face(list(q), K, l)
    for O, ctr, l0 in ((R, (640, 448), -.2), (T, (423, 236), .2), (F, (339, 487), .02)):
        n = 8; In = [lerp(mid(O[i], O[(i+1) % n]), ctr, .26) for i in range(n)]
        for i in range(n):
            j = (i+1) % n; m = mid(O[i], O[j]); w = .1*math.cos(math.radians(45*i+30))
            p.face([O[i], m, In[i]], K, l0+.06+w, line=1.1); p.face([m, O[j], In[i]], K, l0-.05+w, line=1.1)
            p.face([O[j], In[j], In[i]], K, l0+.16+w, line=1.1)
            q = mid(In[i], In[j])
            p.face([ctr, In[i], q], Y, l0*.8+.14+w, d=(q, ctr), line=1); p.face([ctr, q, In[j]], Y, l0*.8-.05+w, d=(q, ctr), line=1)
    p.end(3)
    p.ball(339, 487, 17, '#F29A2E'); p.out(''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#F29A2E" stroke="#B4600F" stroke-width="1"/>' for x, y, a, b in ((640, 448, 8, 15), (423, 236, 17, 6))))
    return p

def kusudama_sonobe_star():
    p = Pic('#D6E6CF', 610); G, V, O = '#62B04C', '#B478D2', '#F08A3C'
    a, b, c, d, f, g, h, i, j, k, l, m, n, o, q = (488, 148), (248, 217), (332, 288), (171, 349), (145, 426), (170, 580), (295, 487), (452, 383), (556, 330), (633, 300), (699, 444), (513, 533), (562, 671), (380, 666), (331, 720)
    p.ground((400, 705), 220, 24)
    st, sn, dt = ('star', '#FFF9DC', .95), ('snow', '#FFFFFF', .85), ('dot', '#FFFFFF', .8)
    p.begin()
    for t, col, L, pt in [((d, f, (171, 412)), O, -.3, None), ((f, g, (171, 408)), G, -.3, None), ((a, b, c), O, .22, dt), ((b, d, c), G, .3, sn), ((a, c, i), G, .14, sn), ((a, i, j), G, -.08, sn),
                          ((a, j, k), V, 0, st), ((j, k, l), V, -.24, st), ((i, j, l), V, -.12, st), ((i, l, m), V, .04, st), ((c, d, i), V, .26, st), ((d, i, h), V, .08, st),
                          ((d, h, g), O, .04, dt), ((h, i, o), G, .1, sn), ((i, m, o), G, -.14, sn), ((h, o, g), V, -.04, st), ((m, o, n), O, -.14, dt), ((m, l, n), G, -.26, sn), ((g, o, q), O, -.26, dt), ((o, n, q), G, -.36, None)]:
        p.face(list(t), col, L, pat=pt, pop=.42)
    p.end(3)
    return p

def lucky_star():
    p = Pic('#F9E3B6', 600); Y = '#F5B92E'; c = (400, 410)
    S = [pol(c, 300 if i % 2 == 0 else 172, 36*i) for i in range(10)]
    n = 10; D = ''
    for i in range(n):
        P0, P1, P2 = S[i-1], S[i], S[(i+1) % n]; k = 46 if i % 2 == 0 else 60
        u = lerp(P1, P0, k/math.dist(P0, P1)); v = lerp(P1, P2, k/math.dist(P1, P2))
        D += f'{"L" if D else "M"}{u[0]:.1f},{u[1]:.1f}Q{P1[0]:.1f},{P1[1]:.1f} {v[0]:.1f},{v[1]:.1f}'
    D += 'Z'
    p.begin()
    p.raw(f'<path d="{D}" fill="{p.rad((350, 330), 360, [(0, shade(Y, .42), 1), (.5, Y, 1), (1, shade(Y, -.3), 1)])}"/>', [pol(c, 262, 72*k) for k in range(5)])
    p.defs.append(f'<clipPath id="ls"><path d="{D}"/></clipPath>')
    o = '<g clip-path="url(#ls)">'
    for i in range(5):   # each point: lighter left flank, darker right flank
        t, u, v = pol(c, 330, 72*i), 0, pol(c, 260, 72*i+36)
        o += f'<path d="M{c[0]},{c[1]}L{t[0]:.0f},{t[1]:.0f}L{v[0]:.0f},{v[1]:.0f}Z" fill="{shade(Y, -.1)}"/><path d="M{c[0]},{c[1]}L{t[0]:.0f},{t[1]:.0f}" stroke="{shade(Y, -.4)}" stroke-width="1.3" opacity=".45"/>'
    A, B_, C = pol(c, 292, 216), pol(c, 292, 72), pol(c, 292, 144)
    m = (438, 462)
    c1, c2 = f'M{A[0]:.0f},{A[1]:.0f}Q{m[0]-70:.0f},{m[1]-20:.0f} {B_[0]:.0f},{B_[1]:.0f}', f'M452,466Q470,560 {C[0]:.0f},{C[1]:.0f}'
    o += f'<path d="M452,452Q480,430 {B_[0]:.0f},{B_[1]:.0f}L{B_[0]:.0f},{C[1]:.0f}L{C[0]:.0f},{C[1]:.0f}Q470,560 452,452Z" fill="#8A4A12" opacity=".16"/>'
    for q in (c1, c2): o += f'<path d="{q}" fill="none" stroke="#7A3F0C" stroke-width="5" opacity=".16" transform="translate(1.500,3)"/><path d="{q}" fill="none" stroke="#A8660F" stroke-width="2.4"/>'
    p.raw(o+f'</g><path d="{D}" fill="none" stroke="#A8660F" stroke-width="2" opacity=".7"/>'); p.end(3)
    return p

def paper_envelope():
    p = Pic('#F6DCC0', 590); O = '#F2A65E'; L, R, c = 108, 735, 421.5; a, b = (262, 523), (581, 523)
    p.begin(); p.face([(L, 368), a, (L, 676)], O, .04); p.face([(R, 368), (R, 676), b], O, -.16); p.end(3)
    p.begin(); p.face([(L, 368), (R, 368), b, a], O, .2, d=((250, 368), (560, 560)), pat=('snow', '#FFFFFF', 1.15), pop=.8); p.end(2)
    p.begin(); p.face([a, b, (R, 676), (R, 739), (L, 739), (L, 676)], O, .06, d=((250, 523), (640, 760)), pat=('dot', '#FFFFFF', 1), pop=.35)
    p.goldline((L+3, 673), a, b, (R-3, 673), w=5); p.end(2)
    r = '#D3202F'
    p.begin(); p.face([(c-13, 368), (c+13, 368), (c+13, 739), (c-13, 739)], r, 0, d=((c-13, 0), (c+13, 0)), line=1); p.end(1)
    p.bow(c, 523, 1.35, r)
    return p

def santa():
    p = Pic('#CBE0E6', 640); c, R = 390, '#DE2F40'
    X = lambda y: (y-172)*.4187
    p.begin(); f = [(c-X(457), 450), (c+X(457), 450), (525, 496), (c, 725), (255, 496)]
    p.face([(c-X(450), 450), (c+X(450), 450), (c+X(500), 500), (c+60, 727), (c-60, 727), (c-X(500), 500)], '#FFFFFF', 0, g=.05); p.end(3)
    p.out('<path d="M%.0f,452H%.0fL%.0f,520Q390,536 %.0f,520Z" fill="#F9D3B8"/>' % (c-X(452)+1, c+X(452)-1, c+X(500)-14, c-X(500)+14))
    p.out(f'<path d="M390,512C372,500 330,512 316,540C300,566 318,640 390,712C462,640 480,566 464,540C450,512 408,500 390,512Z" fill="{p.grad((330, 500), (450, 700), [(0, "#FFFFFF"), (1, "#D5DFEE")])}" filter="url(#sh1)"/>')
    p.out('<g fill="none" stroke="#B9C7DE" stroke-width="2.500" stroke-linecap="round"><path d="M340,560q6,46 34,82M364,566q4,44 22,88M416,566q-4,44 -22,88M440,560q-6,46 -34,82"/></g>')
    p.begin(); q = [(254, 496-18), (c-4, 703), (c-4, 727), (157, 727)]; q[0] = (c-X(496), 496)
    for s in (0, 1):
        z = mir(q, c) if s else q
        p.face(z, R, -.16 if s else .06, d=((210, 540), (380, 727)) if not s else ((420, 560), (610, 727)), pat=('snow', '#FFFFFF', .9), pop=.4)
        p.crease(z[3], mid(z[0], z[1]), op=.35)
    p.end(2)
    p.out('<path d="M390,528C376,514 340,520 326,546C348,554 376,550 390,538C404,550 432,554 454,546C440,520 404,514 390,528Z" fill="#fff" stroke="#C7D3E6" stroke-width="1.500" filter="url(#sh1)"/><path d="M376,556Q390,570 404,556Z" fill="#C2263A"/>')
    p.out('<circle cx="352" cy="489" r="7.500" fill="#2E2233"/><circle cx="428" cy="489" r="7.500" fill="#2E2233"/><circle cx="349.500" cy="486.500" r="2.500" fill="#fff"/><circle cx="425.500" cy="486.500" r="2.500" fill="#fff"/><g fill="#F0697F" opacity=".5"><ellipse cx="322" cy="508" rx="15" ry="9"/><ellipse cx="458" cy="508" rx="15" ry="9"/></g>')
    p.ball(390, 513, 13, '#EE7A6A')
    p.begin(); T = (c, 172); p.face([T, (c, 420), (c-X(415), 420)], R, .12, d=((330, 240), (400, 420))); p.face([T, (c+X(415), 420), (c, 420)], R, -.12, d=((390, 240), (480, 420))); p.end(2)
    p.begin(); p.face([(276, 413), (504, 413), (c+X(460), 460), (c-X(460), 460)], '#FFFFFF', 0, g=.07, pat=('dot', '#C9DBEA', .8), pop=.6); p.goldline((278, 416), (502, 416), w=4); p.end(2)
    p.pompom(c, 170, 28)
    return p

def santa_hat():
    p = Pic('#CFE3EA', 640); R = '#E02A38'; sn = ('snow', '#FFFFFF', .9)
    p.begin(); p.face([(592, 250), (690, 358), (664, 378), (570, 345)], R, -.2); p.end(2)
    p.begin(); p.face([(592, 250), (410, 295), (318, 402), (336, 460), (521, 556)], R, .02, d=((400, 300), (560, 540)), pat=sn, pop=.5); p.end(3)
    p.begin(); p.face([(330, 458), (524, 553), (502, 640), (330, 552)], '#FFFFFF', 0, g=.07, pat=('dot', '#C9DBEA', .8), pop=.6); p.end(2)
    p.pompom(699, 382, 40)
    p.begin(); p.face([(285, 259), (404, 306), (390, 329), (305, 341)], R, -.18); p.end(2)
    p.begin(); p.face([(285, 259), (172, 355), (125, 517), (347, 517)], R, .1, d=((180, 300), (330, 540)), pat=sn, pop=.5); p.end(3)
    p.begin(); p.face([(122, 512), (349, 512), (366, 586), (103, 586)], '#FFFFFF', 0, g=.07, pat=('dot', '#C9DBEA', .8), pop=.6); p.end(2)
    p.pompom(417, 323, 35)
    p.holly(170, 548, .62); p.holly(446, 578, .62, 26)
    return p

def six_pointed_star():
    p = Pic('#E3D3B5', 620); Y = '#EDA51F'; c = (400, 430)
    tri = lambda r, a, o=(0, 0): [(x+o[0], y+o[1]) for x, y in (pol(c, r, a+120*k) for k in range(3))]
    p.begin(); p.face(tri(292, 60, (-7, 0)), Y, -.32); p.end(1); p.begin(); p.face(tri(292, 0, (0, -12)), Y, -.25); p.end(1)
    p.begin(); p.face(tri(290, 60), Y, -.08, pat=('star', '#FFF6D0', 1), pop=.45); p.end(2)
    A, B_, C = tri(292, 0); m = mid(B_, C)
    p.begin(); p.face([A, m, C], Y, .22, d=((300, 260), (400, 560)), pat=('snow', '#FFFFFF', 1.25), pop=.7); p.face([A, B_, m], Y, .06, d=((400, 260), (560, 580)), pat=('snow', '#FFFFFF', 1.25), pop=.6)
    i = [lerp(q, c, .09) for q in (A, B_, C)]; p.goldline(*i, w=4, close=True); p.end(3)
    return p

def star_box():
    p = Pic('#C3CEE6', 640); W, S = '#E4ECF9', '#8FA3CF'
    A, B_, C, D = (267, 377), (455, 342), (541, 469), (359, 506); t = (345, 640)
    p.ground((390, 632), 190, 20)
    p.begin()
    p.face([(541, 469), (584, 583), (535, 546)], S, -.25)
    p.face([(216, 470), (335, 495), t, (268, 549), (208, 498)], S, .1); p.face([(330, 495), (362, 500), t], S, .26); p.face([(357, 500), (418, 512), t], S, .0); p.face([(415, 505), (545, 540), (584, 583), (482, 597), t], S, -.12)
    p.end(2)
    p.begin(); f1, f2, f3 = (448, 440), (332, 462), (482, 482)
    p.face([A, B_, f1, f2], S, .12); p.face([B_, C, f3, f1], S, -.1); p.face([f2, f1, f3, D], S, .3); p.end(0)
    for x, y, r, k in ((398, 432, 25, '#E0303E'), (440, 445, 24, '#F4B942'), (408, 468, 23, '#3FA66B')): p.ball(x, y, r, k)
    st = ('star', '#E9B23C', 1.0)
    for q, m, l in (([A, B_], (296, 227), .1), ([B_, C], (687, 326), -.05), ([A, D], (78, 446), .2), ([D, C], (559, 551), .02)):
        n = mid(*q); p.begin(); p.face([q[0], m, n], W, l+.12, line=1.3, pat=st, pop=.75); p.face([m, q[1], n], W, l-.1, line=1.3, pat=st, pop=.65); p.end(2)
    p.goldline(A, B_, C, D, w=4, close=True)
    return p

def easy_origami_packaging_box():
    """shown as "Gift Box" in the app"""
    p = Pic('#FFFFFF', 600); G, N, R = '#6FC4A0', '#2C6A80', '#D3202F'
    A, B_, C, D = (267, 314), (621, 275), (521, 172), (197, 219)   # mouth
    f = [A, B_, (616, 592), (291, 641)]; s = [(259, 317), A, (291, 641), (252, 507)]
    p.begin(); p.face([(519, 158), (680, 309), B_], G, .12); p.end(1)
    p.begin(); p.face([D, C, B_, A], N, -.42); p.face([C, B_, (521, 283)], N, -.68); p.end(1)
    p.begin(); p.face(s, G, -.42); p.ribbon(s, 'v', '#A81A28', .44, .58)
    p.face(f, G, .1); p.crease((291, 641), (449, 462), op=.35); p.crease((616, 592), (449, 462), op=.35)
    p.ribbon(f, 'v', R, .44, .58); p.end(3)
    p.begin(); p.face([A, B_, (449, 446)], N, .12); p.goldline((272, 318), (449, 446), (617, 280), w=4); p.end(2)
    p.begin(); p.face([(185, 203), (120, 387), A], G, .3); p.end(2)
    h = 'M449,505C420,480 400,456 402,434C405,410 436,406 449,432C462,406 493,410 496,434C498,456 478,480 449,505Z'
    p.begin(); p.out(f'<path d="{h}" fill="#F3C24B"/><path d="M449,432C462,406 493,410 496,434C498,456 478,480 449,505Z" fill="#DDA63A"/><path d="{h}" fill="none" stroke="#8A5A12" stroke-width="1.8" opacity=".75"/>'); p.end(2)
    return p

def easy_origami_fir_tree():
    p = Pic('#FFFFFF', 620); G, c = '#2FA35F', 400
    p.begin(); q = [(300, 520), (c, 520), (c, 655), (354, 655)]
    p.face(q, G, -.2); p.face(mir(q, c), G, -.45); p.end(1)
    p.begin(); T = (c, 146); p.face([T, (c, 526), (242, 526)], G, .1); p.face([T, (558, 526), (c, 526)], G, -.2); p.end(3)
    X = lambda y, f: c+(y-146)*.4158*f
    for y0, dr in ((262, 22), (352, 30), (444, 36)):   # red paper garland
        a, b = (X(y0, -1), y0), (X(y0+16, 1), y0+16); m = mid(a, b)
        d = f'M{a[0]:.1f},{a[1]}Q{m[0]:.1f},{m[1]+dr*2:.1f} {b[0]:.1f},{b[1]}V{b[1]+9}Q{m[0]:.1f},{m[1]+dr*2+11:.1f} {a[0]:.1f},{a[1]+9}Z'
        p.begin(); p.out(f'<path d="{d}" fill="#D3202F" stroke="#7A1020" stroke-width="1"/>'); p.end(1)
    for (x, y), k in zip([(386, 236), (418, 330), (366, 338), (346, 428), (404, 428), (452, 436), (296, 503), (358, 507), (440, 509), (506, 505)], ['#F4B942', '#F27AB0', '#4C8FD6', '#F4B942', '#FFFFFF', '#4C8FD6', '#F27AB0', '#4C8FD6', '#F4B942', '#FFFFFF']): p.ball(x, y, 13, k, cap=True)
    p.raw('<g filter="url(#sh2)">'+star(c, 142, 34, '#F6BE36')+star(c, 139.5, 18, '#FFE9A0')+'</g>', [(c, 108)])
    p.bow(c, 588, .85, GOLD)
    return p

def easy_4_point_star():
    p = Pic('#FFFFFF', 630); c = (400, 400)
    p.goldline((400, 92), (400, 122), w=4); p.out('<circle cx="400" cy="80" r="12" fill="none" stroke="#DDA63A" stroke-width="5"/>'); p.pts.append((400, 66))
    _nstar(p, 4, 282, 142, ['#F6C93A'], c)
    _nstar(p, 4, 112, 48, ['#D3202F'], c, sh=2)
    p.ball(400, 400, 14, '#F6C93A')
    return p

ALL = [angel, box, box_shallow_lid, candle, candy_box, christmas_envelope, christmas_snowflake, christmas_stocking, christmas_tree, crystal_ornament, dove, five_pointed_star, four_pointed_star,
       heart_with_wings, kusudama_chrysanthemum, kusudama_sonobe_star, lucky_star, paper_envelope, santa, santa_hat, six_pointed_star, star_box, easy_origami_packaging_box, easy_origami_fir_tree, easy_4_point_star]
