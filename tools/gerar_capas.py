# Gera as capas 1280x800 dos projetos sem imagem — paleta ZAT
import math
from pathlib import Path
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).parent
SAIDA = AQUI / 'out'; SAIDA.mkdir(exist_ok=True)

CSS = """
@font-face{font-family:B;font-weight:600;src:url(fonts/barlow-condensed-latin-600-normal.woff2)}
@font-face{font-family:B;font-weight:700;src:url(fonts/barlow-condensed-latin-700-normal.woff2)}
@font-face{font-family:M;font-weight:500;src:url(fonts/jetbrains-mono-latin-500-normal.woff2)}
@font-face{font-family:M;font-weight:700;src:url(fonts/jetbrains-mono-latin-700-normal.woff2)}
@font-face{font-family:I;font-weight:400;src:url(fonts/inter-latin-400-normal.woff2)}
@font-face{font-family:I;font-weight:600;src:url(fonts/inter-latin-600-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1280px;height:800px;overflow:hidden;font-family:I;color:#fff;
 background:radial-gradient(ellipse 70% 90% at 78% 45%,#0B4386 0%,#032B5E 45%,#021C40 100%);position:relative}
.grade{position:absolute;inset:0;background-image:linear-gradient(rgba(140,203,242,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(140,203,242,.06) 1px,transparent 1px);background-size:40px 40px}
.trilhas{position:absolute;inset:0}
.esq{position:absolute;left:70px;top:0;bottom:0;width:560px;display:flex;flex-direction:column;justify-content:center;z-index:2}
.rot{font-family:M;font-weight:700;font-size:22px;letter-spacing:.18em;color:#00A2FF;display:flex;align-items:center;gap:14px}
.rot:before{content:"";width:46px;height:3px;background:#00A2FF;box-shadow:0 0 12px #00A2FF}
h1{font-family:B;font-weight:700;font-size:112px;line-height:.92;margin:22px 0 20px;letter-spacing:.01em;text-transform:uppercase}
h1 span{color:#00A2FF}
.sub{font-size:25px;line-height:1.4;color:#8CCBF2;max-width:520px}
.chips{display:flex;gap:12px;margin-top:30px;flex-wrap:wrap}
.chips b{font-family:M;font-weight:700;font-size:18px;padding:9px 16px;border:1.5px solid rgba(0,162,255,.55);border-radius:8px;color:#CFE9FA;background:rgba(2,28,64,.55)}
.dir{position:absolute;right:60px;top:50%;transform:translateY(-50%);z-index:2}
.logo{position:absolute;left:70px;bottom:40px;height:46px;opacity:.95;z-index:2}
.marca{position:absolute;right:-60px;bottom:-80px;width:420px;opacity:.05;z-index:1}
.canto{position:absolute;right:60px;bottom:46px;font-family:M;font-size:16px;color:rgba(140,203,242,.7);letter-spacing:.12em;z-index:2}
.janela{background:#021C40;border:1.5px solid rgba(0,162,255,.45);border-radius:16px;box-shadow:0 30px 80px rgba(0,0,0,.5),0 0 0 6px rgba(0,162,255,.06);overflow:hidden}
.barra{height:44px;background:#032B5E;display:flex;align-items:center;gap:9px;padding:0 18px;border-bottom:1px solid rgba(0,162,255,.3)}
.barra i{width:13px;height:13px;border-radius:50%;background:#1C5FA8}.barra i:first-child{background:#00A2FF}
.barra span{margin-left:14px;font-family:M;font-size:16px;color:#8CCBF2}
pre{font-family:M;font-weight:500;font-size:19px;line-height:1.62;padding:22px 26px;color:#CFE9FA}
.k{color:#00A2FF}.c{color:#5E86B8}.s{color:#7FE0B0}.n{color:#F5C26B}.f{color:#8CCBF2}
"""

def trilhas():
    # traços de circuito decorativos
    p = []
    rotas = [(0,60,300,60,350,110,560,110),(0,770,220,770,270,720,470,720),(1280,90,1080,90,1020,150,900,150),
             (1280,740,1120,740,1060,680,980,680)]
    for r in rotas:
        pts = ' '.join(f'{r[i]},{r[i+1]}' for i in range(0,len(r),2))
        p.append(f'<polyline points="{pts}" fill="none" stroke="#1C5FA8" stroke-width="3" opacity=".4"/>')
        p.append(f'<circle cx="{r[-2]}" cy="{r[-1]}" r="7" fill="#021C40" stroke="#00A2FF" stroke-width="3" opacity=".8"/>')
    return f'<svg class="trilhas" viewBox="0 0 1280 800">{"".join(p)}</svg>'

def pagina(rotulo, titulo, sub, chips, direita, canto, esq=560, fs=112):
    ch = ''.join(f'<b>{c}</b>' for c in chips)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="grade"></div>{trilhas()}<img class="marca" src="simbolo-branco.png">
<div class="esq" style="width:{esq}px"><div class="rot">{rotulo}</div><h1 style="font-size:{fs}px">{titulo}</h1><p class="sub" style="max-width:{esq-20}px">{sub}</p><div class="chips">{ch}</div></div>
<div class="dir">{direita}</div><img class="logo" src="logo-branca.png"><div class="canto">{canto}</div></body></html>"""

def janela(titulo, codigo, w=560):
    return f'<div class="janela" style="width:{w}px"><div class="barra"><i></i><i></i><i></i><span>{titulo}</span></div><pre>{codigo}</pre></div>'

# ---------------------------------------------------------------- visuais
def matriz():
    # matriz 16x16 com onda de cor + letra Z
    Z = set()
    for i in range(3, 13): Z.add((3, i)); Z.add((12, i))
    for k in range(10): Z.add((11-k, 3+k))
    cel = []
    for y in range(16):
        for x in range(16):
            cx, cy = 22 + x*34, 22 + y*34
            if (y, x) in Z:
                cor, op, gl = '#FFFFFF', 1, 'url(#gb)'
            else:
                t = (math.sin(x*.45 + y*.3) + 1) / 2
                cor = '#00A2FF' if t > .55 else '#1C5FA8'
                op = .25 + .6*t; gl = ''
            cel.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="{cor}" opacity="{op:.2f}" {"filter="+chr(34)+gl+chr(34) if gl else ""}/>')
    return (f'<div class="janela" style="padding:18px;border-radius:22px"><svg width="544" height="544" viewBox="0 0 544 544">'
            f'<defs><filter id="gb" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="4" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>{"".join(cel)}</svg></div>')

def wifi():
    return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:26px">
<svg width="300" height="220" viewBox="0 0 300 220" fill="none" stroke-linecap="round">
 <path d="M20 90 a185 185 0 0 1 260 0" stroke="#1C5FA8" stroke-width="22"/>
 <path d="M65 135 a120 120 0 0 1 170 0" stroke="#3470BC" stroke-width="22"/>
 <path d="M108 178 a60 60 0 0 1 84 0" stroke="#00A2FF" stroke-width="22"/>
 <circle cx="150" cy="205" r="14" fill="#00A2FF" stroke="none"/></svg>
{janela('192.168.4.1 · Captive portal',
'<span class="c">// Rede de configuração</span>\n'
'<span class="k">SSID</span>   <span class="s">"ZAT-SETUP"</span>\n'
'<span class="k">MODO</span>   AP + STA\n'
'<span class="k">PORTAL</span> <span class="n">http://192.168.4.1</span>\n'
'<span class="k">SALVA</span>  credenciais na flash\n'
'<span class="f">conectado</span> <span class="s">✓</span>', 520)}</div>'''

def chaveiro():
    # display OLED 128x64 em escala dentro de um chaveiro
    return f'''<svg width="560" height="600" viewBox="0 0 560 600">
 <defs><linearGradient id="cx" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B4386"/><stop offset="1" stop-color="#032B5E"/></linearGradient>
 <filter id="gl"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
 <circle cx="280" cy="70" r="52" fill="none" stroke="#8CCBF2" stroke-width="12"/>
 <rect x="262" y="112" width="36" height="46" rx="8" fill="#3470BC"/>
 <rect x="60" y="150" width="440" height="400" rx="46" fill="url(#cx)" stroke="#00A2FF" stroke-width="3"/>
 <rect x="96" y="196" width="368" height="206" rx="14" fill="#000814" stroke="#1C5FA8" stroke-width="3"/>
 <g filter="url(#gl)" fill="#8CE8FF" font-family="M" font-weight="700">
  <text x="280" y="262" font-size="30" text-anchor="middle">ZAT ELECTRONIC</text>
  <text x="280" y="318" font-size="52" text-anchor="middle" fill="#00A2FF">ZATKEY</text>
  <text x="280" y="370" font-size="20" text-anchor="middle" fill="#8CCBF2">» texto · GIF · efeitos «</text>
 </g>
 <g font-family="M" font-size="17" fill="#8CCBF2" text-anchor="middle"><text x="280" y="440">OLED 128×64 · ESP32-C3</text></g>
 <circle cx="200" cy="500" r="18" fill="#021C40" stroke="#00A2FF" stroke-width="3"/>
 <circle cx="360" cy="500" r="18" fill="#021C40" stroke="#00A2FF" stroke-width="3"/>
 <rect x="252" y="490" width="56" height="20" rx="10" fill="#021C40" stroke="#3470BC" stroke-width="3"/>
</svg>'''

def chip(nome, pinos_lado, larg, rot_pinos, extra=''):
    # CI DIP genérico com pinagem
    h = pinos_lado*34 + 40
    g = [f'<rect x="120" y="20" width="{larg}" height="{h}" rx="14" fill="#032B5E" stroke="#00A2FF" stroke-width="3"/>',
         f'<path d="M{120+larg/2-22},20 a22 22 0 0 0 44 0" fill="#021C40" stroke="#00A2FF" stroke-width="3"/>']
    for i in range(pinos_lado):
        y = 54 + i*34
        g.append(f'<rect x="88" y="{y-7}" width="32" height="14" rx="3" fill="#E8B54A"/>')
        g.append(f'<rect x="{120+larg}" y="{y-7}" width="32" height="14" rx="3" fill="#E8B54A"/>')
        e, d = rot_pinos[i], rot_pinos[-1-i]
        g.append(f'<text x="80" y="{y+6}" text-anchor="end" font-family="M" font-size="16" fill="#8CCBF2">{e}</text>')
        g.append(f'<text x="{160+larg}" y="{y+6}" font-family="M" font-size="16" fill="#8CCBF2">{d}</text>')
    g.append(f'<text x="{120+larg/2}" y="{20+h/2}" text-anchor="middle" font-family="B" font-weight="700" font-size="40" fill="#fff" transform="rotate(-90 {120+larg/2} {20+h/2})">{nome}</text>')
    return f'<svg width="{280+larg}" height="{h+40}" viewBox="0 0 {280+larg} {h+40}">{"".join(g)}{extra}</svg>'

def pic628():
    pinos = ['RA2','RA3','RA4','MCLR','VSS','RB0','RB1','RB2','RB3','RB4','RB5','RB6','RB7','VDD','RA7','RA6','RA0','RA1']
    cod = ('<span class="k">#include</span> <span class="s">&lt;xc.h&gt;</span>\n'
           '<span class="k">#pragma config</span> FOSC=INTOSC\n\n'
           '<span class="k">void</span> <span class="f">main</span>(<span class="k">void</span>) {\n'
           '  TRISB = <span class="n">0x00</span>;\n'
           '  <span class="k">while</span> (<span class="n">1</span>) {\n'
           '    PORTB ^= <span class="n">0x01</span>;\n'
           '    <span class="f">__delay_ms</span>(<span class="n">500</span>);\n  }\n}')
    return f'<div style="display:flex;align-items:center;gap:10px">{chip("PIC16F628A", 9, 96, pinos)}{janela("main.c · XC8", cod, 330)}</div>'

def pico():
    # placa Pico estilizada + código
    furos = ''.join(f'<circle cx="{40}" cy="{60+i*24}" r="7" fill="#021C40" stroke="#E8B54A" stroke-width="4"/>'
                    f'<circle cx="{220}" cy="{60+i*24}" r="7" fill="#021C40" stroke="#E8B54A" stroke-width="4"/>' for i in range(20))
    placa = (f'<svg width="260" height="560" viewBox="0 0 260 560"><rect x="14" y="14" width="232" height="532" rx="14" fill="#0B4386" stroke="#00A2FF" stroke-width="3"/>'
             f'<rect x="100" y="0" width="60" height="42" rx="6" fill="#8CCBF2"/>{furos}'
             f'<rect x="80" y="220" width="100" height="100" rx="8" fill="#021C40" stroke="#3470BC" stroke-width="3"/>'
             f'<text x="130" y="278" text-anchor="middle" font-family="M" font-weight="700" font-size="22" fill="#fff">RP2040</text>'
             f'<rect x="96" y="400" width="68" height="40" rx="4" fill="#032B5E" stroke="#3470BC" stroke-width="2"/></svg>')
    cod = ('<span class="k">#include</span> <span class="s">&lt;Arduino.h&gt;</span>\n\n'
           '<span class="k">uint32_t</span> t0 = <span class="n">0</span>;\n<span class="k">bool</span> led = <span class="k">false</span>;\n\n'
           '<span class="k">void</span> <span class="f">loop</span>() {\n'
           '  <span class="c">// sem delay(): millis()</span>\n'
           '  <span class="k">if</span> (<span class="f">millis</span>() - t0 &gt;= <span class="n">500</span>) {\n'
           '    t0 = <span class="f">millis</span>();\n'
           '    led = !led;\n    <span class="f">digitalWrite</span>(LED, led);\n  }\n}')
    return f'<div style="display:flex;align-items:center;gap:26px;transform:scale(.92);transform-origin:right center">{placa}{janela("main.cpp · RP2040", cod, 400)}</div>'

def pyscope():
    cod = ('<span class="c">$ pyscope --listar</span>\n'
           '<span class="s">●</span> Python <span class="n">3.14</span>  C:\\Python314   <span class="k">padrão</span>\n'
           '<span class="f">○</span> Python <span class="n">3.12</span>  AppData\\...\\312\n'
           '<span class="f">○</span> Python <span class="n">3.11</span>  AppData\\...\\311\n\n'
           '<span class="c">$ pyscope --migrar 3.12 3.14</span>\n'
           '  PySide6 ........ <span class="s">ok</span>\n'
           '  pyserial ....... <span class="s">ok</span>\n'
           '  openpyxl ....... <span class="s">ok</span>\n'
           '<span class="s">✓</span> <span class="n">3</span> pacotes migrados')
    return janela('PyScope · gerenciador Python', cod, 560)

def monitor():
    def tile(icone, nome, valor, cor):
        return (f'<div style="background:#032B5E;border:1.5px solid rgba(0,162,255,.35);border-radius:14px;padding:20px 22px">'
                f'<div style="font-family:M;font-size:16px;color:#8CCBF2;letter-spacing:.08em">{icone} {nome}</div>'
                f'<div style="font-family:B;font-weight:700;font-size:52px;color:{cor};margin-top:6px">{valor}</div></div>')
    corpo = (f'<div style="padding:22px;display:grid;grid-template-columns:1fr 1fr;gap:16px">'
             f'{tile("◉","TEMPERATURA","27,4 °C","#fff")}{tile("◉","CHAVE","LIGADA","#00A2FF")}'
             f'{tile("◉","ENCHENTE","NORMAL","#7FE0B0")}{tile("◉","RELÉ","ATIVO","#F5C26B")}</div>'
             f'<div style="padding:0 22px 22px;font-family:M;font-size:16px;color:#8CCBF2">● COM5 · 115200 baud · tempo real</div>')
    return (f'<div class="janela" style="width:560px"><div class="barra"><i></i><i></i><i></i>'
            f'<span>Status do Sistema · ESP32-S3</span></div>{corpo}</div>')

CAPAS = {
 'ZATRIX-V1': ('// FIRMWARE', 'ZATRIX<br><span>V1</span>', 'Matriz LED 16×16 com ESP32-S3: efeitos, editor pixel-art, relógio NTP, painel web e API REST.',
               ['ESP32-S3','FastLED','API REST'], matriz(), 'FIRMWARE · C++'),
 'ESP32S3_WIFI_CONFIG_BLUE': ('// FIRMWARE', 'ESP32-S3<br><span>Wi-Fi Config</span>', 'Configuração de Wi-Fi sem regravar o firmware: ponto de acesso, portal de configuração e credenciais salvas.',
               ['ESP32-S3','PlatformIO','Wi-Fi'], wifi(), 'FIRMWARE · C++'),
 'ZATKEY': ('// FIRMWARE + APP', 'ZAT<span>KEY</span>', 'Chaveiro Geek: OLED 128×64 com textos animados, GIFs e efeitos, controlado por um app em Python via USB.',
               ['ESP32-C3','ESP32-S3','Python'], chaveiro(), 'FIRMWARE · C / PYTHON'),
 'PICO': ('// FIRMWARE', 'Pi<br><span>Pico</span>', 'Coleção de projetos em C++ para o Raspberry Pi Pico (RP2040), com código não bloqueante.',
               ['RP2040','C++'], pico(), 'FIRMWARE · C++', 440),
 'PIC16F628A': ('// FIRMWARE', 'PIC<br><span>16F628A</span>', 'Projetos e firmware para o PIC16F628A em C, com MPLAB X e compilador XC8.',
               ['PIC','XC8','MPLAB X'], pic628(), 'FIRMWARE · C', 420, 104),
 'PyScope': ('// SOFTWARE', 'Py<span>Scope</span>', 'Gerenciador de ambientes Python para Windows: detecta instalações, migra, instala e atualiza pacotes.',
               ['Python','Windows','GUI'], pyscope(), 'SOFTWARE · PYTHON'),
 'MONITOR-DEVKIT-ESP32S3': ('// SOFTWARE', 'Monitor<br><span>DevKit S3</span>', 'Painel desktop que lê a serial do ESP32-S3 e mostra temperatura, chave, enchente e relé em tempo real.',
               ['Python','CustomTkinter','Serial'], monitor(), 'SOFTWARE · PYTHON'),
}

# capa de hardware: render 2D do layout (PIC18F4550)
PIC_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
.placa{{position:absolute;left:50%;top:47%;transform:translate(-50%,-50%);width:1080px;filter:drop-shadow(0 30px 60px rgba(0,0,0,.55)) drop-shadow(0 0 40px rgba(0,162,255,.18))}}
.placa svg{{width:100%;height:auto;display:block}}
.tit{{position:absolute;left:70px;top:44px;font-family:M;font-weight:700;font-size:20px;letter-spacing:.16em;color:#00A2FF;z-index:2}}
</style></head><body><div class="grade"></div><img class="marca" src="simbolo-branco.png">
<div class="tit">// LAYOUT · KICAD 10</div><div class="placa">{(AQUI/"pic.svg").read_text(encoding="utf-8").replace("JetBrains Mono, monospace","M")}</div>
<img class="logo" src="logo-branca.png"><div class="canto">DEVKIT V1 · PIC18F4550</div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1280, 'height': 800})
    tarefas = [(k, pagina(*v)) for k, v in CAPAS.items()] + [('DEVKIT_V1_PIC18F4550', PIC_HTML)]
    for nome, html in tarefas:
        f = AQUI / f'_{nome}.html'; f.write_text(html, encoding='utf-8')
        pg.goto(f.as_uri()); pg.wait_for_timeout(400)
        pg.screenshot(path=str(SAIDA / f'{nome}.png'))
        f.unlink()
        print('ok', nome)
    b.close()
