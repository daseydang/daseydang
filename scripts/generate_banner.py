"""Generate the original animated header. Python 3 + Pillow required."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
ROOT=Path(__file__).resolve().parents[1]
W,H=1100,365
def font(kind,size):
    candidates={'serif':['/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf','/System/Library/Fonts/Supplemental/Georgia.ttf'], 'sans':['/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf','/System/Library/Fonts/Supplemental/Arial.ttf'],'mono':['/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','/System/Library/Fonts/Menlo.ttc']}
    for x in candidates[kind]:
        if Path(x).exists():return ImageFont.truetype(x,size)
    return ImageFont.truetype('DejaVuSans.ttf',size)
bg='#211723'; ivory='#fff2e4'; rose='#f2b090'; muted='#c9aeca'; line='#60415e'; violet='#d7a0cf'
base=Image.new('RGB',(W,H),'#100e13');d=ImageDraw.Draw(base)
d.rounded_rectangle((1,1,W-2,H-2),radius=20,fill=bg,outline=line,width=2)
d.rounded_rectangle((24,23,1076,342),radius=13,outline='#65445e',width=1)
d.line((48,51,1052,51),fill=line,width=1)
d.rectangle((48,48,132,54),fill=rose)
d.text((55,66),'DASEY DANG  /  RESEARCH & TECHNOLOGY',font=font('mono',15),fill=rose)
d.text((51,103),'Dasey Dang',font=font('serif',95),fill=ivory)
d.text((56,211),'DATA SCIENCE  ×  HUMAN BEHAVIOR',font=font('sans',24),fill=ivory)
d.line((56,289,1044,289),fill=line,width=1)
d.text((56,309),'M.S.  ·  UW–MADISON',font=font('mono',16),fill=muted)
d.text((1044,309),'SAN ANTONIO, TX',font=font('mono',16),fill=muted,anchor='ra')
# right visualization scaffold
for x in range(690,1047,24):
 for y in range(78,275,24):d.ellipse((x,y,x+2,y+2),fill='#573b56')
for y in [105,177,249]:d.line((681,y,1044,y),fill='#4e374e',width=1)
d.text((1037,65),'SIGNAL / 01',font=font('mono',13),fill=muted,anchor='ra')
d.text((1037,267),'PATTERNS IN HUMAN BEHAVIOR',font=font('mono',12),fill=muted,anchor='ra')
frames=[]
phrase='Understanding people through data.'
N=72
for i in range(N):
 f=base.copy();q=ImageDraw.Draw(f);t=i/N*2*math.pi
 # Kinetic bars and wave are intentionally abstract, not measured data.
 for j in range(43):
    x=687+j*8.2
    scale=0.23+0.77*math.sin(j/42*math.pi)**2
    a=(10+45*abs(math.sin(j*.39-t*1.8)))*scale
    q.rounded_rectangle((int(x),int(177-a),int(x+3),int(177+a)),radius=1,fill='#694461')
 for color,amp,phase,width in [(violet,39,1.8,2),(rose,55,0,3)]:
    pts=[]
    for x in range(687,1043,2):
      u=(x-687)/355
      y=177+amp*math.sin(u*math.pi)**.8*math.sin(u*math.pi*6+t+phase)
      pts.append((x,y))
    q.line(pts,fill=color,width=width,joint='curve')
 x=687+((i/N)*355);u=(x-687)/355;y=177+55*math.sin(u*math.pi)**.8*math.sin(u*math.pi*6+t)
 q.ellipse((x-7,y-7,x+7,y+7),outline=rose,width=1);q.ellipse((x-3,y-3,x+3,y+3),fill=ivory)
 # Start with full line for static previews; animate the typing on subsequent frames.
 n=len(phrase) if i<14 or i>=52 else max(0,min(len(phrase),round((i-14)/38*len(phrase))))
 txt=phrase[:n];ft=font('mono',18)
 q.text((56,252),txt,font=ft,fill=rose)
 if i%10<7:
   end=56+q.textlength(txt,font=ft)+4;q.rectangle((end,251,end+2,273),fill=rose)
 frames.append(f.quantize(colors=128,method=Image.Quantize.MEDIANCUT))
frames[0].save(ROOT/'assets/header.gif',save_all=True,append_images=frames[1:],duration=85,loop=0,optimize=True,disposal=1)
frames[0].convert('RGB').save(ROOT/'assets/header-static.png')
