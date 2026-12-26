"""Generates the animated SVGs for the profile README. Run: python build.py"""
import random
from pathlib import Path
random.seed(7)
Path('assets').mkdir(exist_ok=True)
W,H,C=1200,360,24
BG,INK,AMBER,PINK,MINT,VIOLET,RED='#0d1117','#e8e6f5','#ffb454','#ff8fb8','#5eead4','#8b7cf6','#ff5d6c'
MONO="ui-monospace,'Cascadia Code',Consolas,Menlo,monospace"

# ---------- header: a cat hunting bugs in the QA rain ----------
GROUND=336; HEAD=38                      # HEAD: how far the nose is ahead of the cat's centre
RACKS=[(515,86,252),(700,90,206),(900,90,156),(1075,90,232)]   # x, width, top
top=[(x+w/2,y) for x,w,y in RACKS]
pos=[]; state=[]; flip=[]; caught=[]; now=0.0
def put(x,y): pos.append((now,x,y))
def pose(p):
    if not state or state[-1][1]!=p: state.append((now,p))
def walk(x,v,bugs=()):
    global now
    x0,y0=pos[-1][1:]; d=1 if x>x0 else -1; flip.append((now,d)); pose('walk')
    for bx in bugs: caught.append((now+abs(bx-d*HEAD-x0)/v,bx,y0-15))
    now+=abs(x-x0)/v; put(x,y0)
def jump(x,y,h=62,sec=.72,bug=None):
    global now
    x0,y0=pos[-1][1:]; t0=now; flip.append((now,1 if x>x0 else -1)); pose('jump')
    for k in range(1,11):
        f=k/10; now=t0+sec*f; put(x0+(x-x0)*f, y0+(y-y0)*f-4*h*f*(1-f))
    if bug: caught.append((t0+sec*bug,pos[-11+round(bug*10)][1]+HEAD,pos[-11+round(bug*10)][2]-48))
def rest(sec,p='sit'):
    global now
    pose(p); now+=sec; put(*pos[-1][1:])
put(100,GROUND); rest(1.0)
walk(425,200,[255]); jump(*top[0],bug=.6); rest(.12,'walk')
jump(*top[1]); caught.append((now,top[1][0]+HEAD,top[1][1]-15)); rest(.15,'walk')
jump(*top[2],bug=.5); rest(.55)
jump(*top[3],h=40); caught.append((now,top[3][0]+HEAD,top[3][1]-15)); rest(.2,'walk')
jump(1010,GROUND,h=46); walk(100,265,[900,660,400]); flip.append((now,1)); rest(2.6)
T=round(now,2); BUGS=sorted(caught); STILL=BUGS[3][0]+.05
pc=lambda t:t/T*100
def at(t):
    for (t0,x0,y0),(t1,x1,y1) in zip(pos,pos[1:]):
        if t0<=t<=t1 and t1>t0: f=(t-t0)/(t1-t0); return x0+(x1-x0)*f,y0+(y1-y0)*f
last=lambda seq,t:[v for u,v in seq if u<=t][-1]
css=[f"text{{font-family:{MONO}}}"]
css.append('@keyframes go{'+''.join(f'{pc(t):.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}' for t,x,y in pos)+'}')
css.append(f'.cat{{animation:go {T}s linear infinite}}')
def sprite(rows,s):
    return ''.join(f'M{x*s} {y*s}h{s}v{s}h-{s}z' for y,r in enumerate(rows) for x,c in enumerate(r) if c=='#')
BUG=sprite(['#.....#','.#...#.','.#####.','##.#.##','.#####.','#######','.#####.','#.....#'],2.6)
OK =sprite(['.......','......#','.....##','#...##.','##.##..','.###...','..#....'],2.6)
o=[]
# rain
TOK=['200','404','500','PASS','FAIL','null','TC-07','retry','assert','SELECT','429','timeout','undefined','QA','201','BLOCKED','UTF-8','diff']
css.append(f'@keyframes rain{{from{{transform:translateY(-340px)}}to{{transform:translateY({H+20}px)}}}}.r{{animation:rain linear infinite}}')
rain=[]
for i in range(46):
    s=''
    while len(s)<16: s+=random.choice(TOK)+' '
    s=s[:18].strip(); n=len(s); x=14+i*26
    col=random.choice([VIOLET,VIOLET,MINT,PINK]); dur=random.uniform(7,15); y0=random.randint(-250,200)
    t=''.join(f'<tspan x="{x}" dy="17" fill-opacity="{.16+.74*(k/n)**2:.2f}">{c}</tspan>' for k,c in enumerate(s) )
    rain.append(f'<g style="transform:translateY({y0}px);animation-duration:{dur:.1f}s;animation-delay:-{random.uniform(0,15):.1f}s" class="r"><text y="0" fill="{col}" font-size="14" text-anchor="middle">{t}</text></g>')
o.append('<g mask="url(#m)">'+''.join(rain)+'</g>')
# stepped mountains
def ridge(pts,step,col):
    d=f'M0 {H}'; xs=range(0,W+step,step)
    for x in xs:
        for (xa,ya),(xb,yb) in zip(pts,pts[1:]):
            if xa<=x<=xb: y=ya+(yb-ya)*(x-xa)/(xb-xa); break
        d+=f'V{round(y/6)*6}H{min(x+step,W)}'
    return f'<path d="{d}V{H}z" fill="{col}"/>'
o.append(ridge([(0,290),(150,235),(260,275),(420,195),(560,262),(700,180),(820,240),(960,165),(1080,235),(1200,205),(1300,205)],12,'#171a33'))
o.append(ridge([(0,322),(200,290),(380,318),(600,284),(800,316),(1010,280),(1200,312),(1300,312)],12,'#1f2145'))
# city lights and the ground
o.append(''.join(f'<rect x="{random.randrange(0,W,6)}" y="{random.randrange(306,334,6)}" width="3" height="3" fill="{random.choice([AMBER,PINK,AMBER])}" opacity="{random.uniform(.3,.8):.2f}"/>' for _ in range(64)))
o.append(f'<rect y="{GROUND}" width="{W}" height="{H-GROUND}" fill="#0f1126"/><rect y="{GROUND}" width="{W}" height="3" fill="#34376a"/>')
# server racks
css.append('@keyframes led{0%,60%{opacity:1}61%,100%{opacity:.2}}.d{animation:led step-end infinite}')
for x,w,y in RACKS:
    o.append(f'<path d="M{x} {y}h{w}V{GROUND}h-{w}z" fill="#262a54"/><path d="M{x-4} {y}h{w+8}v6h-{w+8}z" fill="#4a4f8c"/>')
    for r in range(y+14,GROUND-12,18):
        o.append(f'<rect x="{x+8}" y="{r}" width="{w-16}" height="12" fill="#181b3a"/><rect x="{x+34}" y="{r+5}" width="{w-50}" height="2" fill="#34376a"/>')
        for q in range(2):
            o.append(f'<rect class="d" style="animation-duration:{random.uniform(.7,2.6):.2f}s;animation-delay:-{random.uniform(0,3):.2f}s" x="{x+13+q*8}" y="{r+4}" width="4" height="4" fill="{random.choice([MINT,MINT,AMBER])}"/>')
# bugs -> checks
for i,(t,x,y) in enumerate(BUGS):
    p=pc(t); done=t<=STILL
    css.append(f'@keyframes b{i}{{0%,{p:.2f}%{{opacity:1}}{p+.2:.2f}%,98%{{opacity:0}}100%{{opacity:1}}}}@keyframes k{i}{{0%,{p:.2f}%{{opacity:0;transform:none}}{p+1.2:.2f}%{{opacity:1;transform:translateY(-26px)}}97%{{opacity:1;transform:translateY(-26px)}}98%,100%{{opacity:0;transform:translateY(-26px)}}}}.b{i}{{animation:b{i} {T}s linear infinite}}.k{i}{{animation:k{i} {T}s linear infinite}}')
    o.append(f'<g transform="translate({x-10:.1f} {y-6:.1f})"><path class="b{i}" d="{BUG}" fill="{RED}" opacity="{int(not done)}"/><path class="k{i}" d="{OK}" fill="{MINT}" opacity="{int(done)}"/></g>')
# the cat: one letter = one pixel
FUR={'G':'#b7b2d0','D':'#6f6994','W':'#f4f1ff','E':AMBER,'P':PINK,'K':'#1a1730'}
BODY=[".............G......G.",".............GG....GG.",".............GPGGGGPG.",".G...........GGGDGDGG.",
      "GG...........GGEKGGEK.","G............GGEKGGEK.","GG.GGGGGGGGGGGGGGGWPW.",".GGGDGGDGGDGGGGGGGWWW.",
      "..GGDGGDGGDGGGGGG.....","...GDGGDGGDGGWWG......","...GGGGGGGGGGWWG......","...GGWWWWWWWGGGG......"]
WALK=[BODY+["...GG.GG....GG.GG.....","..GG...GG..GG...GG....","..WW...WW..WW...WW...."],
      BODY+["....GGGG.....GGGG.....","....GG.G.....G.GG.....","....WW.W.....W.WW....."]]
JUMP=["..............G......G","..............GG....GG","..............GPGGGGPG","GG............GGGDGDGG",
      ".GG...........GGEKGGEK","..GG..........GGEKGGEK","...GGGGGGGGGGGGGGGGWPW","....GDGGDGGDGGGGGGGWWW",
      "....GDGGDGGDGGGGGGGGGG.","...GGDGGDGGDGGWWGG.GGWW","..GGGGGGWWWWWWGG.......",".GGGGG.................",
      "WWGG..................."]
SIT0=["...G.......G.....","...GG.....GG.....","...GPG...GPG.....","...GGGDGDGGG.....","...GGGGDGGGG....."]; EYES=["...GEKGGGEKG....."]*2
SIT1=["...GGGWPWGGG.....","....GWWWWWG......",".....GGGGG.......","....GGWWWGG......","...GDGWWWGDG.....","...GGGWWWGGG.....","..GDGGWWWGGDG...."]
TAIL=[["..GGGGGWGGGGG....","..GGGGG.GGGGG.GG.","..GWWWG.GWWWGGGG."],["..GGGGGWGGGGG.GG.","..GGGGG.GGGGGGG..","..GWWWG.GWWWGG..."]]
def pix(rows,s=4.6):
    w,h=max(map(len,rows))*s,len(rows)*s; out=''
    for col,fill in FUR.items():
        d=''.join(f'M{x*s-w/2:.1f} {y*s-h:.1f}h{s}v{s}h-{s}z' for y,r in enumerate(rows) for x,c in enumerate(r) if c==col)
        if d: out+=f'<path d="{d}" fill="{fill}" shape-rendering="crispEdges"/>'
    return out
def steps(name,seq,fmt):
    css.append(f'@keyframes {name}{{'+''.join(f'{pc(t):.2f}%{{{fmt(v)}}}' for t,v in seq)+f'100%{{{fmt(seq[-1][1])}}}}}.{name}{{animation:{name} {T}s step-end infinite}}')
steps('flip',flip if flip[0][0]==0 else [(0,1)]+flip,lambda v:f'transform:scaleX({v})')
for p in ('walk','jump','sit'): steps(p,state,lambda v,p=p:f'opacity:{int(v==p)}')
css.append('@keyframes f0{0%{opacity:1}50%,100%{opacity:0}}@keyframes f1{0%{opacity:0}50%,100%{opacity:1}}')
def flick(a,b,sec): return f'<g style="animation:f0 {sec}s step-end infinite">{a}</g><g opacity="0" style="animation:f1 {sec}s step-end infinite">{b}</g>'
css.append('@keyframes wink{0%{opacity:0}92%,100%{opacity:1}}.wink{animation:wink 2.3s step-end infinite}')
sit=flick(pix(SIT0+EYES+SIT1+TAIL[0]),pix(SIT0+EYES+SIT1+TAIL[1]),.8)+'<g class="wink" opacity="0">'+pix(['.'*17]*5+['....GG...GG......','....KK...KK......']+['.'*17]*10)+'</g>'
sx,sy=at(STILL); now_pose=last(state,STILL)
o.append(f'<g class="cat" style="transform:translate({sx:.1f}px,{sy:.1f}px)"><g class="flip" style="transform:scaleX({last([(0,1)]+flip,STILL)})">'
  f'<g class="walk" opacity="{int(now_pose=="walk")}">{flick(pix(WALK[0]),pix(WALK[1]),.3)}</g><g class="jump" opacity="{int(now_pose=="jump")}">{pix(JUMP)}</g><g class="sit" opacity="{int(now_pose=="sit")}">{sit}</g></g></g>')
# title
o.append(f'<text x="58" y="98" font-size="50" font-weight="700" fill="{INK}">Demid Skachkov</text>')
o.append(f'<text x="60" y="138" font-size="22" fill="{AMBER}">QA Engineer, Almaty</text>')
# counter
marks=[0]+[pc(t) for t,_,_ in BUGS]+[97.5]
still=sum(t<=STILL for t,_,_ in BUGS)
for i in range(len(BUGS)+1):
    a,z=marks[i],marks[i+1]
    pre='' if a==0 else f'0%,{a-.01:.2f}%{{opacity:0}}'
    end=f'{z:.2f}%{{opacity:1}}{z+.01:.2f}%,100%{{opacity:0}}' if i else f'{z:.2f}%{{opacity:1}}{z+.01:.2f}%,97.5%{{opacity:0}}97.51%,100%{{opacity:1}}'
    css.append(f'@keyframes c{i}{{{pre}{a:.2f}%{{opacity:1}}{end}}}.c{i}{{animation:c{i} {T}s linear infinite}}')
    msg=f'bugs caught: {i}/{len(BUGS)}' + (', regression passed' if i==len(BUGS) else '')
    o.append(f'<text class="c{i}" x="60" y="172" font-size="17" fill="{MINT if i==len(BUGS) else "#a9a6c9"}" opacity="{int(i==still)}">{msg}</text>')
css.append('@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Demid Skachkov, QA Engineer. A pixel cat jumps over server racks and catches bugs in a rain of test statuses.">
<style>{"".join(css)}</style>
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#1b1740"/></linearGradient>
<radialGradient id="q" cx=".5" cy=".5" r=".5"><stop offset=".55" stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="#fff"/><ellipse cx="290" cy="112" rx="400" ry="125" fill="url(#q)"/></mask></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#sky)"/>{"".join(o)}</g></svg>'''
Path('assets/header.svg').write_text(svg,encoding='utf-8')

# ---------- terminal: how I work, as a test run ----------
ROWS=[('test_reads_requirements_first','PASSED',MINT),('test_reproduces_before_reporting','PASSED',MINT),
      ('test_checks_ui_api_db_and_logs','PASSED',MINT),('test_retests_the_neighbours_too','PASSED',MINT),
      ('test_writes_automation_every_day','XFAIL (still learning)',AMBER)]
D=12; css=[f"text{{font-family:{MONO};font-size:18px}}"]; body=[]
def show(i,sec):
    p=sec/D*100
    css.append(f'@keyframes l{i}{{0%,{p:.1f}%{{opacity:0}}{p+.1:.1f}%,97%{{opacity:1}}100%{{opacity:0}}}}.l{i}{{animation:l{i} {D}s linear infinite}}')
y=78
body.append(f'<text x="32" y="{y}" fill="{INK}"><tspan fill="{PINK}">$</tspan> pytest demid/ -v</text>')
for i,(n,r,c) in enumerate(ROWS):
    y+=30; show(i,1+i*.9)
    body.append(f'<g class="l{i}"><text x="32" y="{y}" fill="#a9a6c9">demid/how_i_work.py::<tspan fill="{INK}">{n}</tspan></text><text x="1168" y="{y}" text-anchor="end" fill="{c}">{r}</text></g>')
y+=42; show(9,1+len(ROWS)*.9)
body.append(f'<text class="l9" x="32" y="{y}" fill="{MINT}">4 passed, 1 xfailed</text>')
css.append('@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
h=y+30
Path('assets/how-i-work.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" role="img" aria-label="Test run about how I work: reads requirements first, reproduces before reporting, checks UI, API, DB and logs, retests neighbouring scenarios: passed. Writes automation every day: expected fail, still learning.">
<style>{"".join(css)}</style><rect x=".5" y=".5" width="1199" height="{h-1}" rx="14" fill="#12142a" stroke="#2b2d55"/>
<circle cx="34" cy="28" r="6" fill="{RED}"/><circle cx="54" cy="28" r="6" fill="{AMBER}"/><circle cx="74" cy="28" r="6" fill="{MINT}"/>{"".join(body)}</svg>''',encoding='utf-8')
print(T,len(BUGS),Path('assets/header.svg').stat().st_size)
