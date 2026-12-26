"""Generates the animated SVGs for the profile README. Run: python build.py"""
import random
from pathlib import Path
random.seed(7)
Path('assets').mkdir(exist_ok=True)
W,H,C=1200,360,24
BG,INK,AMBER,PINK,MINT,VIOLET,RED='#0d1117','#e8e6f5','#ffb454','#ff8fb8','#5eead4','#8b7cf6','#ff5d6c'
MONO="ui-monospace,'Cascadia Code',Consolas,Menlo,monospace"

# ---------- header: snake hunting bugs in the QA rain ----------
WAY=[(2,8),(10,8),(10,11),(18,11),(18,8),(27,8),(27,3),(34,3),(34,6),(41,6),(41,2),(46,2),
     (46,11),(38,11),(38,9),(31,9),(31,12),(14,12),(14,13),(2,13),(2,8)]
dist=[0]
for a,b in zip(WAY,WAY[1:]): dist.append(dist[-1]+abs(a[0]-b[0])+abs(a[1]-b[1]))
L=dist[-1]; SPEED=7.5; T=round(L/SPEED,2); STEP=T/L
def at(d):
    d%=L
    for i in range(len(WAY)-1):
        if dist[i]<=d<=dist[i+1]:
            (x0,y0),(x1,y1)=WAY[i],WAY[i+1]; f=(d-dist[i])/(dist[i+1]-dist[i])
            return x0+(x1-x0)*f,y0+(y1-y0)*f
BUGS=[9,22,35,47,58,74,91,107]; BASE=5; N=BASE+len(BUGS)
STILL=66  # head position in the static (reduced-motion) frame
css=[f"text{{font-family:{MONO}}}"]
css.append('@keyframes go{'+''.join(f'{d/L*100:.3f}%{{transform:translate({x*C}px,{y*C}px)}}' for d,(x,y) in zip(dist,WAY))+'}')
css.append(f'.s{{animation:go {T}s linear infinite}}')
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
# city lights
o.append(''.join(f'<rect x="{random.randrange(0,W,6)}" y="{random.randrange(326,354,6)}" width="3" height="3" fill="{random.choice([AMBER,PINK,AMBER])}" opacity="{random.uniform(.35,.9):.2f}"/>' for _ in range(70)))
# bugs -> checks
for i,b in enumerate(BUGS):
    x,y=at(b); p=b/L*100
    css.append(f'@keyframes b{i}{{0%,{p:.2f}%{{opacity:1}}{p+.3:.2f}%,97.5%{{opacity:0}}100%{{opacity:1}}}}@keyframes k{i}{{0%,{p+2:.2f}%{{opacity:0}}{p+5:.2f}%,96%{{opacity:1}}97.5%,100%{{opacity:0}}}}.b{i}{{animation:b{i} {T}s linear infinite}}.k{i}{{animation:k{i} {T}s linear infinite}}')
    eaten=b<=STILL
    o.append(f'<g transform="translate({x*C+2.9:.1f} {y*C+2:.1f})"><path class="b{i}" d="{BUG}" fill="{RED}" opacity="{0 if eaten else 1}"/><path class="k{i}" d="{OK}" fill="{MINT}" opacity="{1 if eaten else 0}"/></g>')
# snake (tail first so the head is on top)
def mix(a,b,f):
    a,b=[[int(h[i:i+2],16) for i in (1,3,5)] for h in (a,b)]
    return '#'+''.join(f'{round(p+(q-p)*f):02x}' for p,q in zip(a,b))
for k in reversed(range(N)):
    x,y=at(STILL-k*.92)
    seg=f'<g class="s" style="transform:translate({x*C:.1f}px,{y*C:.1f}px);animation-delay:-{T-k*.92*STEP:.3f}s">'
    size=22 if k==0 else 20-(k/N)*5; off=(C-size)/2
    seg+=f'<rect x="{off:.1f}" y="{off:.1f}" width="{size:.1f}" height="{size:.1f}" rx="5" fill="{mix(AMBER,PINK,k/(N-1))}"/>'
    if k==0: seg+=f'<rect x="6" y="7" width="5" height="6" fill="{BG}"/><rect x="14" y="7" width="5" height="6" fill="{BG}"/>'
    seg+='</g>'
    if k>=BASE:
        p=BUGS[k-BASE]/L*100
        css.append(f'@keyframes g{k}{{0%,{p:.2f}%{{opacity:0}}{p+1:.2f}%,97%{{opacity:1}}99%,100%{{opacity:0}}}}.g{k}{{animation:g{k} {T}s linear infinite}}')
        seg=f'<g class="g{k}" opacity="{1 if BUGS[k-BASE]<=STILL else 0}">{seg}</g>'
    o.append(seg)
# title
o.append(f'<text x="58" y="98" font-size="50" font-weight="700" fill="{INK}">Demid Skachkov</text>')
o.append(f'<text x="60" y="138" font-size="22" fill="{AMBER}">QA Engineer, Almaty</text>')
# counter
marks=[0]+[b/L*100 for b in BUGS]+[97.5]
still=sum(b<=STILL for b in BUGS)
for i in range(len(BUGS)+1):
    a,z=marks[i],marks[i+1]
    pre='' if a==0 else f'0%,{a-.01:.2f}%{{opacity:0}}'
    end=f'{z:.2f}%{{opacity:1}}{z+.01:.2f}%,100%{{opacity:0}}' if i else f'{z:.2f}%{{opacity:1}}{z+.01:.2f}%,97.5%{{opacity:0}}97.51%,100%{{opacity:1}}'
    css.append(f'@keyframes c{i}{{{pre}{a:.2f}%{{opacity:1}}{end}}}.c{i}{{animation:c{i} {T}s linear infinite}}')
    msg=f'bugs caught: {i}/{len(BUGS)}' + (', regression passed' if i==len(BUGS) else '')
    o.append(f'<text class="c{i}" x="60" y="172" font-size="17" fill="{MINT if i==len(BUGS) else "#a9a6c9"}" opacity="{int(i==still)}">{msg}</text>')
css.append('@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Demid Skachkov, QA Engineer. A pixel snake catches bugs in a rain of test statuses over night mountains.">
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
print(T,L,Path('assets/header.svg').stat().st_size)
