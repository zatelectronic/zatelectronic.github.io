# Renderiza um .kicad_pcb (KiCad 10) em SVG 2D — vista superior, paleta ZAT
import sys, math, sexpdata
from sexpdata import Symbol

def nome(e): return str(e[0]) if isinstance(e, list) and e and isinstance(e[0], Symbol) else None
def filhos(e, n): return [c for c in e if nome(c) == n]
def um(e, n):
    f = filhos(e, n); return f[0] if f else None
def xy(e): return float(e[1]), float(e[2])
def camada(e):
    l = um(e, 'layer');  return str(l[1]) if l else None

def rot(px, py, a):
    r = math.radians(a); c, s = math.cos(r), math.sin(r)
    return px*c + py*s, -px*s + py*c

pcb = sexpdata.loads(open(sys.argv[1], encoding='utf-8').read())
out = []
BOARD, COBRE_F, COBRE_B, PAD, SILK, FURO = '#0B4386', '#2C8BE0', '#1C5FA8', '#E8B54A', '#F2F7FC', '#021C40'

def arco3(s, m, e):
    # arco por 3 pontos -> path SVG
    (x1,y1),(x2,y2),(x3,y3) = s,m,e
    d = 2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
    if abs(d) < 1e-9: return f'M{x1},{y1} L{x3},{y3}'
    ux = ((x1*x1+y1*y1)*(y2-y3)+(x2*x2+y2*y2)*(y3-y1)+(x3*x3+y3*y3)*(y1-y2))/d
    uy = ((x1*x1+y1*y1)*(x3-x2)+(x2*x2+y2*y2)*(x1-x3)+(x3*x3+y3*y3)*(x2-x1))/d
    r = math.hypot(x1-ux, y1-uy)
    cross = (x2-x1)*(y3-y1)-(y2-y1)*(x3-x1)
    sweep = 1 if cross > 0 else 0
    a1 = math.atan2(y1-uy, x1-ux); a3 = math.atan2(y3-uy, x3-ux); a2 = math.atan2(y2-uy, x2-ux)
    # arco grande?
    def entre(a, b, c):  # c entre a->b no sentido sweep
        if sweep: return (c-a) % (2*math.pi) < (b-a) % (2*math.pi)
        return (a-c) % (2*math.pi) < (a-b) % (2*math.pi)
    span = ((a3-a1) % (2*math.pi)) if sweep else ((a1-a3) % (2*math.pi))
    large = 1 if span > math.pi else 0
    return f'M{x1:.3f},{y1:.3f} A{r:.3f},{r:.3f} 0 {large} {sweep} {x3:.3f},{y3:.3f}'

# ---------- contorno da placa
borda = []
for g in pcb:
    n = nome(g)
    if n in ('gr_line','gr_arc','gr_rect','gr_circle') and camada(g) == 'Edge.Cuts':
        borda.append(g)
xs, ys = [], []
for g in borda:
    for k in ('start','end','mid','center'):
        p = um(g, k)
        if p: xs.append(float(p[1])); ys.append(float(p[2]))
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

def path_borda():
    # contorno: retângulo arredondado se houver gr_rect; senão segmentos
    partes = []
    for g in borda:
        n = nome(g)
        if n == 'gr_rect':
            sx, sy = xy(um(g,'start')); ex, ey = xy(um(g,'end'))
            partes.append(f'M{sx},{sy} H{ex} V{ey} H{sx} Z')
        elif n == 'gr_line':
            sx, sy = xy(um(g,'start')); ex, ey = xy(um(g,'end'))
            partes.append(f'M{sx},{sy} L{ex},{ey}')
        elif n == 'gr_arc':
            partes.append(arco3(xy(um(g,'start')), xy(um(g,'mid')), xy(um(g,'end'))))
        elif n == 'gr_circle':
            cx, cy = xy(um(g,'center')); ex, ey = xy(um(g,'end')); r = math.hypot(ex-cx, ey-cy)
            partes.append(f'M{cx-r},{cy} a{r},{r} 0 1 0 {2*r},0 a{r},{r} 0 1 0 {-2*r},0')
    return ' '.join(partes)

out.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="1.5" fill="{BOARD}"/>')

# ---------- zonas preenchidas (planos)
for z in filhos(pcb, 'zone'):
    for fp in filhos(z, 'filled_polygon'):
        l = camada(fp)
        pts = um(um(fp, 'pts'), 'xy') and filhos(um(fp, 'pts'), 'xy')
        d = 'M' + ' L'.join(f'{float(p[1]):.3f},{float(p[2]):.3f}' for p in pts) + ' Z'
        cor = COBRE_F if l == 'F.Cu' else COBRE_B
        op = .28 if l == 'F.Cu' else .16
        out.append(f'<path d="{d}" fill="{cor}" opacity="{op}"/>')

# ---------- trilhas (bottom primeiro)
for lado in ('B.Cu', 'F.Cu'):
    cor = COBRE_B if lado == 'B.Cu' else COBRE_F
    op = .55 if lado == 'B.Cu' else 1
    for s in filhos(pcb, 'segment'):
        if camada(s) != lado: continue
        a, b = xy(um(s,'start')), xy(um(s,'end')); w = float(um(s,'width')[1])
        out.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{cor}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>')
    for s in filhos(pcb, 'arc'):
        if camada(s) != lado: continue
        w = float(um(s,'width')[1])
        out.append(f'<path d="{arco3(xy(um(s,"start")), xy(um(s,"mid")), xy(um(s,"end")))}" fill="none" stroke="{cor}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>')

# ---------- gráficos de silk do board
def silk(g, ox=0, oy=0, ang=0):
    n = nome(g)
    st = um(g, 'stroke'); w = float(um(st,'width')[1]) if st and um(st,'width') else .15
    fill = um(g, 'fill'); cheio = fill is not None and str(fill[1]) in ('yes','solid')
    T = lambda p: (lambda r: (ox+r[0], oy+r[1]))(rot(float(p[1]), float(p[2]), ang))
    if n.endswith('_line'):
        a, b = T(um(g,'start')), T(um(g,'end'))
        return f'<line x1="{a[0]:.3f}" y1="{a[1]:.3f}" x2="{b[0]:.3f}" y2="{b[1]:.3f}" stroke="{SILK}" stroke-width="{w}" stroke-linecap="round"/>'
    if n.endswith('_rect'):
        a, b = T(um(g,'start')), T(um(g,'end'))
        return f'<rect x="{min(a[0],b[0]):.3f}" y="{min(a[1],b[1]):.3f}" width="{abs(b[0]-a[0]):.3f}" height="{abs(b[1]-a[1]):.3f}" fill="{SILK if cheio else "none"}" stroke="{SILK}" stroke-width="{w}"/>'
    if n.endswith('_circle'):
        c, e = T(um(g,'center')), T(um(g,'end')); r = math.hypot(e[0]-c[0], e[1]-c[1])
        return f'<circle cx="{c[0]:.3f}" cy="{c[1]:.3f}" r="{r:.3f}" fill="{SILK if cheio else "none"}" stroke="{SILK}" stroke-width="{w}"/>'
    if n.endswith('_arc'):
        return f'<path d="{arco3(T(um(g,"start")), T(um(g,"mid")), T(um(g,"end")))}" fill="none" stroke="{SILK}" stroke-width="{w}" stroke-linecap="round"/>'
    if n.endswith('_poly'):
        pts = filhos(um(g,'pts'), 'xy')
        if not pts: return ''
        d = 'M' + ' L'.join('%.3f,%.3f' % T(p) for p in pts) + ' Z'
        return f'<path d="{d}" fill="{SILK if cheio or fill is None else "none"}" stroke="{SILK}" stroke-width="{w}" stroke-linejoin="round"/>'
    return ''

for g in pcb:
    n = nome(g)
    if n in ('gr_line','gr_rect','gr_circle','gr_arc','gr_poly') and camada(g) == 'F.SilkS':
        out.append(silk(g))

# ---------- footprints: silk + pads
pads_svg = []
for fpt in filhos(pcb, 'footprint'):
    if camada(fpt) != 'F.Cu': continue
    at = um(fpt, 'at'); ox, oy = float(at[1]), float(at[2]); fa = float(at[3]) if len(at) > 3 else 0
    for g in fpt:
        n = nome(g)
        if n in ('fp_line','fp_rect','fp_circle','fp_arc','fp_poly') and camada(g) == 'F.SilkS':
            out.append(silk(g, ox, oy, fa))
    for p in filhos(fpt, 'pad'):
        tipo, forma = str(p[2]), str(p[3])
        pa = um(p, 'at'); px, py = float(pa[1]), float(pa[2]); pang = float(pa[3]) if len(pa) > 3 else 0
        lay = ' '.join(str(x) for x in um(p, 'layers')[1:])
        if 'F.Cu' not in lay and '*.Cu' not in lay: continue
        rx, ry = rot(px, py, fa); cx, cy = ox+rx, oy+ry
        sw, sh = float(um(p,'size')[1]), float(um(p,'size')[2])
        a = pang  # ângulo absoluto
        if forma == 'circle':
            el = f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{sw/2:.3f}" fill="{PAD}"/>'
        else:
            raio = 0
            if forma == 'oval': raio = min(sw, sh)/2
            elif forma == 'roundrect':
                rr = um(p, 'roundrect_rratio'); raio = min(sw, sh)*(float(rr[1]) if rr else .25)
            el = (f'<rect x="{-sw/2:.3f}" y="{-sh/2:.3f}" width="{sw:.3f}" height="{sh:.3f}" rx="{raio:.3f}" fill="{PAD}" '
                  f'transform="translate({cx:.3f},{cy:.3f}) rotate({-a:.2f})"/>')
        pads_svg.append(el)
        dr = um(p, 'drill')
        if dr and tipo in ('thru_hole', 'np_thru_hole'):
            d = float(dr[1]) if not isinstance(dr[1], Symbol) else float(dr[2])
            pads_svg.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{d/2:.3f}" fill="{FURO}"/>')
out += pads_svg

# ---------- vias
for v in filhos(pcb, 'via'):
    cx, cy = xy(um(v,'at')); s = float(um(v,'size')[1]); d = float(um(v,'drill')[1])
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{s/2}" fill="{PAD}"/><circle cx="{cx}" cy="{cy}" r="{d/2}" fill="{FURO}"/>')

# ---------- textos do silk (gr_text)
for t in filhos(pcb, 'gr_text'):
    if camada(t) != 'F.SilkS': continue
    at = um(t,'at'); x, y = float(at[1]), float(at[2]); a = float(at[3]) if len(at) > 3 else 0
    ef = um(t,'effects'); fnt = um(ef,'font') if ef else None; sz = um(fnt,'size') if fnt else None
    h = float(sz[2]) if sz else 1
    js = um(ef,'justify') if ef else None
    jv = [str(x) for x in js[1:]] if js else []
    anc = 'start' if 'left' in jv else 'end' if 'right' in jv else 'middle'
    vb = 'bottom' if 'bottom' in jv else 'top' if 'top' in jv else 'center'
    linhas = str(t[1]).split('\n')
    passo = h*1.5875; n = len(linhas)
    # baseline da primeira linha (coordenadas locais, antes de girar)
    if vb == 'bottom': y_ini = y - (n-1)*passo
    elif vb == 'top': y_ini = y + h
    else: y_ini = y - (n-1)*passo/2 + h/2
    tsp = ''.join(f'<tspan x="{x}" y="{y_ini+k*passo:.3f}">{l.replace("&","&amp;").replace("<","&lt;")}</tspan>' for k, l in enumerate(linhas) if l.strip())
    out.append(f'<text transform="rotate({-a} {x} {y})" fill="{SILK}" font-family="JetBrains Mono, monospace" font-weight="700" font-size="{h*1.3:.2f}" text-anchor="{anc}">{tsp}</text>')

m = 2
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-m} {y0-m} {x1-x0+2*m} {y1-y0+2*m}">'
       f'<defs><clipPath id="b"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="1.5"/></clipPath></defs>'
       f'<g clip-path="url(#b)">' + ''.join(out) + '</g>'
       f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="1.5" fill="none" stroke="#8CCBF2" stroke-width=".35"/></svg>')
open(sys.argv[2], 'w', encoding='utf-8').write(svg)
print('ok', x1-x0, y1-y0)
