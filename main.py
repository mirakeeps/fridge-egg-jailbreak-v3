#!/usr/bin/env python3
"""The Great Egg Jailbreak v3 - stdlib only, draws 1024x1024 PNG."""
import os, struct, zlib, math

W = H = 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
if OUT and not OUT.endswith(".png"):
    OUT_PATH = os.path.join(OUT, "entry.png")
else:
    OUT_PATH = OUT if OUT else "/output/entry.png"
# If env not set, harness expects /output/entry.png; locally fallback handled by caller copying
if "MAKEFUN_OUTPUT_DIR" not in os.environ:
    OUT_PATH = "/output/entry.png"

buf = bytearray(W * H * 3)

def hexc(s):
    s = s.lstrip('#'); return (int(s[0:2],16), int(s[2:4],16), int(s[4:6],16))

def set_px(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y*W+x)*3; buf[i]=col[0]; buf[i+1]=col[1]; buf[i+2]=col[2]

def blend_px(x, y, col, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y*W+x)*3
        buf[i]=int(buf[i]*(1-a)+col[0]*a); buf[i+1]=int(buf[i+1]*(1-a)+col[1]*a); buf[i+2]=int(buf[i+2]*(1-a)+col[2]*a)

def fill_rect(x0,y0,x1,y1,col):
    x0=max(0,int(x0)); x1=min(W,int(x1)); y0=max(0,int(y0)); y1=min(H,int(y1))
    r,g,b=col
    row=bytes((r,g,b))*(x1-x0)
    for y in range(y0,y1):
        i=(y*W+x0)*3; buf[i:i+len(row)]=row

def ellipse(cx,cy,rx,ry,col,blend=None):
    x0=max(0,int(cx-rx-2)); x1=min(W,int(cx+rx+2)); y0=max(0,int(cy-ry-2)); y1=min(H,int(cy+ry+2))
    for y in range(y0,y1):
        dy=(y-cy)/ry
        for x in range(x0,x1):
            dx=(x-cx)/rx
            if dx*dx+dy*dy<=1:
                if blend is None: set_px(x,y,col)
                else: blend_px(x,y,col,blend)

def circle(cx,cy,r,col,blend=None): ellipse(cx,cy,r,r,col,blend)

def polygon(points,col,blend=None):
    xs=[p[0] for p in points]; ys=[p[1] for p in points]
    x0=max(0,int(min(xs))); x1=min(W,int(max(xs))+1); y0=max(0,int(min(ys))); y1=min(H,int(max(ys))+1)
    n=len(points)
    for y in range(y0,y1):
        # scanline
        nodes=[]
        for i in range(n):
            x1p,y1p=points[i]; x2p,y2p=points[(i+1)%n]
            if (y1p<=y<y2p) or (y2p<=y<y1p):
                nodes.append(x1p+(y-y1p)/(y2p-y1p)*(x2p-x1p))
        nodes.sort()
        for i in range(0,len(nodes)-1,2):
            xa=int(nodes[i]); xb=int(nodes[i+1])
            for x in range(max(0,xa),min(W,xb+1)):
                if blend is None: set_px(x,y,col)
                else: blend_px(x,y,col,blend)

def line(x0,y0,x1,y1,col,width=5):
    steps=max(abs(x1-x0),abs(y1-y0),1)
    r=width/2
    for s in range(int(steps)+1):
        t=s/steps; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
        circle(x,y,r,col)

def thick_line(*a,**k): line(*a,**k)

def rounded_rect(x0,y0,x1,y1,rad,col):
    fill_rect(x0+rad,y0,x1-rad,y1,col); fill_rect(x0,y0+rad,x1,y1-rad,col)
    circle(x0+rad,y0+rad,rad,col); circle(x1-rad,y0+rad,rad,col); circle(x0+rad,y1-rad,rad,col); circle(x1-rad,y1-rad,rad,col)

# colors
DARK=hexc("#20242c"); CREAM=hexc("#f7ead2"); SHADOW_EGG=hexc("#d9c39a")
CARTON=hexc("#b09a76"); CUP=hexc("#6e5c40"); YOLK=hexc("#f5a623"); GLOW=hexc("#ffd98a")
KETCHUP=hexc("#c93a3a"); SPAG=hexc("#ffe9a8"); SILVER=hexc("#cfd8e3")

def draw_egg(cx,cy,rx,ry,face="determined",cap=False):
    # shadow
    ellipse(cx+4,cy+6,rx,ry,hexc("#0a1622"))
    ellipse(cx,cy,rx,ry,DARK)
    ellipse(cx,cy,rx-5,ry-5,CREAM)
    # shadow side
    ellipse(cx+rx*0.45,cy+ry*0.2,rx*0.55,ry*0.7,SHADOW_EGG)
    ellipse(cx-rx*0.15,cy-ry*0.1,rx*0.65,ry*0.75,CREAM)
    if face=="determined":
        # brows angled
        line(cx-28,cy-18,cx-8,cy-10,DARK,6); line(cx+28,cy-18,cx+8,cy-10,DARK,6)
        circle(cx-16,cy+2,7,DARK); circle(cx+16,cy+2,7,DARK)
        # mouth firm
        line(cx-12,cy+28,cx+14,cy+24,DARK,6)
    elif face=="worried":
        line(cx-26,cy-20,cx-8,cy-14,DARK,5); line(cx+26,cy-20,cx+8,cy-14,DARK,5)
        circle(cx-15,cy,7,DARK); circle(cx+15,cy,7,DARK)
        ellipse(cx,cy+28,10,13,DARK)
    elif face=="sleep":
        line(cx-24,cy,cx-8,cy,DARK,5); line(cx+8,cy,cx+24,cy,DARK,5)
        line(cx-8,cy+24,cx+8,cy+24,DARK,4)
    elif face=="lookout":
        circle(cx-14,cy-2,6,DARK); circle(cx+14,cy-2,6,DARK)
        line(cx-10,cy+22,cx+12,cy+22,DARK,5)
    elif face=="happy":
        circle(cx-15,cy-4,6,DARK); circle(cx+15,cy-4,6,DARK)
        # smile arc
        for a in range(20,161,10):
            rad=math.radians(a); circle(cx+math.cos(rad)*16,cy+12+math.sin(rad)*10,3,DARK)
    if cap:
        # cap dome
        ellipse(cx,cy-ry+18,rx*0.95,ry*0.45,hexc("#2e7d6b"))
        fill_rect(cx,cy-ry+8,cx+rx+28,cy-ry+22,hexc("#2e7d6b"))
        ellipse(cx,cy-ry+18,rx*0.95,ry*0.45,hexc("#2e7d6b"))

def arm(x0,y0,x1,y1): line(x0,y0,x1,y1,DARK,9); line(x0,y0,x1,y1,CREAM,4)

def main():
    # background vertical gradient
    top=hexc("#0a1e33"); bot=hexc("#16405e")
    for y in range(H):
        t=y/H; col=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
        fill_rect(0,y,W,y+1,col)
    # back wall panels
    fill_rect(70,60,954,920,hexc("#0f2c44"))
    # light cone first (behind shelves? cone over wall)
    polygon([(180,140),(820,520),(620,560)],GLOW,blend=0.18)
    polygon([(180,140),(900,760),(700,820)],GLOW,blend=0.10)
    # background bottles upper left/right (sleepers)
    for (x,y,w,h,c) in [(90,320,90,180,hexc("#3a6b4f")),(880,300,100,200,KETCHUP),(800,340,70,160,hexc("#5b7fa6"))]:
        rounded_rect(x,y,x+w,y+h,18,c); rounded_rect(x+w//3,y-28,x+w*2//3,y,8,c)
        # closed eyes on bottle
        line(x+22,y+70,x+38,y+70,DARK,4); line(x+w-38,y+70,x+w-22,y+70,DARK,4)
    # jars lower sides
    for (x,y,w,h,c) in [(80,620,130,160,hexc("#7a6a4a")),(830,610,140,170,hexc("#4a5f7a"))]:
        rounded_rect(x,y,x+w,y+h,20,c); fill_rect(x,y,x+w,y+18,hexc("#2c3e50"))
        line(x+30,y+80,x+50,y+80,DARK,4); line(x+w-50,y+80,x+w-30,y+80,DARK,4)

    # shelves - BRIGHTENED
    # upper shelf top
    polygon([(40,500),(984,500),(984,545),(40,545)],hexc("#3d6584"))
    fill_rect(40,500,984,518,hexc("#5a87a8"))
    fill_rect(40,518,984,545,hexc("#2c4f6a"))
    # lower shelf RAISED
    polygon([(40,770),(984,770),(984,820),(40,820)],hexc("#3d6584"))
    fill_rect(40,770,984,790,hexc("#648cae"))
    fill_rect(40,790,984,820,hexc("#2c4f6a"))
    # floor
    fill_rect(40,820,984,970,hexc("#0d2438"))
    # light pool on shelves
    ellipse(520,512,340,22,GLOW,blend=0.25)
    ellipse(520,782,360,24,GLOW,blend=0.28)

    # FALL LINES - three thick converging streaks, carton edge -> splat
    for (sx, ex) in [(420, 430), (470, 470), (520, 512)]:
        for yy in range(550, 720, 34):
            t = (yy - 550) / 170
            x = sx + (ex - sx) * t
            line(x, yy, x, yy + 20, SPAG, 9)
    line(395, 565, 405, 705, SPAG, 5); line(548, 565, 538, 705, SPAG, 5)

    # CARTON lid behind
    polygon([(300,360),(300,210),(700,190),(720,360)],hexc("#8f7a5a"))
    polygon([(315,350),(315,230),(690,215),(700,350)],hexc("#c2ab84"))
    # carton body
    polygon([(270,380),(740,380),(720,505),(290,505)],CARTON)
    polygon([(270,380),(740,380),(730,420),(280,420)],hexc("#cbb28a"))
    # cups front row dark holes
    for cx in (330,430,530,630):
        ellipse(cx,455,42,22,CUP); ellipse(cx,450,36,17,hexc("#4a3d28"))
    # sleeper eggs in carton back
    draw_egg(360,350,38,48,"sleep"); draw_egg(500,340,40,50,"sleep"); draw_egg(610,350,36,46,"sleep")

    # SPOON LADDER - steep diagonal, bowl down-left on shelf, handle to rim
    line(255,495,395,365,SILVER,22); line(255,495,395,365,DARK,26); line(255,495,395,365,SILVER,18)
    # redraw: outline effect simplified - draw thick dark then silver inner
    line(255,495,398,362,DARK,24); line(255,495,398,362,SILVER,16)
    ellipse(245,505,52,28,DARK); ellipse(245,505,44,21,SILVER); ellipse(245,505,30,12,hexc("#9fb2c3"))

    # HERO egg high on spoon, arms outside body gripping the handle below
    draw_egg(395,300,58,72,"determined")
    line(352,330,382,368,DARK,11); line(438,330,408,368,DARK,11)
    circle(382,368,9,DARK); circle(408,368,9,DARK)

    # LOOKOUT at carton end (right)
    draw_egg(705,320,46,58,"lookout",cap=True)
    # hand shading eyes: short dark arm up to the cap brim only
    line(738,330,752,292,DARK,10); circle(752,290,9,DARK)

    # ROPE BEAT center-right, bigger
    # rim egg
    draw_egg(585,315,48,60,"worried")
    # spaghetti rope thick pale from rim down
    line(635,350,650,470,SPAG,10); line(635,350,650,470,hexc("#d9b96a"),4)
    # hanging egg bigger, gripping rope with hands at rope height, arms at sides
    draw_egg(650,540,56,68,"worried")
    line(602,530,638,492,DARK,11); line(698,530,662,492,DARK,11)
    circle(642,486,9,DARK); circle(658,486,9,DARK)
    # egg below on lower shelf, arms up in a clear V
    draw_egg(675,715,52,62,"happy")
    line(632,695,600,645,DARK,11); line(632,695,600,645,CREAM,4)
    line(718,695,750,645,DARK,11); line(718,695,750,645,CREAM,4)
    # Actually below egg should be above shelf 770: cy 715 ok feet at 777

    # FALLEN SPLAT on lower shelf, directly below carton center
    ellipse(470,765,150,38,hexc("#fff6dd")); ellipse(470,765,150,38,CREAM)
    # outline splat blobs
    for (bx,by,br) in [(340,760,28),(600,760,30),(410,745,22),(540,745,20)]:
        circle(bx,by,br,CREAM)
    ellipse(470,758,95,30,YOLK); ellipse(455,750,55,22,hexc("#ffb84d"))
    # shell halves apart
    polygon([(330,730),(380,715),(395,755),(340,765)],DARK); polygon([(335,732),(378,720),(390,752),(345,760)],CREAM)
    polygon([(560,715),(615,730),(620,765),(565,755)],DARK); polygon([(565,720),(610,733),(615,760),(570,752)],CREAM)
    # X X eyes on yolk
    for cx in (445,495):
        line(cx-12,738,cx+12,762,DARK,7); line(cx+12,738,cx-12,762,DARK,7)

    # BULB top-left
    line(180,0,180,95,DARK,8)
    # glow radial
    for r,a in [(150,0.08),(110,0.12),(75,0.18)]:
        circle(180,150,r,GLOW,blend=a)
    circle(180,150,42,DARK); circle(180,150,36,GLOW); circle(168,138,12,hexc("#fff3c4"))

    # vignette corners dark blend
    for (cx,cy) in [(0,0),(1024,0),(0,1024),(1024,1024)]:
        for r in range(40,280,40):
            circle(cx,cy,r,hexc("#050f1a"),blend=0.06)

    # write PNG
    os.makedirs(os.path.dirname(OUT_PATH) or ".", exist_ok=True)
    # also allow local override via second env for preview? keep simple
    write_png(OUT_PATH)

def write_png(path):
    raw=bytearray()
    row_bytes=W*3
    for y in range(H):
        raw.append(0); raw.extend(buf[y*row_bytes:(y+1)*row_bytes])
    comp=zlib.compress(bytes(raw), level=6)
    def chunk(typ,data):
        c=struct.pack(">I",len(data))+typ+data; c+=struct.pack(">I", zlib.crc32(typ+data) & 0xffffffff); return c
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR', struct.pack(">IIBBBBB",W,H,8,2,0,0,0))
    png+=chunk(b'IDAT', comp)
    png+=chunk(b'IEND', b'')
    with open(path,'wb') as f: f.write(png)

if __name__=="__main__":
    main()
