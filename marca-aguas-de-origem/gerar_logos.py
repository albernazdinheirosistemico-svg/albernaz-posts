import sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F='/tmp/fonts/'
fonts={k:TTFont(F+v) for k,v in {'cg':'CormorantGaramond-normal-500.ttf','cgb':'CormorantGaramond-normal-600.ttf','cgi':'CormorantGaramond-italic-500.ttf','ws':'WorkSans-normal-500.ttf'}.items()}

def text_path(runs, size, x0=0, y0=0, track=0):
    """runs: list of (fontkey, text). returns (d, width). baseline at y0"""
    ds=[]; x=x0
    for fk,txt in runs:
        f=fonts[fk]; gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm; s=size/upm
        for ch in txt:
            g=cmap[ord(ch)]
            pen=SVGPathPen(gs)
            tp=TransformPen(pen,(s,0,0,-s,x,y0))
            gs[g].draw(tp)
            ds.append(pen.getCommands())
            x+=gs[g].width*s+track
    return ' '.join(ds), x-x0-track

# ---------- symbols, 200x200 box, stroke colour C ----------
def sym_a(C, k=1):  # gota com raízes sob a linha d'água
    return f'''<g fill="none" stroke="{C}" stroke-linecap="round" stroke-linejoin="round">
<path stroke-width="{6*k}" d="M100 14 C 92 30 42 88 42 126 A 58 58 0 0 0 158 126 C 158 88 108 30 100 14 Z"/>
<path stroke-width="{4.5*k}" d="M66 82 q 8.5 -6 17 0 t 17 0 t 17 0 t 17 0"/>
<g stroke-width="{4.2*k}">
<path d="M100 94 C 100 120 101 140 100 170"/>
<path d="M100 108 C 92 124 74 130 68 150 C 66 156 62 160 58 160"/>
<path d="M100 108 C 108 124 126 130 132 150 C 134 156 138 160 142 160"/>
<path d="M100 132 C 92 142 86 152 84 168"/>
<path d="M100 132 C 108 142 114 152 116 168"/>
</g>
</g>'''

def sym_b(C, k=1):  # lótus sobre ondas
    return f'''<g fill="none" stroke="{C}" stroke-linecap="round" stroke-linejoin="round" stroke-width="{4.5*k}">
<circle cx="100" cy="100" r="92" stroke-width="{3*k}"/>
<path d="M100 36 Q 122 72 100 112 Q 78 72 100 36 Z"/>
<path d="M98 112 Q 66 104 58 68 Q 90 78 98 112 Z"/>
<path d="M102 112 Q 134 104 142 68 Q 110 78 102 112 Z"/>
<path d="M96 114 Q 56 118 34 96 Q 72 90 96 114 Z"/>
<path d="M104 114 Q 144 118 166 96 Q 128 90 104 114 Z"/>
<path d="M38 132 q 15.5 -9 31 0 t 31 0 t 31 0 t 31 0"/>
<path d="M53.5 150 q 15.5 -9 31 0 t 31 0 t 31 0"/>
<path d="M69 168 q 15.5 -9 31 0 t 31 0"/>
</g>'''

def sym_c(C, k=1):  # gota e círculos de origem
    return f'''<g fill="none" stroke="{C}" stroke-linecap="round">
<path fill="{C}" stroke="none" d="M100 18 C 96 30 80 50 80 64 A 20 20 0 0 0 120 64 C 120 50 104 30 100 18 Z"/>
<ellipse cx="100" cy="132" rx="22" ry="8" stroke-width="{5*k}"/>
<ellipse cx="100" cy="134" rx="50" ry="17" stroke-width="{4.5*k}"/>
<ellipse cx="100" cy="137" rx="78" ry="27" stroke-width="{4*k}" opacity=".75"/>
<ellipse cx="100" cy="140" rx="96" ry="36" stroke-width="{3*k}" opacity=".45"/>
</g>'''

def sym_d(C, k=1):  # monograma A dentro do O (gota vista de cima), ondas
    d,w=text_path([('cgi','A')],150)
    return f'''<g>
<circle cx="100" cy="100" r="90" fill="none" stroke="{C}" stroke-width="{4*k}"/>
<circle cx="100" cy="100" r="80" fill="none" stroke="{C}" stroke-width="{1.5*k}" opacity=".6"/>
<path fill="{C}" transform="translate({100-w/2+6},132)" d="{d}"/>
<g fill="none" stroke="{C}" stroke-width="{4*k}" stroke-linecap="round">
<path d="M58 150 q 10.5 -7 21 0 t 21 0 t 21 0 t 21 0"/>
<path d="M68.5 164 q 10.5 -7 21 0 t 21 0 t 21 0"/>
</g></g>'''

SYMS={'a':('Gota e raízes',sym_a),'b':('Lótus sobre as águas',sym_b),'c':('A gota e os círculos',sym_c),'d':('Monograma A·O',sym_d)}

THEMES={
 'escuro':dict(bg='#2a1640',sym='#d8b56a',txt='#f3e8cf',sub='#d8b56a'),
 'claro':dict(bg='#fbf6ec',sym='#9a7432',txt='#2a1640',sub='#9a7432'),
}

def lockup(key, th, bg=True):
    _,fn=SYMS[key]; T=THEMES[th]
    if key=='d':
        d1,w1=text_path([('cgb','ÁGUAS DE ORIGEM')],92,track=10)
    else:
        d1,w1=text_path([('cg','Águas '),('cgi','de'),('cg',' Origem')],118)
    d2,w2=text_path([('ws','ANA ALBERNAZ')],26,track=9)
    W=max(w1,w2)+200; symS=300
    H=yb2_est=80+symS+70+92+112+90
    x1=(W-w1)/2; x2=(W-w2)/2
    yb1=80+symS+70+92; yb2=yb1+112
    sv=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">
{'<rect width="100%" height="100%" fill="'+T['bg']+'"/>' if bg else ''}
<g transform="translate({(W-symS)/2},80) scale({symS/200})">{fn(T['sym'])}</g>
<path fill="{T['txt']}" transform="translate({x1:.1f},{yb1})" d="{d1}"/>
<line x1="{W/2-60}" y1="{yb2-50}" x2="{W/2+60}" y2="{yb2-50}" stroke="{T['sub']}" stroke-width="1.5"/>
<path fill="{T['sub']}" transform="translate({x2:.1f},{yb2})" d="{d2}"/>
</svg>'''
    return sv

def perfil(key):
    _,fn=SYMS[key]; T=THEMES['escuro']
    # 1080 square, symbol inside safe circle (Instagram crops to circle)
    s=560
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">
<defs><radialGradient id="g" cx="50%" cy="45%" r="65%"><stop offset="0" stop-color="#3b2159"/><stop offset="1" stop-color="#1e0f2f"/></radialGradient></defs>
<rect width="1080" height="1080" fill="url(#g)"/>
<g transform="translate({(1080-s)/2},{(1080-s)/2}) scale({s/200})">{fn(T['sym'],1.3)}</g>
</svg>'''

out=sys.argv[1]; os.makedirs(out,exist_ok=True)
for k in SYMS:
    for th in THEMES:
        open(f'{out}/logo-{k}-principal-fundo-{th}.svg','w').write(lockup(k,th))
        open(f'{out}/logo-{k}-principal-transparente-{"dourado" if th=="escuro" else "roxo"}.svg','w').write(lockup(k,th,bg=False))
    open(f'{out}/logo-{k}-perfil-instagram.svg','w').write(perfil(k))
    for th,C in (('dourado','#d8b56a'),('roxo','#2a1640')):
        open(f'{out}/simbolo-{k}-{th}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="800" height="800">{SYMS[k][1](C)}</svg>')
print('ok')
