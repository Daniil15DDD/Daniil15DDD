# Draws the animated status card of a project from its status.json.
# Usage: python card.py status.json status.svg     Needs: pip install fonttools brotli
import sys,os,json,html
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
P=json.load(open(sys.argv[1],encoding='utf-8'));OUT=sys.argv[2]
P['finished']=max(0,min(100,int(P['finished'])))
for k_,v_ in P['scores'].items():
    if not isinstance(v_,str) and not 0<=v_<=10:sys.exit(f'{k_} must be between 0 and 10')
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as iv
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F={w:iv(TTFont(HERE+'fonts/geist-latin.woff2'),{'wght':w}) for w in(400,500,600)};F['m']=TTFont(HERE+'fonts/dejavu-mono-bold.ttf')
def text(s,x,y,size,w=400,anchor='s',track=0):
    f=F[w];g=f.getGlyphSet();cm=f.getBestCmap();k=size/f['head'].unitsPerEm;adv=[g[cm.get(ord(c),'space')].width*k+track*size for c in s];tot=sum(adv);x-=tot*{'s':0,'m':.5,'e':1}[anchor];d=''
    for c,a in zip(s,adv):p=SVGPathPen(g,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'));g[cm.get(ord(c),'space')].draw(TransformPen(p,(k,0,0,-k,x,y)));d+=p.getCommands();x+=a
    return d,tot
t=lambda s,x,y,size,w=400,c='a',an='s',tr=0:f'<path class="{c}" d="{text(s,x,y,size,w,an,tr)[0]}"/>'
W,H=1200,520;O=[];defs={}
def use(ch,x,y,cls,st,sz=13.3):
    i=f'g{ord(ch)}_{int(sz)}'
    if i not in defs:defs[i]=f'<path id="{i}" d="{text(ch,0,0,sz,"m")[0]}"/>'
    return f'<use href="#{i}" x="{x:g}" y="{y:g}" class="{cls}" style="{st}"/>'
cx,cy=212,190;fin=P['finished']/100
for X,Y,a,on,off in json.load(open(HERE+'ring.json')):   # the dial, made of letters
    if a<=fin:O.append(use(on,X,Y,'on',f'--d:{a*1.5:.2f}s;--s:{a*5-5:.2f}s'))
    else:O.append(use(off,X,Y,'off',''))
# rolling number
n=str(P['finished']);Z=92 if len(n)<3 else 74;ws=[text(q,0,0,Z,600,'s',-.03)[1] for q in n];pw=text('%',0,0,40,500)[1];x=cx-(sum(ws)+pw+4)/2;by=cy+(22 if Z>80 else 16)
O.append(f'<clipPath id="k"><rect x="60" y="{by-78}" width="310" height="92"/></clipPath><g clip-path="url(#k)">')
for j,q in enumerate(n):
    dg=range(0,int(q)+1) if j==0 else range(0,int(q)+11);L=len(list(dg))
    O.append(f'<g class="roll" style="--y:{(L-1)*110}px;--e:{1.5+.2*j}s">'+''.join(t(str(v%10),x+ws[j]/2,by-(L-1-m)*110,Z,600,'w','m',tr=-.03) for m,v in enumerate(dg))+'</g>');x+=ws[j]
O.append('</g>'+t('%',x+4,by,40,500,'a')+t('finished',cx,cy+58,22,400,'a','m'))
# heading and bars
L=440;O.append(t(P['headline'],L,84,38,600,'w',tr=-.02)+t(P['note'],L,120,20,400,'a'))
ch='@';N=46;cw=9.4
for k,(name,v) in enumerate(P['scores'].items()):
    y=176+k*35;O.append(t(name,L,y,19,500,'w'))
    if isinstance(v,str):O.append(t(v,L+182,y,19,500,'k'));continue
    f=round(N*v/10);x0=L+182
    for i in range(N):
        o=i<f;O.append(use('@' if o and i<f-2 else 'L' if o else '.',x0+i*cw,y-1,'on' if o else 'off',f'--d:{.5+k*.12+i*.018:.2f}s;--s:{i*.05-5+k*.3:.2f}s' if o else '',15))
    O.append(t(f'{v}',x0+N*cw+44,y,19,600,'w','e')+t('/10',x0+N*cw+48,y,19,400,'a'))
# three lists
O.append('<path d="M60 366H1140" stroke="#262c36"/>');X=[60,440,800]
for (h_,its),x in zip(P['lists'].items(),X):
    O.append(t(h_,x,408,19,600,'w'))
    for i,s in enumerate(its):O.append(t(s,x,439+i*28,18.5,400,'a'))
if P.get('stamp'):O.append(t(P['stamp'],1140,84,17,400,'z','e'))
css='''.w{fill:#f0f3f8}.a{fill:#9aa4b2}.z{fill:#6f7a89}.k{fill:ACC}.off{fill:#39414d}.on{fill:ACC;animation:i .35s var(--d) both,s 5s var(--s) infinite}.roll{animation:r var(--e) cubic-bezier(.16,1,.3,1) both}
@keyframes i{from{opacity:.12}}@keyframes s{0%,82%,100%{fill:ACC}90%{fill:#fff}}@keyframes r{from{transform:translateY(var(--y))}}@media(prefers-reduced-motion:reduce){.on,.roll{animation:none}}'''.replace('ACC',P['colour'])
alt=html.escape(f"{P['name']}: {P['finished']}% finished. "+', '.join(f'{a}: {b}'+('' if isinstance(b,str) else ' out of 10') for a,b in P['scores'].items()))
s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{alt}"><title>{alt}</title><style>{css}</style><defs>{"".join(defs.values())}</defs><rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="26" fill="#0d1117" stroke="#262c36" stroke-width="1.5"/>{"".join(O)}</svg>'
open(OUT,'w',encoding='utf-8').write(s);print(len(s)//1024,'KB')
