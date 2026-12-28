"""Original animated pixel-art koi pond for the GitHub profile.
Run with Python 3, Pillow and NumPy. No network or third-party assets.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import numpy as np
from math import sin,cos,pi,sqrt,atan2
ROOT=Path(__file__).resolve().parents[1]
W,H=1100,400
PW,PH=214,145
X,Y=np.meshgrid(np.arange(PW),np.arange(PH))
def font(kind,size):
    paths={'serif':['/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf','/System/Library/Fonts/Supplemental/Georgia.ttf'],'sans':['/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf','/System/Library/Fonts/Supplemental/Arial.ttf'],'mono':['/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','/System/Library/Fonts/Menlo.ttc']}
    for p in paths[kind]:
        if Path(p).exists():return ImageFont.truetype(p,size)
    return ImageFont.truetype('DejaVuSans.ttf',size)
ink='#eaf0e9';warm='#ffcaa1';muted='#a9c5d2'
base=Image.new('RGB',(W,H),'#0e1720');d=ImageDraw.Draw(base)
d.rounded_rectangle((1,1,W-2,H-2),20,fill='#142a38',outline='#577b8e',width=2)
d.rounded_rectangle((21,21,W-22,H-22),12,outline='#355b6d',width=1)
d.text((48,48),'HELLO! NICE TO MEET YOU.',font=font('mono',15),fill=warm)
d.line((48,76,510,76),fill='#426477',width=1);d.line((48,76,124,76),fill=warm,width=3)
d.text((45,101),'Dasey Dang',font=font('serif',83),fill=ink)
d.text((48,194),'Data science, with a human side.',font=font('sans',25),fill=ink)
d.text((48,249),'People, patterns & really good playlists.',font=font('mono',17),fill=warm)
d.line((48,290,510,290),fill='#426477')
d.text((48,315),'M.S.  ·  UW–MADISON',font=font('mono',15),fill=muted)
d.text((48,339),'SAN ANTONIO, TX',font=font('mono',15),fill=muted)
# Pond rendering in a deliberately small native grid, enlarged without smoothing.
pal=np.array([[47,79,111],[56,90,123],[65,104,137],[77,118,150],[88,133,165],[104,147,178]],dtype=np.uint8)
def water(t):
    wave=0.70*np.sin(X*.101+Y*.026+t)+0.5*np.cos(Y*.105-X*.015-t)+0.45*np.sin((X+Y)*.063-t)
    shade=np.clip(np.floor((wave+1.65)*1.65).astype(int),0,len(pal)-1)
    rgb=pal[shade].copy()
    # Warped, intersecting caustic lines drift gently in a seamless loop.
    a=X*.098+0.42*np.sin(Y*.12+t)+0.18*np.sin(Y*.26-t*2)
    b=Y*.105+0.48*np.sin(X*.101-t)+0.16*np.cos(X*.19+t*2)
    c=np.minimum(abs(np.sin(a)),abs(np.sin(b)))
    highlight=(c<.082)&(wave>-.65)
    rgb[highlight]=np.minimum(rgb[highlight].astype(int)+[18,25,26],255)
    return Image.fromarray(rgb)
def pt(x,y):return (int(round(x)),int(round(y)))
def ellipse(d,x,y,rx,ry,fill,outline=None):
    d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=fill,outline=outline)
def pad(d,x,y,r,turn,bloom=False):
    pts=[pt(x+r*cos(turn+.65+(2*pi-1.3)*i/20),y+r*.85*sin(turn+.65+(2*pi-1.3)*i/20)) for i in range(21)]
    pts+=[pt(x,y)]
    d.polygon([(a+2,b+2) for a,b in pts],fill='#2c5871')
    d.polygon(pts,fill='#21695e')
    d.line(pts[:9],fill='#4d9271',width=2)
    for a in [turn+1.35,turn+2.4,turn+3.5,turn+4.8]:
        d.line([pt(x,y),pt(x+r*.68*cos(a),y+r*.57*sin(a))],fill='#397c68')
    if bloom:
        bx,by=x-r*.23,y-r*.12
        for a in [0,pi/2,pi,3*pi/2]:
            ellipse(d,bx+3*cos(a),by+3*sin(a),3,3,'#f8d3d0')
        ellipse(d,bx,by,2,2,'#ffe7a5')
def ripple(d,x,y,r,phase):
    for j in range(2):
        rr=r+((phase+j*.56)%1)*9
        col='#83adbf' if j==0 else '#668ba6'
        box=(round(x-rr),round(y-rr*.67),round(x+rr),round(y+rr*.67))
        d.arc(box,200,330,fill=col,width=1); d.arc(box,20,125,fill=col,width=1)
# Centerline of each fish follows a curved elliptical path. Fins and tail
# are drawn in pixel-resolution anatomy with discrete color patches.
def koi(d,t,offset,colors,size=1):
    a=t+offset
    cx,cy=PW*.50,PH*.50
    rx,ry=54,38
    def point(k):
        ang=a-k*.033*size
        x=cx+rx*cos(ang); y=cy+ry*sin(ang)
        # slight tail undulation, amplified away from the head
        s=k/25
        x+=cos(ang)*sin(t*5+k*.24)*2.1*s*s
        y+=sin(ang)*sin(t*5+k*.24)*2.1*s*s
        return np.array([x,y])
    pts=np.array([point(k) for k in range(26)])
    tang=np.gradient(pts,axis=0);norm=np.column_stack((-tang[:,1],tang[:,0]));norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],.001)
    widths=np.array([2.6,4.3,5.3,5.9,6.3,6.5,6.6,6.5,6.3,6.1,5.9,5.6,5.3,5.0,4.7,4.3,4.0,3.7,3.4,3.1,2.8,2.5,2.1,1.9,1.6,1.35])*size
    L=pts+norm*widths[:,None];R=pts-norm*widths[:,None]
    def xy(arr):return [pt(*p) for p in arr]
    shadow=np.concatenate((L,R[::-1]))+np.array([3,3])
    d.polygon(xy(shadow),fill='#37628a')
    # Broad forked tail, in two gently fluttering lobes
    p=pts[-1];n=norm[-1];v=tang[-1]/max(np.linalg.norm(tang[-1]),.01)
    for side in [-1,1]:
        tip=p+v*(7.5*size)+n*side*(4.8*size)+n*1.3*sin(t*5)
        wing=[p-n*side*1.4,p+v*2+n*side*2.7,p+v*5+n*side*(5.7*size),tip+n*side*1.3,tip+v*2.2,tip-n*side*1.8,p+v*5+n*side*1.2,p+v*3]
        d.polygon(xy(wing),fill=colors['fin'])
        d.line(xy([p+v*2,tip]),fill=colors['finsun'],width=1)
    # Transparent pectoral fins sit behind the head and body.
    i=6
    for side in [-1,1]:
        n=norm[i]*side; v=tang[i]/max(np.linalg.norm(tang[i]),.01);p=pts[i]
        d.polygon(xy([p+n*5,p+n*(8.2*size)+v*(4+1.2*sin(t*4)),p+n*(7.1*size)+v*7,p+v*11+n*3]),fill=colors['fin'])
        d.line(xy([p+n*5,p+n*7+v*4,p+v*8+n*5]),fill=colors['finsun'])
    # Underside and top color planes.
    d.polygon(xy(np.concatenate((L,R[::-1]))),fill=colors['shadow'])
    LL=pts+norm*(widths*.88)[:,None];RR=pts-norm*(widths*.77)[:,None]
    d.polygon(xy(np.concatenate((LL,RR[::-1]))),fill=colors['white'])
    # Distinct koi markings. Irregular angled boundaries avoid a striped look.
    for start,end,side in [(0,5,-1),(7,12,1),(15,20,-1),(22,25,1)]:
        idx=np.arange(start,end+1)
        outer=pts[idx]+norm[idx]*(widths[idx]*side*.84)[:,None]
        inner=pts[idx]-norm[idx]*(widths[idx]*(.15+.45*np.sin(idx*1.7)**2)*side)[:,None]
        d.polygon(xy(np.concatenate((outer,inner[::-1]))),fill=colors['patch'])
        strip=pts[idx]+norm[idx]*(widths[idx]*side*.35)[:,None]
        d.line(xy(strip),fill=colors['light'],width=2)
    # A few tiny scales and dorsal highlight; at native resolution, deliberately pixelated.
    for j in [8,11,14,17]:
        p=pts[j]+norm[j]*1.4
        d.point(pt(*p),fill=colors['highlight'])
    d.line(xy([pts[2],pts[3],pts[4]]),fill=colors['highlight'],width=2)
    for side in [-1,1]:
        p=pts[2]+norm[2]*side*3.4
        ellipse(d,*p,1.1,1.1,'#273b4a')
    # Tiny barbels curve forward from the snout.
    p=pts[0];vf=-tang[0]/max(np.linalg.norm(tang[0]),.01)
    for side in [-1,1]:
        d.line(xy([p+norm[0]*side*1.3,p+vf*3+norm[0]*side*2.4]),fill=colors['fin'])
coral={'white':'#f4e5d4','shadow':'#b3a5ac','patch':'#db665d','light':'#f89b80','fin':'#c0c7cc','finsun':'#e8e4db','highlight':'#fff3d8'}
gold={'white':'#f9e9ca','shadow':'#b4a5a7','patch':'#ef9c43','light':'#ffcc75','fin':'#c3c9c9','finsun':'#fff1cd','highlight':'#fff8e0'}
# Round-corner art panel, with a subtle pixel border.
PBOX=(545,28,1071,374);panel_size=(PBOX[2]-PBOX[0],PBOX[3]-PBOX[1])
mask=Image.new('L',panel_size);ImageDraw.Draw(mask).rounded_rectangle((0,0,panel_size[0]-1,panel_size[1]-1),10,fill=255)
N=96;frames=[]
for i in range(N):
    t=2*pi*i/N;pond=water(t);q=ImageDraw.Draw(pond)
    # Small underwater stones, lily pads & stationary shoreline accents.
    for x,y,r in [(14,88,3),(18,94,4),(180,112,5),(190,114,3),(191,35,3),(36,26,3),(52,131,3)]:
        ellipse(q,x,y,r,r*.55,'#557f99')
    for x,y,r,ang,b in [(30,20,14,.3,True),(64,11,9,2.0,False),(191,20,12,2.8,True),(190,122,15,3.8,False),(25,124,10,5.4,True),(106,73,8,.6,False),(8,64,7,1.2,False)]:
        pad(q,x,y,r,ang,b)
    # Ripples around blooms and across the free surface.
    for j,(x,y,r) in enumerate([(30,20,14),(191,20,12),(25,124,10),(151,120,7),(72,40,4)]):
        ripple(q,x,y,r,(i/N+j*.23)%1)
    koi(q,t,.35,gold,1.42);koi(q,t,pi+.35,coral,1.32)
    # A handful of surface sparkles pulse independently.
    for j,(x,y) in enumerate([(43,48),(162,16),(175,70),(78,115),(133,35),(120,130),(13,108)]):
        if sin(t*2+j*1.51)>.3:
            q.line((x-1,y,x+1,y),fill='#a8c7d4')
            q.point((x,y-1),fill='#8ab8cd')
    f=base.copy();f.paste(pond.resize(panel_size,Image.Resampling.NEAREST),(PBOX[0],PBOX[1]),mask)
    ImageDraw.Draw(f).rounded_rectangle(PBOX,10,outline='#7194a6',width=2)
    frames.append(f)
# Stable GIF palette avoids random color changes between frames.
palette=frames[0].quantize(colors=160,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
out=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
out[0].save(ROOT/'assets/header.gif',save_all=True,append_images=out[1:],duration=105,loop=0,optimize=True,disposal=1)
frames[0].save(ROOT/'assets/header-static.png')
