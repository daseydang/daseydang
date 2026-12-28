"""Render a looping koi-themed calendar of real, visible GitHub contributions.
Live mode reads GitHub GraphQL using a repository-scoped GITHUB_TOKEN.
--pending is a labeled initial placeholder; --demo uses synthetic data for testing.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
import argparse,json,os,urllib.request,math,random
ROOT=Path(__file__).resolve().parents[1]
Q="""query Pond($login: String!, $from: DateTime!, $to: DateTime!) {
 user(login: $login) {
  contributionsCollection(from: $from, to: $to) {
   contributionCalendar { totalContributions weeks { contributionDays { date weekday contributionCount contributionLevel } } }
  }
 }
}"""
LEVELS={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
COLORS=['#284454','#477c87','#65a596','#a8c78e','#efc183']
def fetch(login):
    token=os.environ.get('GITHUB_TOKEN')
    if not token:raise RuntimeError('GITHUB_TOKEN not available; run through GitHub Actions.')
    now=datetime.now(timezone.utc); start=now-timedelta(days=364)
    payload=json.dumps({'query':Q,'variables':{'login':login,'from':start.isoformat(),'to':now.isoformat()}}).encode()
    req=urllib.request.Request('https://api.github.com/graphql',data=payload,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'GitHub-profile-koi-pond'})
    with urllib.request.urlopen(req,timeout=30) as response:result=json.load(response)
    if result.get('errors'):raise RuntimeError('GitHub GraphQL returned errors: '+str([x.get('message','unknown') for x in result['errors']]))
    cal=result['data']['user']['contributionsCollection']['contributionCalendar']
    days=[day for week in cal['weeks'] for day in week['contributionDays']]
    if not days:raise RuntimeError('No contribution days received')
    return days,cal['totalContributions']
def sample():
    rng=random.Random(11); today=date.today(); out=[]
    for j in range(365):
        n=rng.choice([0,0,0,0,0,1,2,4,7])
        dt=today-timedelta(days=364-j)
        out.append({'date':dt.isoformat(),'weekday':(dt.weekday()+1)%7,'contributionCount':n,'contributionLevel':list(LEVELS)[min(4,n)]})
    return out,sum(x['contributionCount'] for x in out)
def font(size,mono=False):
    path='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf' if mono else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    if Path(path).exists():return ImageFont.truetype(path,size)
    return ImageFont.truetype('DejaVuSans.ttf',size)
def draw_fish(d,x,y,phase,flip=False):
    # tiny pixel koi with recognizable head, rounded tail and coral patches
    s=-1 if flip else 1
    def p(a,b):return (round(x+s*a),round(y+b))
    def poly(points,fill):d.polygon([p(a,b) for a,b in points],fill=fill)
    shift=2*math.sin(phase)
    poly([(-14,0),(-24,-6+shift),(-24,-2+shift),(-21,0),(-24,4+shift),(-24,6+shift),(-14,2)],'#d6d8c9')
    poly([(-17,-2),(-11,-6),(3,-7),(12,-5),(16,-2),(16,3),(10,6),(-4,7),(-13,4)],'#f8e8d0')
    poly([(-12,-4),(-8,-5),(-5,3),(-11,4)],'#db7766')
    poly([(2,-7),(8,-5),(10,1),(5,4),(0,0)],'#db7766')
    poly([(-3,-5),(-7,-10),(-1,-8),(3,-5)],'#c6d9d8')
    d.rectangle((*p(12,-2),*p(12,-2)),fill='#243b47')
    d.point(p(12,2),fill='#243b47')
def render(days,total,out,pending=False,demo=False):
    W,H=1100,332
    base=Image.new('RGB',(W,H),'#142a38');d=ImageDraw.Draw(base)
    d.rounded_rectangle((1,1,W-2,H-2),18,fill='#142a38',outline='#628a99',width=2)
    d.rounded_rectangle((18,18,W-19,H-19),10,outline='#406274',width=1)
    d.text((38,28),'The contribution pond',font=font(30),fill='#eff3ea')
    if pending: message='Your public activity appears after the first GitHub Actions run.'
    elif demo:message='EXAMPLE DATA ONLY  /  animation preview'
    else:message=f'{total:,} visible contributions  ·  rolling 365 days'
    d.text((40,67),message,font=font(15,True),fill='#b8d1dc')
    origin_x=85; origin_y=118; stride=18; cell=13
    weekdays=[('Mon',1),('Wed',3),('Fri',5)]
    for label,row in weekdays:d.text((37,origin_y+row*stride-1),label,font=font(12,True),fill='#b8d1dc')
    if pending:
        for w in range(53):
            for j in range(7):
                x=origin_x+w*stride;y=origin_y+j*stride
                d.rounded_rectangle((x,y,x+cell,y+cell),3,fill=COLORS[0])
    else:
        # Weeks begin Sunday, including partial first/last weeks.
        dates=[date.fromisoformat(v['date']) for v in days]
        first=min(dates); start=first-timedelta(days=(first.weekday()+1)%7);month_columns={}
        for entry,day in zip(days,dates):
            week=(day-start).days//7; j=(day.weekday()+1)%7
            x=origin_x+week*stride;y=origin_y+j*stride
            level=LEVELS.get(entry.get('contributionLevel','NONE'),0)
            if entry['contributionCount']>0 and level==0:level=1
            d.rounded_rectangle((x,y,x+cell,y+cell),3,fill=COLORS[level])
            if day.day==1 or day==first:month_columns[week]=day.strftime('%b')
        for w,label in month_columns.items():d.text((origin_x+w*stride,96),label,font=font(12,True),fill='#b8d1dc')
    d.line((38,251,1060,251),fill='#406274')
    d.text((38,268),'Less',font=font(12),fill='#b8d1dc')
    for k,c in enumerate(COLORS):d.rounded_rectangle((73+k*17,267,85+k*17,279),3,fill=c)
    d.text((162,268),'More',font=font(12),fill='#b8d1dc')
    d.text((1060,293),'a little progress goes a long way',font=font(13,True),fill='#ffcaa1',anchor='ra')
    # Fish glides underneath the heatmap; the cells never change or misrepresent values.
    frames=[];N=64
    for i in range(N):
        f=base.copy();q=ImageDraw.Draw(f);t=2*math.pi*i/N
        x=555+300*math.sin(t);y=284+7*math.sin(t*2)
        flip=math.cos(t)<0
        for j in range(2):
            rr=5+j*6+i%8;xx=x+(14+j*15 if flip else -14-j*15)
            q.arc((xx-rr,y-rr*.5,xx+rr,y+rr*.5),40,310,fill='#5c8795',width=1)
        draw_fish(q,x,y,t*3,flip)
        frames.append(f)
    pal=frames[0].quantize(colors=112,dither=Image.Dither.NONE)
    fs=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
    fs[0].save(out,save_all=True,append_images=fs[1:],duration=90,loop=0,optimize=True,disposal=1)
def main():
    p=argparse.ArgumentParser();p.add_argument('--login',default='daseydang');p.add_argument('--output',type=Path,default=ROOT/'assets/activity.gif');g=p.add_mutually_exclusive_group();g.add_argument('--pending',action='store_true');g.add_argument('--demo',action='store_true');a=p.parse_args()
    days,total=([],0) if a.pending else sample() if a.demo else fetch(a.login)
    a.output.parent.mkdir(parents=True,exist_ok=True);render(days,total,a.output,a.pending,a.demo)
if __name__=='__main__':main()
