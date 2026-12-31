"""Amuebla un departamento de verdad, dentro del edificio, siguiendo el plano. Lo usa edificio.py con el modo 360."""
import bpy, math, os, random
import numpy as np
import taller3d as T, muebles as M
from taller3d import Mat, simple, malla, luz
M.CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders', 'telas')
def amoblar(P, letra, X0, Y0, FO, z, h, tarde):
    lu = P['lugares'][letra]; t = P['tipos'][lu['tipo']]; W, H = t['ancho'], t['fondo']; s = next(a for a in t['ambientes'] if a['n'].startswith('Sala')); k = next(a for a in t['ambientes'] if a['n'] == 'Cocina'); sy = -1 if lu['espejoY'] else 1; oy = Y0+FO if sy < 0 else Y0
    p = lambda a, u, v=0.: (X0+lu['x']+a, oy+sy*u, z+v); x0, x1, yf = s['x'], s['x']+s['w'], s['h']; cx = (x0+x1)/2
    roble = M.madera('i roble', (.27, .155, .082), (.50, .32, .19), 2); nogal = M.madera('i nogal', (.075, .040, .023), (.21, .115, .062), 0); lino = M.tela('i lino', (.56, .52, .45)); terra = M.tela('i terracota', (.42, .13, .06)); azul = M.tela('i indigo', (.045, .08, .15)); rizo = M.rizo('i rizo', (.68, .63, .55)); piedra = M.piedra('i piedra', (.56, .50, .42), (.70, .65, .57), (.40, .31, .22), .22, 1.5)
    piso = M.piso('i piso', (.27, .17, .10), (.50, .35, .22)); blanco = simple('i blanco', (.74, .72, .68), .5); hierro = simple('i hierro', (.022, .02, .019), .42, .6); laton = simple('i laton', (.60, .37, .17), .28, 1.); cer = M.piedra('i ceramica', (.55, .50, .43), (.64, .59, .52), (.42, .35, .28), .5, 6.); barro = M.piedra('i barro', (.30, .115, .06), (.42, .18, .10), (.22, .08, .045), .6, 5.); tierra = simple('i tierra', (.04, .028, .018), .95); pared = simple('i pared', (.73, .69, .625), .88); seca = simple('i seca', (.52, .38, .21), .9)
    led = simple('i led', (1, .68, .38), .5, 0, 7.); pant = simple('i pantalla', (1, .74, .46), .8, 0, 3.6); negro = simple('i negro', (.008, .009, .010), .12); acero = simple('i acero', (.55, .55, .54), .26, 1.)
    def caja(a, b, u, v, z0, z1, mat, bis=.004): c = p((a+b)/2, (u+v)/2, (z0+z1)/2); return M.caja(c, (abs(b-a), abs(v-u), z1-z0), mat, bis)
    caja(.2, W-.06, .2, H-.06, 0, .02, piso, 0); M.CORR = 0
    # dinteles, puertas y zocalos segun el plano
    for q in t['puertas']:
        e = q['eje'] == 'x'; a, b, u, v = (q['x'], q['x']+q['l'], q['y']-.05, q['y']+.05) if e else (q['x']-.05, q['x']+.05, q['y'], q['y']+q['l'])
        if q.get('principal'): u, v = H-.10, H-.055
        else: caja(a, b, u, v, 2.1, h, pared, 0)
        if q.get('vano'):                    # canto limpio: tapa el encuentro de dos muros
            for m in ((a-.001, a+.006), (b-.006, b+.001)) if e else ((u-.001, u+.006), (v-.006, v+.001)): caja(*((*m, u-.004, v+.004) if e else (a-.004, b+.004, *m)), 0, 2.1, pared, 0)
            continue
        g = .012
        if q.get('abierta'):                 # hoja abierta a 90 grados
            y0, d = q['l'], q.get('abre', 1 if e else -1); bi = (q['x'] if e else q['y'])+(q['l']-.045 if q.get('bisagra') else .005); fi = (q['y'] if e else q['x'])
            hoja = lambda s0, s1, d0, d1, z0, z1, mat, bis=.003: caja(*sorted((bi+s0, bi+s1)), *sorted((fi+d*d0, fi+d*d1)), z0, z1, mat, bis) if e else caja(*sorted((fi+d*d0, fi+d*d1)), *sorted((bi+s0, bi+s1)), z0, z1, mat, bis)
            hoja(0, .04, .06, y0, .02, 2.09, roble)
            for l0, l1 in ((-.045, -.035), (.075, .085)): hoja(l0, l1, y0-.20, y0-.08, 1.01, 1.03, laton, .002); hoja(min(l0, 0) if l0 < 0 else .04, 0 if l0 < 0 else l1, y0-.09, y0-.07, 1.01, 1.03, laton, .002)
        else: caja(*((a+.02, b-.02, (u+v)/2-.02, (u+v)/2+.02) if e else ((a+b)/2-.02, (a+b)/2+.02, u+.02, v-.02)), .02, 2.09, roble, .003)
        for m in ((a-.05, a+.01), (b-.01, b+.05)) if e else ((u-.05, u+.01), (v-.01, v+.05)): caja(*((*m, u-g, v+g) if e else (a-g, b+g, *m)), 0, 2.15, nogal, .002)
        caja(*((a-.05, b+.05, u-g, v+g) if e else (a-g, b+g, u-.05, v+.05)), 2.09, 2.15, nogal, .002); mx, my = (b-.10, u+.0) if e else (b, v-.10)
        if q.get('abierta'): continue
        for d in (-1, 1): M.tubo([p(mx, (u+v)/2+d*.02, 1.02), p(mx, (u+v)/2+d*.07, 1.02), p(mx-.11, (u+v)/2+d*.07, 1.02)] if e else [p((a+b)/2+d*.02, my, 1.02), p((a+b)/2+d*.07, my, 1.02), p((a+b)/2+d*.07, my-.11, 1.02)], .008, laton)
    caja(W-.075, W-.06, .2, H-.06, .02, .10, blanco, .002); caja(x0+.05, x0+.065, .2, 3.1, .02, .10, blanco, .002)
    # sala
    yc = 1.95; sx = x0+.58; caja(sx-.46, sx+.46, yc-1.12, yc+1.12, .07, .15, nogal, .01); C = lambda a, u, v, d, m, rot=(0, 0, 0), pr=.7, sem=1, base=.92: M.cojin(p(a, u, v), d, m, (rot[0]*sy, rot[1], rot[2]*sy), pr, 4, sem, base)
    C(sx, yc, .24, (.92, 2.24, .20), lino)
    for i, d in enumerate((-.51, .51)): C(sx+.07, yc+d, .40, (.80, 1.02, .19), lino, sem=10+i); C(sx-.21, yc+d, .66, (.46, 1.0, .20), lino, (0, math.radians(74), 0), 2.0, 20+i, .6)
    C(sx-.42, yc, .46, (.16, 2.24, .56), lino)
    for d in (-1.12, 1.12): C(sx, yc+d, .38, (.92, .16, .44), lino)
    C(sx-.02, yc-.78, .70, (.46, .46, .15), terra, (.1, math.radians(66), .15), 3., 40, .55); C(sx+.0, yc+.80, .70, (.46, .46, .15), M.tejido('i tejc', 1.5, 'xy'), (-.1, math.radians(66), -.15), 3., 40, .55)
    dib = lambda x, y: np.where(((np.abs((np.abs((x/.5) % 1-.5)+np.abs((y/.7) % 1-.5))-.5) < .05))[:, None], [[.34, .22, .15]], [[.66, .60, .50]]); al = min(2.5, s['w']-1.9); M.alfombra(p(sx+.62+al/2-.3, yc, .022), al, 2.7, dib, .016, 230000)
    mx = sx+1.22; M.torno(p(mx, yc, .30), [(0, 0), (.41, 0), (.425, .008), (.425, .032), (.415, .04), (.415, .04), (0, .04)], piedra, 96, 0); M.torno(p(mx, yc, .03), [(0, 0), (.24, 0), (.24, .27), (0, .27)], nogal, 48, 0)
    M.torno(p(mx-.12, yc+.14, .34), [(0, 0), (.05, 0), (.085, .05), (.09, .10), (.06, .17), (.03, .21), (.034, .24), (.025, .235), (0, .19)], barro); M.ramas_secas(p(mx-.12, yc+.14, .53), .5, seca, 5, 9); M.caja(p(mx+.12, yc-.12, .355), (.27, .20, .03), simple('i libro', (.36, .12, .07), .6), .002, .3); M.caja(p(mx+.12, yc-.12, .383), (.24, .17, .025), simple('i libro2', (.60, .56, .48), .6), .002, .15)
    # muro del televisor
    caja(W-.44, W-.08, yc-1.05, yc+1.05, .26, .60, roble, .006); caja(W-.45, W-.08, yc-1.07, yc+1.07, .60, .625, piedra, .003); caja(W-.105, W-.075, yc-.66, yc+.66, .98, 1.73, negro, .006); M.torno(p(W-.27, yc+.86, .625), [(0, 0), (.06, 0), (.095, .10), (.08, .24), (.05, .30), (.055, .33)], cer); M.caja(p(W-.27, yc-.82, .66), (.20, .28, .07), simple('i caja', (.06, .10, .14), .7), .004)
    for i in range(17): caja(W-.09, W-.06, yc-1.05+i*.126, yc-1.0+i*.126, .02, .26, nogal, 0)
    caja(x0+.05, x0+.085, yc-.62, yc+.62, 1.38, 2.12, nogal, .004); M.caja(p(x0+.095, yc, 1.75), (.02, 1.16, .66), M.tejido('i arte', 1.15, 'yz'), 0)
    # lampara, planta y cortinas
    lx, ly = x0+.42, .52; M.torno(p(lx, ly, .02), [(0, 0), (.13, 0), (.13, .016), (.01, .02), (.01, 1.42), (0, 1.42)], laton, 40, 0); M.torno(p(lx, ly, 1.30), [(.18, 0), (.18, 0), (.135, .24), (.135, .24)], pant, 56, 0)
    m = Mat('i hoja'); u, v, _ = m.uv(); ne = ((u-.5).abs()*-26.).exp(); g = m.ruido(m.pos(), 6., 3.); hoja = m.fin(m.nodo('ShaderNodeMixShader', {0: .25, 1: m.bsdf(m.mix(ne, m.mix(g, (.018, .060, .016), (.050, .125, .034)), (.13, .21, .07)), .36), 2: m.nodo('ShaderNodeBsdfTranslucent', {0: (.11, .22, .04, 1)})}))
    M.torno(p(W-.42, .56, .02), [(0, 0), (.13, 0), (.15, .02), (.19, .30), (.195, .32), (.178, .32), (.17, .28), (0, .27)], cer); M.torno(p(W-.42, .56, .29), [(0, .01), (.172, 0)], tierra); M.planta(p(W-.42, .56, .28), 1.45, hoja, simple('i tronco', (.11, .075, .05), .9), 3, 11, 24, .13)
    m = Mat('i gasa'); r = m.ruido(m.pos(), 260., 2.); gasa = m.fin(m.nodo('ShaderNodeMixShader', {0: r*.25+.38, 1: m.nodo('ShaderNodeBsdfTransparent', {0: (.96, .95, .93, 1)}), 2: m.nodo('ShaderNodeMixShader', {0: .5, 1: m.nodo('ShaderNodeBsdfDiffuse', {0: (.80, .77, .71, 1)}), 2: m.nodo('ShaderNodeBsdfTranslucent', {0: (.80, .77, .71, 1)})})})); ve = max((q for q in t['ventanas'] if q['lado'] == 'frente'), key=lambda q: q['b']-q['a'])
    for a, b in ((ve['a']-.12, ve['a']+.62), (ve['b']-.62, ve['b']+.12)): A, B = p(a, .29), p(b, .29); M.cortina(A[0], B[0], A[1], z+.04, z+2.66, gasa, 8, .04, int(a*10))
    M.tubo([p(ve['a']-.2, .29, 2.68), p(ve['b']+.2, .29, 2.68)], .012, hierro)
    # comedor
    dx, dy = x1-1.35, yf-.85; M.torno(p(dx, dy, .70), [(0, 0), (.53, 0), (.545, .010), (.545, .026), (.535, .036), (.535, .036), (0, .036)], M.madera('i mesa', (.20, .108, .056), (.36, .21, .12), 0), 96, 0); M.torno(p(dx, dy, .02), [(0, 0), (.27, 0), (.27, .02), (.06, .06), (.05, .60), (.16, .68), (0, .68)], hierro, 48, 0)
    for i in range(4):
        an = math.pi/4+i*math.pi/2; ca, sa = math.cos(an), math.sin(an); q = p(dx+ca*.66, dy+sa*.66); a2 = math.atan2(sa*sy, ca); M.caja((q[0], q[1], z+.455), (.44, .44, .05), rizo, .02, a2)
        for r1 in (-.17, .17):
            for r2 in (-.17, .17): ex = q[0]+math.cos(a2)*r1-math.sin(a2)*r2; ey = q[1]+math.sin(a2)*r1+math.cos(a2)*r2; M.tubo([(ex, ey, z+.02), (ex, ey, z+(.80 if r1 > 0 else .43))], .012, nogal, 8)
        c = (q[0]+math.cos(a2)*.19, q[1]+math.sin(a2)*.19, z+.73); M.caja(c, (.03, .42, .20), rizo, .012, a2)
    M.torno(p(dx, dy, .736), [(0, .004), (.06, .004), (.12, .045), (.13, .07), (.125, .07), (.112, .045), (.05, .012), (0, .010)], cer); [M.esf(p(dx+.05*math.cos(a), dy+.05*math.sin(a), .80), .036, simple(f'i fruta{i}', c, .4)) for i, (a, c) in enumerate(((0, (.62, .10, .03)), (2.1, (.70, .30, .04)), (4.2, (.50, .42, .06))))]
    M.tubo([p(dx, dy, h), p(dx, dy, 1.80)], .003, hierro); M.torno(p(dx, dy, 1.58), [(.24, 0), (.24, 0), (.20, .12), (.06, .20), (.02, .22)], terra, 56, 0); M.esf(p(dx, dy, 1.66), .05, pant)
    # cocina
    a, b, kf = k['x']+.06, k['x']+k['w']-.02, H-.07; n = max(3, round((b-a)/.6)); w = (b-a)/n; caja(a, b, kf-.55, kf, .02, .10, hierro, 0); caja(a, b, kf-.62, kf, .90, .935, piedra, .003); caja(a, b, kf-.012, kf, .935, 1.46, piedra, 0); caja(a, b, kf-.33, kf-.30, 1.445, 1.455, led, 0)
    for i in range(n): u0, u1 = a+i*w+.003, a+(i+1)*w-.003; caja(u0, u1, kf-.58, kf-.02, .10, .87, blanco, .002); caja(u0, u1, kf-.35, kf-.01, 1.46, 2.30, roble, .002); caja(u0, u1, kf-.585, kf-.575, .872, .898, hierro, 0)
    caja(a+w*.6, a+w*.6+.58, kf-.56, kf-.06, .936, .944, negro, .002); fx = b-w*.7; caja(fx-.26, fx+.26, kf-.50, kf-.12, .930, .938, acero, .003); M.tubo([p(fx, kf-.09, .935), p(fx, kf-.09, 1.24), p(fx, kf-.13, 1.30), p(fx, kf-.22, 1.30), p(fx, kf-.26, 1.24)], .011, hierro, 10)
    M.torno(p(a+.16, kf-.2, .935), [(0, 0), (.05, 0), (.055, .14), (.03, .18), (.03, .21), (0, .21)], barro)
    # luz propia
    for ax, ay in ((cx, 1.2), (cx, 3.2), (k['x']+k['w']/2, k['y']+1.0), (W-1. if letra != 'B' else x0+.9, H-1.3)): M.torno(p(ax, ay, h-.004), [(0, 0), (.045, 0)], led, 24, 0); l = luz('SPOT', p(ax, ay, h-.02), p(ax, ay, 0), 26 if tarde else 15, (1, .78, .54)); l.data.spot_size = 1.9; l.data.spot_blend = .9; l.data.shadow_soft_size = .05
    for q, e in ((p(lx, ly, 1.42), 14), (p(dx, dy, 1.62), 12)): l = luz('POINT', q, (0, 0, 0), e, (1, .66, .36)); l.data.shadow_soft_size = .06
    c = p((ve['a']+ve['b'])/2, .24, 1.3); l = luz('AREA', c, (c[0], c[1]+sy, c[2]-.15), 14 if tarde else 60, (.55, .62, 1) if tarde else (.93, .96, 1), ve['b']-ve['a'], 2.3); l.visible_camera = l.visible_glossy = False
    if t.get('recorrido'): privado(P, t, p, caja, H, W, h, sy, tarde, locals())
    for q in [] if t.get('recorrido') else t['ambientes']:
        if q['n'] == 'Pasillo' or 'ormitorio' in q['n']: l = luz('POINT', p(q['x']+q['w']/2, q['y']+q['h']/2, 2.45), (0, 0, 0), 16, (1, .76, .52)); l.data.shadow_soft_size = .12
    ojo = p(cx+.30, 2.55, 1.45); d = (-.55, -sy); return ojo, math.atan2(*d)
def cuadricula(n, ejes, a, b, junta, lw, lh):
    """Ceramica de pared o piso con juntas; ejes: plano del mundo donde van las piezas."""
    m = Mat(n); e = dict(zip('xyz', m.xyz(m.pos()))); u, v = e[ejes[0]]/lw, e[ejes[1]]/lh; t = m.azar(m.comb(u.floor(), v.floor(), 2.)); g = m.ruido(m.pos(), 5., 4.)
    j = ((u.fract()-.5).abs().gt(.5-.0016/lw)).mx((v.fract()-.5).abs().gt(.5-.0016/lh)); return m.fin(m.bsdf(m.mix(j, m.mix(t*.5+g*.5, a, b), junta), j*.5+g*.10+.14, normal=m.bump(j.no(), .25, .001)))
def privado(P, t, p, caja, H, W, h, sy, tarde, Q):
    """Dormitorios, vestidor, pasillo y banos: cada mueble sale de la lista 'muebles' del plano (rectangulo y hacia donde mira)."""
    roble, nogal, lino, terra, azul, piedra, blanco, hierro, laton, cer, barro, pared, led, pant, negro, gasa, ve = (Q[k] for k in 'roble nogal lino terra azul piedra blanco hierro laton cer barro pared led pant negro gasa ve'.split()); calido = (1, .78, .54)
    losa = simple('i losa', (.80, .79, .76), .12); espejo = simple('i espejo', (.86, .88, .88), .015, 1.); toalla = M.rizo('i toalla', (.60, .55, .47)); sabana = M.tela('i sabana', (.70, .68, .64), contraste=.15); az = {k: cuadricula('i azulejo '+k, k, (.50, .44, .36), (.60, .54, .45), (.36, .32, .27), .30, .60 if k[1] == 'z' else .60) for k in ('xz', 'yz', 'xy')}
    m = Mat('i mampara'); vid = m.fin(m.nodo('ShaderNodeMixShader', {0: .07, 1: m.nodo('ShaderNodeBsdfTransparent', {0: (.93, .97, .96, 1)}), 2: m.nodo('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 1: .01})}))
    lim = lambda q: (.2 if q['x'] < .01 else q['x']+.05, W-.06 if q['x']+q['w'] > W-.01 else q['x']+q['w']-.05, .2 if q['y'] < .01 else q['y']+.05, H-.06 if q['y']+q['h'] > H-.01 else q['y']+q['h']-.05)
    def forro(q, z0, z1, g, mat):            # reviste las cuatro paredes de un ambiente y respeta puertas y ventanas
        a, b, u, v = lim(q)
        for e, f, s, r0, r1 in (('x', u, 1, a, b), ('x', v, -1, a, b), ('y', a, 1, u, v), ('y', b, -1, u, v)):
            L = [((d['x'] if e == 'x' else d['y'])-.055, (d['x'] if e == 'x' else d['y'])+d['l']+.055, 0, 2.16) for d in t['puertas'] if d['eje'] == e and abs((d['y'] if e == 'x' else d['x'])-f) < .08]
            L += [(d['a'], d['b'], d['z0'], d['z1']) for d in t['ventanas'] if s == 1 and f == .2 and d['lado'] == ('frente' if e == 'x' else 'costado')]; L = sorted(k for k in L if k[1] > r0 and k[0] < r1); c = r0; mt = mat[e+'z'] if isinstance(mat, dict) else mat
            def tira(s0, s1, k0, k1):
                if s1-s0 > .004 and k1-k0 > .004: w = sorted((f, f+s*g)); caja(*((s0, s1, *w) if e == 'x' else (*w, s0, s1)), k0, k1, mt, 0)
            for k in L: tira(c, k[0], z0, z1); tira(max(k[0], r0), min(k[1], r1), max(z0, k[3]), z1); tira(max(k[0], r0), min(k[1], r1), z0, min(z1, k[2])); c = max(c, k[1])
            tira(c, r1, z0, z1)
    for q in t['ambientes']:
        n = q['n']
        if n in ('Sala y comedor', 'Cocina', 'Ingreso') or n.startswith('Lavander'): continue
        a, b, u, v = lim(q); bano = n.startswith('Ba')
        if bano: forro(q, .02, h, .006, az); caja(a, b, u, v, .02, .027, az['xy'], 0)
        else: forro(q, .02, .10, .014, blanco)
        for i in range(2 if max(b-a, v-u) > 2.6 else 1):
            f = .5 if max(b-a, v-u) <= 2.6 else (.27, .73)[i]; ax, ay = (a+(b-a)*f, (u+v)/2) if b-a > v-u else ((a+b)/2, u+(v-u)*f); M.torno(p(ax, ay, h-.004), [(0, 0), (.045, 0)], led, 24, 0); l = luz('SPOT', p(ax, ay, h-.02), p(ax, ay, 0), {'Pasillo': 28, 'Vestidor': 17}.get(n, 20 if bano else 13), calido); l.data.spot_size = 2.2; l.data.spot_blend = .9; l.data.shadow_soft_size = .05
    # ventanas de los dormitorios: gasa y luz del cielo
    for d in t['ventanas']:
        if d is ve: continue
        fr = d['lado'] == 'frente'; w = d['b']-d['a']; me = (d['a']+d['b'])/2; c = p(me, .24, (d['z0']+d['z1'])/2) if fr else p(.24, me, (d['z0']+d['z1'])/2); hacia = p(me, 2., .9) if fr else p(2., me, .9)
        l = luz('AREA', c, hacia, (5 if tarde else 20)*w/2.1, (.55, .62, 1) if tarde else (.93, .96, 1), w, d['z1']-d['z0']); l.visible_camera = l.visible_glossy = False
        if fr:
            for a, b in ((d['a']-.12, d['a']+.36), (d['b']-.36, d['b']+.12)): A, B = p(a, .28), p(b, .28); M.cortina(A[0], B[0], A[1], p(0, 0, .04)[2], p(0, 0, 2.62)[2], gasa, 6, .035, int(a*10)+3)
            M.tubo([p(d['a']-.18, .28, 2.64), p(d['b']+.18, .28, 2.64)], .012, hierro)
        elif w > 1: caja(.205, .213, d['a']-.05, d['b']+.05, 1.95, 2.50, lino, 0); caja(.20, .26, d['a']-.05, d['b']+.05, 2.46, 2.52, blanco, .004); M.tubo([p(.21, d['a']-.05, 1.95), p(.21, d['b']+.05, 1.95)], .010, blanco)
    def pieza(k):                            # s: a lo largo del respaldo; d: desde el respaldo hacia el frente
        f = k['f']; x, y, w, hh = k['x'], k['y'], k['w'], k['h']; la, fo = (hh, w) if f[0] == 'x' else (w, hh)
        P2 = lambda s, d: {'x+': (x+d, y+s), 'x-': (x+w-d, y+s), 'y+': (x+s, y+d), 'y-': (x+s, y+hh-d)}[f]
        def B(s0, s1, d0, d1, z0, z1, mat, bis=.004): (a, u), (b, v) = P2(s0, d0), P2(s1, d1); return caja(min(a, b), max(a, b), min(u, v), max(u, v), z0, z1, mat, bis)
        F = ((1 if f == 'x+' else -1) if f[0] == 'x' else 0, (sy if f == 'y+' else -sy) if f[0] == 'y' else 0); return la, fo, B, (lambda s, d, z: p(*P2(s, d), z)), F
    nv = 0
    for k in t['muebles']:
        la, fo, B, C, F = pieza(k); eje = f[0] if (f := k['f']) else 'x'; dim = lambda s, d, z: (d, s, z) if eje == 'x' else (s, d, z); inc = lambda g: (-g*F[1], g*F[0], 0)
        if k['k'] == 'cama':
            gr = la > 1.4; B(-.04, la+.04, 0, .07, .06, 1.02, lino, .025); B(0, la, .07, fo, .10, .27, roble, .01); [B(s, s+.06, d, d+.06, .02, .10, nogal) for s in (.05, la-.11) for d in (.15, fo-.15)]
            M.cojin(C(la/2, .07+(fo-.07)/2, .38), dim(la-.02, fo-.09, .23), sabana, (0, 0, 0), .5, 4, 3, .93); ch = B(.005, la-.005, .09, fo-.01, .05, .485, blanco, .05); e = .62 if gr else .58
            M.manta(C(la/2, e+(fo-e)/2+.05, .60), *(dim(la+.44, fo-e+.28, 0)[:2]), M.tela('i edredon', (.66, .63, .57), 900., .2), (0, 0, 0), [ch], 45, 0); bpy.data.objects.remove(ch)
            ch = B(-.02, la+.02, .09, fo+.015, .05, .512, blanco, .06); M.manta(C(la/2, fo-.36, .60), *(dim(la+.50, .52, 0)[:2]), terra if gr else azul, (0, 0, 0), [ch], 45, 0); bpy.data.objects.remove(ch)
            for i in range(2 if gr else 1):
                s = la*(.26+.48*i) if gr else la/2; M.cojin(C(s, .27, .60), dim(.66, .44, .17), sabana, inc(.62), 1.6, 4, 50+i, .5); M.cojin(C(s, .46, .60), dim(.56, .38, .15), lino, inc(.80), 1.6, 4, 60+i, .5)
            M.cojin(C(la/2, .63, .60), dim(.50, .32, .13), terra if gr else M.tejido('i tejd', 1.6, 'xy'), inc(.95), 2.4, 4, 70, .5)
            if gr: M.alfombra(p(1.72, 3.42, .022), 1.9, .78, lambda x, y: np.where((np.abs(np.abs(y)-.30) < .018)[:, None], [[.34, .22, .15]], [[.66, .60, .50]]), .013, 70000)
            else: q = C(la/2, .012, 1.62); M.caja(q, dim(.98, .03, .62), nogal, .004); M.caja(C(la/2, .030, 1.62), dim(.92, .012, .56), M.tejido('i arte2', 1.5, 'xz' if eje == 'y' else 'yz'), 0)
        elif k['k'] == 'velador':
            nv += 1; B(0, la, 0, fo, .22, .50, roble, .006); B(.02, la-.02, fo-.004, fo+.006, .24, .355, nogal, .002); B(.02, la-.02, fo-.004, fo+.006, .365, .48, nogal, .002); [B(s, s+.03, d, d+.03, .02, .22, hierro, .002) for s in (.03, la-.06) for d in (.03, fo-.06)]
            c = C(la/2, .17, .50); M.torno(c, [(0, 0), (.05, 0), (.085, .06), (.075, .15), (.025, .20), (.02, .24), (0, .24)], cer if nv % 2 else barro); M.torno((c[0], c[1], c[2]+.21), [(.14, 0), (.14, 0), (.105, .19), (.105, .19)], pant, 48, 0); l = luz('POINT', (c[0], c[1], c[2]+.30), (0, 0, 0), 7, (1, .66, .36)); l.data.shadow_soft_size = .05
            if nv % 2: M.caja(C(la/2+.02, .33, .515), dim(.20, .14, .03), azul, .002, .2)
        elif k['k'] == 'ropero':
            B(0, la, 0, fo-.03, .02, 2.45, roble, .003); n = max(2, round(la/.55)); w = la/n
            for i in range(n): B(i*w+.003, (i+1)*w-.003, fo-.03, fo-.008, .09, 2.44, blanco, .002); s = (i+1)*w-.05 if i % 2 == 0 else i*w+.05; B(s-.008, s+.008, fo-.01, fo+.018, .95, 1.35, laton, .003)
        elif k['k'] == 'closet':
            for s in (0, la-.02): B(s, s+.02, 0, fo, .02, 2.40, roble, .002)
            B(0, la, 0, .015, .02, 2.40, roble, 0); [B(.02, la-.02, 0, fo, z, z+.02, roble, .002) for z in (.10, .42, 1.98, 2.38)]; B(.05, la-.05, fo-.05, fo-.03, 1.965, 1.98, led, 0); M.tubo([C(.02, fo/2, 1.86), C(la-.02, fo/2, 1.86)], .012, laton)
            l = luz('AREA', C(la/2, fo-.06, 1.95), C(la/2, fo*.3, 0), 5, calido, .5, .04); l.visible_camera = False
            r = random.Random(int(la*100)); tel = [M.tela(f'i ropa{i}', c, 1500.) for i, c in enumerate(((.60, .57, .52), (.05, .08, .15), (.36, .12, .06), (.16, .17, .13), (.42, .33, .22), (.72, .70, .66), (.03, .03, .035)))]; s = .09
            while s < la-.08:
                a = r.uniform(.16, .20); L = r.uniform(.72, 1.02); g = r.uniform(.012, .022); pf = [(-a, -L), (a, -L), (a*.98, -.35), (a, -.09), (.05, -.005), (-.05, -.005), (-a, -.09), (-a*.98, -.35)]; V = [C(s+sg*(g if 0 < i < 1 or i in (2, 7, 0, 1) else g*.7), fo/2+q[0], 1.83+q[1]) for sg in (-1, 1) for i, q in enumerate(pf)]
                o = malla('prenda', V, [tuple(range(8))[::-1], tuple(range(8, 16))]+[(i, (i+1) % 8, (i+1) % 8+8, i+8) for i in range(8)], r.choice(tel)); q = o.modifiers.new('b', 'BEVEL'); q.width = .008; q.segments = 3; M.tubo([C(s, fo/2, 1.825), C(s, fo/2, 1.875)], .002, hierro); s += r.uniform(.05, .075)
            for i in range(max(1, int(la/.36))):
                for j in range(3): B(.06+i*.36, .33+i*.36, .07, fo-.06, .44+j*.045, .48+j*.045, tel[(i*2+j) % 6], .015)
                B(.05+i*.36, .34+i*.36, .06, fo-.05, 2.0, 2.20, M.rizo('i canasto', (.36, .25, .14)), .02); B(.08+i*.36, .17+i*.36, .08, fo-.08, .12, .20, tel[(i+2) % 6], .03); B(.20+i*.36, .29+i*.36, .08, fo-.08, .12, .20, tel[(i+2) % 6], .03)
        elif k['k'] == 'espejo': B(0, la, 0, .03, .25, 2.0, nogal, .003); B(.025, la-.025, .02, .034, .275, 1.975, espejo, .001)
        elif k['k'] == 'lavabo':
            B(.02, la-.02, .01, fo-.02, .46, .80, roble, .003); B(.02, la-.02, fo-.022, fo-.018, .628, .634, hierro, 0); B(0, la, .008, fo, .80, .83, piedra, .004); M.torno(C(la/2, fo*.55, .83), [(0, 0), (.13, 0), (.175, .07), (.18, .115), (.172, .115), (.165, .07), (.12, .012), (0, .008)], losa); M.tubo([C(la/2, .06, .83), C(la/2, .06, 1.05), C(la/2, .10, 1.09), C(la/2, .19, 1.09), C(la/2, .20, 1.06)], .010, hierro, 10)
            B(.03, la-.03, .008, .028, 1.10, 2.02, espejo, .002); B(.02, la-.02, .006, .020, 1.09, 2.03, hierro, .002); B(.10, la-.10, .02, .06, 2.07, 2.095, led, .004); l = luz('AREA', C(la/2, .09, 2.08), C(la/2, fo+.4, .9), 7, calido, la*.8, .04); l.visible_camera = l.visible_glossy = False
            c = C(la-.10, .13, .83); M.torno(c, [(0, 0), (.03, 0), (.032, .11), (.012, .13), (.012, .155), (0, .155)], barro, 32); B(.06, .20, .10, .24, .83, .87, toalla, .012)
        elif k['k'] == 'inodoro':
            B(.02, la-.02, .008, .19, .40, .80, losa, .03); B(.01, la-.01, .006, .20, .80, .83, losa, .012); B(.06, la-.06, .02, .30, .03, .40, losa, .04); esc = lambda o: setattr(o, 'scale', (*dim(1., 1.28, 1.)[:2], 1.))
            esc(M.torno(C(la/2, .42, .03), [(0, 0), (.115, 0), (.12, .02), (.12, .16), (.165, .32), (.178, .37), (0, .37)], losa)); esc(M.torno(C(la/2, .42, .402), [(0, 0), (.178, 0), (.184, .01), (.182, .024), (.165, .030), (0, .032)], losa)); B(la/2-.02, la/2+.02, .08, .11, .83, .836, hierro, .002)
        elif k['k'] == 'ducha':
            B(.008, la-.008, .008, fo, .027, .055, losa, .006); g = la*.62; B(.01, g, fo-.012, fo-.004, .055, 2.05, vid, 0); B(.01, g, fo-.018, fo+.002, 2.05, 2.075, hierro, .002); B(g, g+.012, fo-.018, fo+.002, .055, 2.075, hierro, .002)
            s = la*.30; M.tubo([C(s, .03, 1.05), C(s, .03, 2.18), C(s, .07, 2.22), C(s, .32, 2.22)], .010, hierro, 10); M.torno(C(s, .32, 2.185), [(0, 0), (.11, 0), (.11, .012), (.02, .02), (.015, .035), (0, .035)], hierro, 48, 0); B(s-.09, s+.09, .008, .05, 1.02, 1.08, hierro, .008); M.torno(C(la/2, fo/2, .0552), [(0, 0), (.045, 0)], hierro, 32, 0)
            c = C(la-.16, .07, 1.10); B(la-.32, la-.04, .008, .11, 1.08, 1.095, piedra, .002); [M.torno((c[0]+(i-.5)*.09*(eje == 'y'), c[1]+(i-.5)*.09*(eje == 'x'), c[2]-.005), [(0, 0), (.026, 0), (.028, .13), (.01, .15), (.01, .175), (0, .175)], (barro, cer)[i], 28) for i in range(2)]
    q = next(a for a in t['ambientes'] if a['n'] == 'Pasillo'); a, b, u, v = lim(q); M.caja(p(a+.72, u+.018, 1.55), (.74, .03, .94), nogal, .004); M.caja(p(a+.72, u+.036, 1.55), (.68, .012, .88), M.tejido('i arte3', 1.35, 'xz'), 0)
    M.planta(p(2.62, .56, .28), 1.15, Q['hoja'], simple('i tronco2', (.11, .075, .05), .9), 5, 9, 22, .12); M.torno(p(2.62, .56, .02), [(0, 0), (.11, 0), (.13, .02), (.16, .26), (.165, .28), (.15, .28), (.145, .25), (0, .24)], barro); M.torno(p(2.62, .56, .265), [(0, .01), (.146, 0)], Q['tierra'])
