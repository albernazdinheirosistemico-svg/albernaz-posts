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
 'creme':dict(bg='#f2eadc',sym='#9c7f52',txt='#574460',sub='#a7895b',wash='#d9cbe0'),
 'ameixa':dict(bg='#5e4c66',sym='#d6c19a',txt='#efe4d2',sub='#d6c19a',wash='#7a6683'),
}
def defs(seed=4,disp=2.2):
    return f"""<defs>
<filter id="mao" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="{seed}"/><feDisplacementMap in="SourceGraphic" scale="{disp}"/></filter>
<filter id="tinta"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="2" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.55 1.18" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter>
<filter id="aquarela" x="-30%" y="-30%" width="160%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="3" seed="{seed+3}"/><feDisplacementMap in="SourceGraphic" scale="60"/><feGaussianBlur stdDeviation="7"/></filter>
<filter id="papel"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="3" seed="9"/><feColorMatrix type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.28  0 0 0 0 0.2  0 0 0 0.07 0"/></filter>
</defs>"""
def bgrect(T): return f'<rect width="100%" height="100%" fill="{T["bg"]}"/><rect width="100%" height="100%" filter="url(#papel)"/>'
def sym_hand(fn,C): return f'<g filter="url(#tinta)"><g filter="url(#mao)">{fn(C,0.85)}</g></g>'

def lockup(key, th, bg=True):
    _,fn=SYMS[key]; T=THEMES[th]
    if key=='d': d1,w1=text_path([('cg','ÁGUAS DE ORIGEM')],88,track=12)
    else: d1,w1=text_path([('cg','Águas '),('cgi','de'),('cg',' Origem')],118)
    d2,w2=text_path([('ws','ANA ALBERNAZ')],25,track=9)
    W=max(w1,w2)+220; symS=320
    yb1=80+symS+70+92; yb2=yb1+112; H=yb2+90
    x1=(W-w1)/2; x2=(W-w2)/2; cx=W/2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">{defs()}
{bgrect(T) if bg else ''}
<ellipse cx="{cx}" cy="{80+symS/2+8}" rx="{symS*0.52}" ry="{symS*0.46}" fill="{T['wash']}" opacity="{.55 if bg else .4}" filter="url(#aquarela)"/>
<g transform="translate({(W-symS)/2},80) scale({symS/200})">{sym_hand(fn,T['sym'])}</g>
<path fill="{T['txt']}" filter="url(#tinta)" transform="translate({x1:.1f},{yb1})" d="{d1}"/>
<path d="M{cx-58} {yb2-50} q 29 -3 58 0 t 58 0" fill="none" stroke="{T['sub']}" stroke-width="1.6" stroke-linecap="round" filter="url(#mao)"/>
<path fill="{T['sub']}" transform="translate({x2:.1f},{yb2})" d="{d2}"/>
</svg>"""

def perfil(key):
    _,fn=SYMS[key]; T=THEMES['creme']; s=600
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">{defs(disp=3)}
{bgrect(T)}
<ellipse cx="540" cy="548" rx="330" ry="310" fill="{T['wash']}" opacity=".7" filter="url(#aquarela)"/>
<g transform="translate({(1080-s)/2},{(1080-s)/2}) scale({s/200})">{sym_hand(lambda C,k: fn(C,1.25),'#5f4b66')}</g>
</svg>"""

def simbolo(key,C):
    _,fn=SYMS[key]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 220 220" width="880" height="880">{defs()}{sym_hand(fn,C)}</svg>'

out=sys.argv[1]; os.makedirs(out,exist_ok=True)
L='ABCD'
for k in SYMS:
    K=L['abcd'.index(k)]; p=f'{out}/Águas de Origem - logo {K}'
    open(f'{p} - fundo creme.svg','w').write(lockup(k,'creme'))
    open(f'{p} - fundo ameixa.svg','w').write(lockup(k,'ameixa'))
    open(f'{p} - sem fundo (para fundo claro).svg','w').write(lockup(k,'creme',bg=False))
    open(f'{p} - foto de perfil.svg','w').write(perfil(k))
    open(f'{p} - símbolo.svg','w').write(simbolo(k,'#5f4b66'))
print('ok')
