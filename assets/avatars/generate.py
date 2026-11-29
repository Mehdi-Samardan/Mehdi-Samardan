from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import math
N=48
def M(top,h,left,w,sw):
    s=set(); right=left+w-1
    for r in range(top,top+h):
        for k in range(sw): s|={(r,left+k),(r,right-k)}
    # V: deep diagonals reaching ~55% of the height, 3 px wide
    half=w//2; depth=int(h*0.55)
    for k in range(depth+1):
        x=left+sw+(half-sw)*k/depth
        for c in range(int(x)-2,int(x)+1):
            if left<=c<left+half: s|={(top+k,c),(top+k,right-(c-left))}
    return s
def mirror(s): return s|{(r,N-1-c) for r,c in s}
def glyph(rows,r0,c0):
    return {(r0+dr,c0+dc) for dr,row in enumerate(rows) for dc,ch in enumerate(row) if ch=="#"}
def center(s):
    rs=[r for r,_ in s]; cs=[c for _,c in s]
    dr=(N-1-max(rs)-min(rs))//2; dc=(N-1-max(cs)-min(cs))//2
    return {(r+dr,c+dc) for r,c in s}
def ring(rad,step):
    s=set()
    for k in range(0,360,step):
        a=math.radians(k); s.add((round(N/2-.5+rad*math.sin(a)),round(N/2-.5+rad*math.cos(a))))
    return mirror(s|{(N-1-r,c) for r,c in s})
DINO=[".........###.",
      "........#####",
      "........##.##",
      "........##...",
      ".......##....",
      ".......##....",
      "..#######....",
      ".#########...",
      "##########...",
      "#..##...##...",
      "...##...##..."]
variants={}
# 1 minimal: M + dotted ring
variants["minimal"]=center(M(0,20,0,24,4))|ring(21,10)
# 2 code: < M >
lt=["....##","...##.","..##..",".##...","##....",".##...","..##..","...##.","....##"]
s=M(0,18,9,20,4)|glyph(lt,4,0)|glyph([r[::-1] for r in lt],4,32)
variants["code"]=center(s)
# 3 dino: two mirrored dinos facing the M, standing on a shared ground line
s=M(0,18,16,16,3)
s|=glyph(DINO,7,1)                       # left dino faces right
s=mirror({p for p in s if p[1]<N/2}) if False else s
s|={(r,N-1-c) for r,c in glyph(DINO,7,1)}
s|={(19,c) for c in range(2,46)}                       # ground line
variants["dino"]=center(s)
# 4 circuit: M with four symmetric traces to corner nodes
s=M(14,20,12,24,4)
def node(r,c): return {(r+a,c+b) for a in (-1,0,1) for b in (-1,0,1) if (a,b)!=(0,0)}
tr={(13,13),(12,13),(11,12),(10,11),(9,10)}|node(8,9)
tr|={(34,13),(35,13),(36,12),(37,11),(38,10)}|node(39,9)
s|=mirror(tr)
variants["circuit"]=center(s)
# 5 sigma: M with Σ-style bars above and below (math)
s=M(8,18,12,24,4)
s|={(4,c) for c in range(12,36)}|{(29,c) for c in range(12,36)}
D=(17,18,21,22,25,26,29,30)
s|={(2,c) for c in D}|{(31,c) for c in D}
variants["sigma"]=center(s)


from math import comb
# 6 sierpinski: Pascal mod 2, 16 rows, each entry 2x2 px
s=set()
for n in range(16):
    for k in range(n+1):
        if comb(n,k)%2:
            c0=24-(n+1)+2*k
            s|={(2*n+a,c0+b) for a in (0,1) for b in (0,1)}
variants["sierpinski"]=center(s)
# 7 infinity: lemniscate of Bernoulli, drawn by distance to the curve
pts=[]
for k in range(4000):
    t=2*math.pi*k/4000; den=1+math.sin(t)**2
    pts.append((19*math.cos(t)/den, 19*math.sin(t)*math.cos(t)/den))
s=set()
for r in range(N):
    for c in range(N):
        x=c-23.5; y=r-23.5
        if min((x-px)**2+(y-py)**2 for px,py in pts)<1.45**2: s.add((r,c))
variants["infinity"]=center(s)
# 8 pi
s={(r,c) for r in range(0,4) for c in range(8,40)}
for r in range(4,20):
    for c in (15,16,17,18): s.add((r,c))
s|={(r,c) for r in (18,19) for c in (13,14)}
s=mirror(s)
variants["pi"]=center(s)
# 9 mandelbrot, rotated so it is left-right symmetric
s=set()
for r in range(N):
    for c in range(N):
        re_=-2.05+2.6*r/(N-1); im=(c-23.5)/(N-1)*2.6
        z=0; cc=complex(re_,im); n=0
        while abs(z)<=2 and n<80: z=z*z+cc; n+=1
        if n==80: s.add((r,c))
variants["mandelbrot"]=center(s)
# 10 window: terminal window with M inside
s={(r,c) for r in (0,27) for c in range(8,40)}|{(r,c) for r in range(0,28) for c in (8,39)}
s|={(4,c) for c in range(8,40)}
s|={(2,c) for c in (21,22,25,26)}|{(1,c) for c in (21,22,25,26)}
s|=M(9,14,16,16,3)
variants["window"]=center(s)


# ---------- helpers for curve/shape designs (coords relative to centre) ----------
def curve(pts,w):
    out=set()
    for r in range(N):
        for c in range(N):
            x=c-23.5; y=r-23.5
            if any((x-px)**2+(y-py)**2<w*w for px,py in pts): out.add((r,c))
    return out
def field(fn):
    return {(r,c) for r in range(N) for c in range(N) if fn(c-23.5,r-23.5)}
def segdist(x,y,x0,y0,x1,y1):
    dx,dy=x1-x0,y1-y0; t=max(0,min(1,((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-x0-t*dx,y-y0-t*dy)
def ell(a,b,rot,n=600):
    cr,sr=math.cos(rot),math.sin(rot)
    return [(a*math.cos(t)*cr-b*math.sin(t)*sr, a*math.cos(t)*sr+b*math.sin(t)*cr) for t in (2*math.pi*k/n for k in range(n))]
# 11 egg with a symmetric crack
def eggfn(x,y):
    a=13.5; b=18.5; w=a*(1-0.14*(-y/b))
    return (x/w)**2+(y/b)**2
eg=field(lambda x,y: 0.80<eggfn(x,y)<=1.0)
crack=[]
for k in range(400):
    x=-14+28*k/399; tri=abs(((abs(x)/3.2)%2)-1)
    crack.append((x,1+3.2*tri))
cr=curve(crack,0.75)
inside=field(lambda x,y: eggfn(x,y)<=0.8)
variants["egg"]=mirror(eg|(cr&inside))
# 12 equalizer (mirrored audio bars)
hs=[2,4,6,5,9,8,12,10,15,13,17,16]
s=set()
for i,h in enumerate(hs):
    c0=2+i*2 if False else 0
for i,h in enumerate(hs):
    col=1+i*2
    for rr in range(-h//1,h+1):
        if abs(rr)<=h: s.add((23+rr if rr<=0 else 24+rr-1,col)) if False else None
s=set()
for i,h in enumerate(hs):           # bar i occupies 1px wide column pair with gap
    c=2+i*2-1 if False else 1+i*2
    for k in range(h):
        s|={(23-k,c),(24+k,c)}
variants["equalizer"]=mirror({(r,c+0) for r,c in s})
# 13 planet with a ring
body=field(lambda x,y: x*x+y*y<11**2)
ringo=field(lambda x,y: 0.78<(x/21)**2+(y/5.5)**2<1.0)
front=field(lambda x,y: y>0)        # ring passes in front of the planet on the lower half
hidden={p for p in ringo if p in body and p not in front}
gapr=field(lambda x,y: 0.62<(x/21)**2+(y/5.5)**2<=0.78 and y>0)  # dark gap so the ring reads in front
variants["planet"]=mirror(((body-gapr)|ringo)-hidden|{p for p in ringo if p in body and p in front})
# 14 hexagon with M
hexp=[]
for k in range(6):
    a0=math.pi/2+k*math.pi/3; a1=a0+math.pi/3
    for t in range(80):
        u=t/80; hexp.append((19*((1-u)*math.cos(a0)+u*math.cos(a1)), 19*((1-u)*math.sin(a0)+u*math.sin(a1))))
variants["hexagon"]=mirror(curve(hexp,0.9)|M(16,16,16,16,3))
# 15 koch snowflake
def koch(p,q,d):
    if d==0: return [p]
    (x0,y0),(x1,y1)=p,q; dx,dy=(x1-x0)/3,(y1-y0)/3
    a=(x0+dx,y0+dy); b=(x0+2*dx,y0+2*dy)
    pk=(a[0]+dx*0.5+dy*math.sqrt(3)/2, a[1]+dy*0.5-dx*math.sqrt(3)/2)
    return koch(p,a,d-1)+koch(a,pk,d-1)+koch(pk,b,d-1)+koch(b,q,d-1)
R0=17; V=[(R0*math.cos(-math.pi/2+k*2*math.pi/3), R0*math.sin(-math.pi/2+k*2*math.pi/3)+2) for k in range(3)]
poly=[]
for k in range(3): poly+=koch(V[k],V[(k+1)%3],3)
dense=[]
for i in range(len(poly)):
    (x0,y0),(x1,y1)=poly[i],poly[(i+1)%len(poly)]
    for t in range(6): dense.append((x0+(x1-x0)*t/6,y0+(y1-y0)*t/6))
variants["koch"]=mirror(center(curve(dense,0.7)))
# 16 rose curve r = cos(4θ)
rose=[(20*math.cos(4*t)*math.cos(t),20*math.cos(4*t)*math.sin(t)) for t in (2*math.pi*k/3000 for k in range(3000))]
variants["rose"]=mirror(curve(rose,0.8))
# 17 identicon (seeded, GitHub-style 5x5 mirrored)
import hashlib
hb=hashlib.sha256(b"mehdi-samardan").digest()
s=set()
for i in range(15):
    if hb[i]%3:
        row,col=i//3,i%3
        for a in range(6):
            for b in range(6): s.add((7+row*7+a,7+col*7+b))
variants["identicon"]=mirror(s)
# 18 dino footprint
def foot(x,y):
    toes=[(0,-2,0,-19,2.6),(-3,0,-14,-13,2.4),(3,0,14,-13,2.4)]
    if any(segdist(x,y,a,b,c,d)<r*(0.55+0.45*max(0,min(1,(y+19)/19+0.2))) for a,b,c,d,r in toes): return True
    return (x/6.5)**2+((y-6)/8)**2<1
variants["footprint"]=mirror(center(field(foot)))
PAL={"white":("#ffffff","#161616","#000000",0.4),
     "green":("#39ff88","#0b2416","#000000",0.5),
     "amber":("#ffb000","#241a05","#000000",0.5),
     "cyan":("#5ee7ff","#0a1f26","#000000",0.5),
     "inverse":("#000000","#d6d6d6","#ffffff",0.0)}
CATS={"monogram":["minimal","code","hexagon","window","circuit","sigma"],
      "math":["pi","infinity","sierpinski","koch","rose","mandelbrot"],
      "dino":["dino","egg","footprint"],
      "misc":["planet","equalizer","identicon"]}
assert sorted(sum(CATS.values(),[]))==sorted(variants)
S=1024; TARGET=330   # glyph must fit in a circle of this radius -> wide, even margin under GitHub's round crop
def render(g,path,pal):
    fgc,dotc,bgc,gl=PAL[pal]
    rs=[r for r,_ in g]; cs=[c for _,c in g]
    cy=(min(rs)+max(rs)+1)/2; cx=(min(cs)+max(cs)+1)/2      # exact bbox centre in cell units
    ext=max(math.hypot(r+.5-cy,c+.5-cx)+.71 for r,c in g)  # farthest cell corner from centre
    cell=TARGET/ext
    ox=S/2-cx*cell; oy=S/2-cy*cell                          # sub-pixel exact centring
    pad=max(1,cell*0.1); rad=cell*0.15
    bg=Image.new("RGB",(S,S),bgc); d=ImageDraw.Draw(bg)
    fg=Image.new("RGB",(S,S),bgc); f=ImageDraw.Draw(fg)
    mask=Image.new("L",(S,S),0); mk=ImageDraw.Draw(mask)
    lo=-int(oy/cell)-2; hi=int((S-oy)/cell)+2
    for r in range(lo,hi):
        for c in range(-int(ox/cell)-2,int((S-ox)/cell)+2):
            x=ox+c*cell; y=oy+r*cell
            if (r,c) in g:
                box=[x+pad,y+pad,x+cell-pad,y+cell-pad]
                f.rounded_rectangle(box,radius=rad,fill=fgc); mk.rounded_rectangle(box,radius=rad,fill=255)
            elif math.hypot(x+cell/2-S/2,y+cell/2-S/2)<S/2-cell:
                q=cell*0.08; d.rectangle([x+cell/2-q,y+cell/2-q,x+cell/2+q,y+cell/2+q],fill=dotc)
    if gl:
        glow=fg.filter(ImageFilter.GaussianBlur(cell*0.7)).point(lambda v:int(v*gl))
        bg=ImageChops.lighter(bg,glow)
    bg.paste(fg,(0,0),mask); bg.save(path,optimize=True)
import os,shutil
R="/home/mehdi/Documents/GitHub/Mehdi-Samardan/assets/avatars"
for cat in CATS: shutil.rmtree(f"{R}/{cat}",ignore_errors=True)
for cat,names in CATS.items():
    for n in names:
        g=variants[n]; assert all((r,N-1-c) in g for r,c in g),n
        os.makedirs(f"{R}/{cat}/{n}",exist_ok=True)
        for pal in PAL: render(g,f"{R}/{cat}/{n}/{pal}.png",pal)
# preview sheets (one per category, round-cropped like GitHub) + overview
def thumb(p,sz):
    im=Image.open(p).resize((sz,sz),Image.LANCZOS)
    m=Image.new("L",(sz,sz),0); ImageDraw.Draw(m).ellipse([0,0,sz-1,sz-1],fill=255); return im,m
T=150;G=20
font=ImageFont.load_default(size=22) if hasattr(ImageFont,"load_default") else None
for cat,names in CATS.items():
    W=len(PAL)*(T+G)+G+150; H=len(names)*(T+G)+G+40
    sh=Image.new("RGB",(W,H),"#1b1b1b"); dd=ImageDraw.Draw(sh)
    for j,pal in enumerate(PAL): dd.text((150+G+j*(T+G)+T/2,22),pal,fill="#aaa",font=font,anchor="mm")
    for i,n in enumerate(names):
        dd.text((G,40+G+i*(T+G)+T/2),n,fill="#ddd",font=font,anchor="lm")
        for j,pal in enumerate(PAL):
            im,m=thumb(f"{R}/{cat}/{n}/{pal}.png",T); sh.paste(im,(150+G+j*(T+G),40+G+i*(T+G)),m)
    sh.save(f"{R}/{cat}/preview.png",optimize=True)
