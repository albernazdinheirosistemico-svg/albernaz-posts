import sys, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
SUB = sys.argv[1]=="1"; OUT=sys.argv[2]
F="/tmp/fonts/"
def font(name,size,wght):
    f=ImageFont.truetype(F+name,size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
COR=lambda s,w=500: font("CormorantGaramond%5Bwght%5D.ttf",s,w)
CORI=lambda s,w=500: font("CormorantGaramond-Italic%5Bwght%5D.ttf",s,w)
WS=lambda s,w=400: font("WorkSans%5Bwght%5D.ttf",s,w)
ROXO=(42,22,64); OURO=(216,181,106); CREME=(251,246,236)
pg={n:Image.open(glob.glob(f"/tmp/reel/hi{n}*.png")[0]).convert("RGB") for n in (1,5,6,24,27)}
PW=pg[1].size[0]  # page width px
def r(x,y,w): # rect in fraction of page width (x,y center, w width)
    return (x*PW,y*PW,w*PW)
# scenes: (dur, page, bg, rect_start, rect_end, caption)
S=[(7.7,1,ROXO,r(.5,.70,1.06),r(.5,.62,.86),"Quer conhecer por dentro o Águas de Origem? Um mapa em forma de caderno."),
   (7.3,5,ROXO,r(.5,.70,1.06),r(.5,1.06,.9),"Cada parte começa com um áudio curto, para você se acalmar e entrar na etapa."),
   (5.8,6,CREME,r(.5,.71,1.02),r(.5,.71,.93),"Depois vem uma pergunta simples, para você escrever do seu jeito."),
   (3.0,27,CREME,r(.5,.71,1.02),r(.5,.71,.93),"E uma frase para dizer em voz alta."),
   (2.9,24,CREME,r(.5,.71,1.02),r(.5,.71,.93),"Sem pressa, no seu tempo."),
   (6.8,None,ROXO,None,None,"O link para conhecer está na bio.")]
XF=0.5
def ease(t): return t*t*(3-2*t)
HL={27:(.135,.265),24:(1.175,1.305)}
DIM={}
for n,(y0,y1) in HL.items():
    im=pg[n]; d=Image.blend(im,Image.new("RGB",im.size,(60,40,80)),0.55)
    box=(int(.035*PW),int(y0*PW),int(.965*PW),int(y1*PW)); d.paste(im.crop(box),box[:2]); DIM[n]=d
def frame_page(n,bg,a,b,t):
    k=ease(t)
    if n in DIM:
        src=Image.blend(pg[n],DIM[n],min(1,max(0,(t-.15)/.5)))
    else: src=pg[n]
    cx=a[0]+(b[0]-a[0])*k; cy=a[1]+(b[1]-a[1])*k; w=a[2]+(b[2]-a[2])*k
    h=w*H/W; s=w/W
    im=src.transform((W,H),Image.AFFINE,(s,0,cx-w/2,0,s,cy-h/2),resample=Image.BICUBIC,fillcolor=bg)
    return im
def endcard(t):
    im=Image.new("RGB",(W,H),ROXO); d=ImageDraw.Draw(im)
    # drop + rings
    cx,cy=W//2,560
    d.ellipse((cx-150,cy+120,cx+150,cy+180),outline=OURO,width=3)
    d.ellipse((cx-95,cy+135,cx+95,cy+165),outline=OURO,width=3)
    d.polygon([(cx,cy-60),(cx-38,cy+40),(cx+38,cy+40)],fill=OURO); d.ellipse((cx-40,cy+5,cx+40,cy+85),fill=OURO)
    f=COR(150,500)
    for i,l in enumerate(["Águas","de Origem"]):
        d.text((W//2,860+i*150),l,font=f,fill=CREME,anchor="mm")
    d.text((W//2,1130),"Um caderno para olhar de onde vem a sua água",font=CORI(46),fill=OURO,anchor="mm")
    a=min(1,max(0,(t*6.5-1.0)/0.8))
    box=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(box)
    bd.rounded_rectangle((W//2-260,1240,W//2+260,1350),radius=55,outline=OURO+(int(255*a),),width=4)
    bd.text((W//2,1295),"Link na bio",font=WS(52,500),fill=OURO+(int(255*a),),anchor="mm")
    im.paste(box,(0,0),box); return im
def wrap(d,text,f,maxw):
    out=[];cur=""
    for w in text.split():
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: out.append(cur);cur=w
    out.append(cur); return out
CAPF=WS(50,500)
def caption(im,text,alpha,y0=1300):
    if alpha<=0: return im
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    lines=wrap(d,text,CAPF,880); lh=66; bh=len(lines)*lh+60
    d.rounded_rectangle((60,y0,W-60,y0+bh),radius=28,fill=ROXO+(int(225*alpha),))
    for i,l in enumerate(lines):
        d.text((W//2,y0+30+lh/2+i*lh),l,font=CAPF,fill=CREME+(int(255*alpha),),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
def render(i,t):  # t local seconds
    dur,n,bg,a,b,cap=S[i]
    im=endcard(t/dur) if n is None else frame_page(n,bg,a,b,t/dur)
    if SUB:
        al=min(1,t/0.35, (dur-t)/0.35+ (1 if i==len(S)-1 else 0))
        im=caption(im,cap,max(0,min(1,al)),1420 if n is None else (300 if i==4 else 1300))
    return im
starts=[];acc=0
for s in S: starts.append(acc); acc+=s[0]
TOT=acc
p=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
  "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for fi in range(int(TOT*FPS)):
    T=fi/FPS
    i=max(j for j in range(len(S)) if starts[j]<=T)
    im=render(i,T-starts[i])
    # crossfade into next scene
    if i+1<len(S) and T>starts[i+1]-XF:
        im2=render(i+1,0); im=Image.blend(im2,im,(starts[i+1]-T)/XF)  # simple
    if T<0.4: im=Image.blend(Image.new("RGB",(W,H),ROXO),im,T/0.4)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("tot",TOT)
