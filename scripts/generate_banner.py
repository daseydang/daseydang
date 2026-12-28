"""Generate the self-contained animated GitHub header. Python 3 + Pillow."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from math import sin, cos, pi, exp, sqrt
ROOT=Path(__file__).resolve().parents[1]
W,H=1100,380
def font(kind,size):
    paths={'serif':['/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf','/System/Library/Fonts/Supplemental/Georgia.ttf'],'sans':['/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf','/System/Library/Fonts/Supplemental/Arial.ttf'],'mono':['/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','/System/Library/Fonts/Menlo.ttc']}
    for p in paths[kind]:
        if Path(p).exists():return ImageFont.truetype(p,size)
    return ImageFont.truetype('DejaVuSans.ttf',size)
ivory='#fff1e5'; peach='#ffbf99'; lilac='#dfa5e3'; muted='#c7a4c8'; dark='#171019'; grid='#4d354d'
base=Image.new('RGB',(W,H),dark)
d=ImageDraw.Draw(base)
d.rounded_rectangle((1,1,W-2,H-2),radius=20,fill='#231627',outline='#90628d',width=2)
# A restrained gradient in the record area, bounded inside the decorative panel.
for i in range(14):
    r=155-i*5
    a=i/13
    color=(int(43+7*a),int(28+1*a),int(46+13*a))
    d.ellipse((856-r,177-r,856+r,177+r), fill=color)
d.rounded_rectangle((24,24,1076,356),radius=11,outline='#674263',width=1)
d.line((52,66,603,66),fill='#70516b',width=1)
d.line((52,66,140,66),fill=peach,width=3)
d.text((52,39),'HELLO! NICE TO MEET YOU.',font=font('mono',15),fill=peach)
d.text((51,88),'Dasey Dang',font=font('serif',91),fill=ivory)
d.text((56,198),'Data science, with a human side.',font=font('sans',27),fill=ivory)
d.line((56,299,628,299),fill='#70516b',width=1)
d.text((56,320),'M.S.  ·  UW–MADISON',font=font('mono',15),fill=muted)
d.text((365,320),'SAN ANTONIO, TX',font=font('mono',15),fill=muted)
# Grooves, constellation intersections, and a small waveform.
cx,cy=856,177
for r in [151,129,111,92,73,51,31]:
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline='#70456d' if r in [151,92,31] else '#50344f',width=1)
for j in range(48):
    a=2*pi*j/48
    rr=146 if j%4==0 else 149
    d.line((cx+rr*cos(a),cy+rr*sin(a),cx+155*cos(a),cy+155*sin(a)),fill='#ad749c' if j%4==0 else '#63405c',width=1)
d.line((cx-155,cy,cx+155,cy),fill='#62405e')
d.line((cx,cy-155,cx,cy+155),fill='#62405e')
d.text((856,337),'THE SIGNAL IN THE NOISE',font=font('mono',13),fill=peach,anchor='ma')
for x,y,r in [(655,106,6),(1036,80,5),(1016,300,7),(666,282,4)]:
    d.line((x-r,y,x+r,y),fill=peach,width=1);d.line((x,y-r,x,y+r),fill=peach,width=1)
d.ellipse((659,77,662,80),fill=lilac);d.ellipse((1029,124,1033,128),fill=lilac)
phrase='People, patterns & really good playlists.'
N=84
frames=[]
for i in range(N):
    f=base.copy();q=ImageDraw.Draw(f);t=i/N*2*pi
    # Waveform dances across the disc, with a rotating modulation.
    for j in range(47):
        x=cx-133+j*5.78;u=j/46
        a=(5+36*abs(sin(j*.47+2*t)))*sin(pi*u)**.65
        q.line((x,cy-a,x,cy+a),fill='#795077',width=2)
    for color,amp,offset,width in [(lilac,43,1.2,2),(peach,61,0,3)]:
        pts=[]
        for j in range(270):
            u=j/269; x=cx-135+270*u
            y=cy+amp*(sin(pi*u)**.8)*sin(6*pi*u+t+offset)
            pts.append((x,y))
        q.line(pts,fill=color,width=width,joint='curve')
    # Two contrasting orbiting points.
    for r,theta,col in [(129,t,peach),(151,-t+.65,lilac)]:
        x=cx+r*cos(theta);y=cy+r*sin(theta)
        q.ellipse((x-8,y-8,x+8,y+8),outline=col,width=1)
        q.ellipse((x-4,y-4,x+4,y+4),fill=col)
    # The first frame is readable even if animation is disabled.
    n=len(phrase) if i<15 or i>=60 else max(0,min(len(phrase),round((i-24)/36*len(phrase))))
    txt=phrase[:n];ft=font('mono',19)
    q.text((56,251),txt,font=ft,fill=peach)
    if i%12<8:
        end=56+q.textlength(txt,font=ft)+5;q.rectangle((end,250,end+2,274),fill=lilac)
    frames.append(f.quantize(colors=160,method=Image.Quantize.MEDIANCUT))
frames[0].save(ROOT/'assets/header.gif',save_all=True,append_images=frames[1:],duration=85,loop=0,optimize=True,disposal=1)
frames[0].convert('RGB').save(ROOT/'assets/header-static.png')
