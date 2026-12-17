#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, math, re, sys
from xml.etree import ElementTree as ET

P=Path(__file__).resolve().parent
EX=P/'exact'
W,H,N,FPS=1122,1402,24,24
INK="http://www.inkscape.org/namespaces/inkscape"
SVG="http://www.w3.org/2000/svg"
THEME="#0a0e11"
ROUND=2
def f(v):return f'{v:.{ROUND}f}'.rstrip('0').rstrip('.') or '0'
def pt(a):return f'{f(a[0])} {f(a[1])}'
def lerp(a,b,t):return a+(b-a)*t
def lerp2(a,b,t):return lerp(a[0],b[0],t),lerp(a[1],b[1],t)
def clamp(t):return max(0,min(1,t))
def sstep(t):t=clamp(t);return t*t*(3-2*t)
def ramp(t):t=clamp(t);return t*t*t*(t*(6*t-15)+10)
def delta(a,b):return ((a-b+180)%360)-180
def easekey(t,points):
 for (a,v),(b,w) in zip(points,points[1:]):
  if t<=b:return lerp(v,w,sstep((t-a)/(b-a)))
 return points[-1][1]
def rotate(p,ang):
 c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang))
 return c*p[0]-s*p[1],s*p[0]+c*p[1]
def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def mul(a,k):return a[0]*k,a[1]*k
def trans_rotate(p,ang,source):
 return f'translate({pt(p)}) rotate({f(ang)}) translate({pt(mul(source,-1))})'
def angle(a,b):return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))

RE_TOKEN=re.compile(r'[MmCcZz]|[-+]?(?:[0-9]*\.[0-9]+|[0-9]+\.?[0-9]*)(?:[eE][-+]?[0-9]+)?')
def commands(d):
 ts=RE_TOKEN.findall(d)
 out=[];p=(0.,0.);initial=p;i=0; mode=None
 while i<len(ts):
  k=ts[i]
  if k.isalpha():
   mode=k;i+=1
   if mode in 'Zz':p=initial;out.append(('Z',()));mode=None;continue
  n=2 if mode in 'Mm' else 6
  points=[(float(ts[j]),float(ts[j+1])) for j in range(i,i+n,2)];i+=n
  if mode.islower():points=[add(a,p) for a in points]
  p=points[-1]
  if mode in 'Mm':initial=p
  out.append((mode.upper(),points))
 return out
def svgcontour(d,fn):
 return ''.join(m+' '.join(pt(fn(a)) for a in c) for m,c in commands(d))
def contour_points(d):
 p=(0,0); result=[]
 for m,P in commands(d):
  if m=='M':p=P[0];result.append(p)
  elif m=='C':
   a,b,c=P
   speed=sum(math.dist(a,b) for a,b in [(p,a),(a,b),(b,c)])
   steps=max(1,math.ceil(speed/1.7))
   for i in range(1,steps+1):
    t=i/steps;u=1-t
    result.append(tuple(u**3*p[k]+3*u*u*t*a[k]+3*u*t*t*b[k]+t**3*c[k] for k in (0,1)))
   p=c
 return result
def get_frag(n):
 src=EX/'parts'/(n+'.svgfrag')
 a=src.read_text().strip()
 wrapper=re.match(r'<g[^>]+>',a).group(0)
 orig=tuple(map(float,re.search(r'translate\(([-.0-9]+) ([-.0-9]+)\)',wrapper).groups()))
 a=a[len(wrapper):a.rfind('</g>')]
 return a,orig
def frag(n):
 inner,orig=ART[n]
 return f'<g transform="translate({pt(orig)})">{inner}</g>'
def path(d,fill,st=None,width=6):
 return f'<path d="{d}" fill="{fill}"'+(f' stroke="{st}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"' if st else '')+'/>'
LAYERS=[
('ground','01 Ground shadow',''),('far-calf','02 Far leg','leg-rear'),('far-foot','03 Far sandal','sandal-rear'),
('near-calf','04 Near leg','leg-front'),('near-foot','05 Near sandal','sandal-front'),('wrap','06 Checked lungi','lungi'),
('far-arm','07 Far arm','arm-rear'),('far-hand','08 Far hand','hand-rear'),('far-sleeve','09 Far sleeve','sleeve-rear'),('head-layer','10 Head, hair and beard','head'),
('shirt','11 Shirt and collar','shirt'),('near-arm','12 Near arm','arm-front'),('near-hand','13 Near hand','hand-front'),('near-sleeve','14 Near sleeve','sleeve-front'),('gamcha','15 Woven gamcha','gamcha')]
ART={a:get_frag(a) for _,_,a in LAYERS if a}
SOURCE={side:{'phase':phase,'ankle':ankle,'hip':hip,'lengths':lengths,'joint':joint,'calfUp':calfUp,'shoe':shoe,'calf':calf,'color':color,'light':light} for (side,phase,ankle,hip,lengths,joint,calfUp,shoe,calf,color,light) in [
 ('near',0.,(621.,1302.),(487.,751.),(278.,309.),(526.,1150.),(503.,1112.),'sandal-front','leg-front','#ad652c','#cc823e'),
 ('far',.5,(190.,1247.),(430.,728.),(293.,307.),(246.,1132.),(286.,1081.),'sandal-rear','leg-rear','#935524','#a8632c')]}
ANGLES=[(0,-3),(.115,0),(.325,0),(.39,5.7),(.50,27),(.605,36.5),(.66,34.5),(.75,18),(.825,-5),(.89,-11),(1,-3)]
ROLL_ZERO=0.
STANCE=.605
SPEED=835.
SWING_LIFT=94.
# Points render the same shoes independent of phase, with original side-specific trace outline.
# The supporting point minimizes clearance to its own tracked floor line.
for side,d in SOURCE.items():
 inner,orig=ART[d['shoe']]
 outline=re.search(r'<path d="([^"]+)"',inner).group(1)
 xy=[add(p,orig) for p in contour_points(outline)]
 d['sole']=[sub(p,d['ankle']) for p in xy if p[1]>(1269 if side=='near' else 1242)]
 d['nativeAngle']=easekey(d['phase'],ANGLES)
 def support_local(a):
  return max(d['sole'],key=lambda q:rotate(q,a)[1])
 d['ground']=d['ankle'][1]+support_local(0)[1]
 # Flat-track origin chosen to keep the exact source transform on first contact.
 q=support_local(0)
 d['lead']=d['ankle'][0]-(rotate(q,ROLL_ZERO-d['nativeAngle'])[0]-q[0])+SPEED*d['phase']
 d['p0']=d['phase']

def roll(a,source):
 # The active point on a rotating outline can migrate under load. Roll by integrating
 # dhorizontal / dangle = height of the support envelope over signed roll angle.
 pts=source['sole']
 if not a:return 0.
 t=math.radians(a);n=40
 def height(q):
  c,s=math.cos(q),math.sin(q)
  return max(y*c+x*s for x,y in pts)
 return t/n*sum(height(t*(k+.5)/n) for k in range(n))
def animate_angle(p):
 for i,((a,v),(b,w)) in enumerate(zip(ANGLES,ANGLES[1:])):
  if p>b:continue
  x=(p-a)/(b-a)
  def tangent(i):
   if i==len(ANGLES)-1:i=0
   c,y=ANGLES[i];l,s=ANGLES[i-1] if i else (ANGLES[-2][0]-1,ANGLES[-2][1]);r,e=ANGLES[i+1]
   j=(y-s)/(c-l);k=(e-y)/(r-c)
   return 2*j*k/(j+k) if j*k>0 else 0
  return lerp(v,w,sstep(x))+(b-a)*x*(1-x)*((1-x)*tangent(i)-x*tangent(i+1))
def foot(p,d):
 theta=animate_angle(p)-d['nativeAngle']
 uz=(p-STANCE)/(1-STANCE)
 # Rise off the toe briskly. Give the heel a longer approach to reduce
 # the snap as the shin comes forward; both heights meet the floor at rest.
 u=clamp(uz)
 h=SWING_LIFT*16*u*u*(1-u)**2*(1+.92*(1-2*u))
 travel=sstep(u)+u*u*(1-u)**2*(.76+.74*(1-2*u))
 q=max(d['sole'],key=lambda q:rotate(q,theta)[1])
 s=rotate(q,theta)
 baseX=d['ankle'][0]-SPEED*(p-d['phase'])+SPEED*travel
 pose=(baseX+roll(theta,d),d['ground']-s[1]-h)
 return dict(p=p,ankle=pose,rotation=theta,support=add(pose,s),support_local=q,ground=d['ground'],lift=h,baseX=baseX,stance=p<=STANCE,contact=('swing' if p>STANCE else 'flat' if .10<=p<=.34 else 'heel' if p<.10 else 'toe'))

def knee(hip,ankle,L0,L1):
 u=sub(ankle,hip);real=math.hypot(*u);n=mul(u,1/real)
 d=min(L0+L1-.01,max(abs(L0-L1)+.01,real))
 along=(d*d+L0*L0-L1*L1)/(2*d)
 away=math.sqrt(max(0,L0*L0-along*along))
 return add(add(hip,mul(n,along)),mul((n[1],-n[0]),away))

def calf_transform(side,pose,bob):
 d=SOURCE[side]; s=d['ankle'];hip=d['hip'];h=add(hip,(0,bob))
 K=knee(h,pose['ankle'],*d['lengths'])
 K0=knee(hip,s,*d['lengths'])
 # The original trace silhouette is repeated exactly at t=0; later shins rotate with their knee.
 dr=delta(angle(K,pose['ankle']),angle(K0,s))
 return trans_rotate(pose['ankle'],dr,s), dr, K
def hem_complete(draw,warp,orig):
 # Complete the hem under both leg cutouts, including the short plaid shadow return.
 def q(x,y):return pt(add(warp(sub((x,y),orig)),orig))
 strip=path(f'M{q(309,1127)} C{q(370,1142)} {q(448,1143)} {q(542,1148)} Q{q(590,1140)} {q(627,1137)} L{q(627,1156)} C{q(563,1165)} {q(562,1162)} {q(528,1166)} C{q(498,1171)} {q(469,1171)} {q(453,1170)} C{q(437,1168)} {q(436,1152)} {q(389,1157)} Q{q(347,1162)} {q(309,1143)} Z','#040304')
 # Mask a few pixels of burnt sienna from the original traced calf split.
 return strip+draw.replace('#9C5A2A','#040304').replace('#2D1C0E','#040304')

def calf_join(side,pose,bob,cloth_poly,wearable=False):
 # A complete contour underneath the plaid, articulated to the same ankle as the rigid sandal.
 near=side=='near'
 d=SOURCE[side];A=d['ankle'];new=pose['ankle'];dr=pose['shin_rotation'];theta=pose['rotation']
 ink,orig=ART[d['calf']]
 if near:
  silhouette='M585 1316 C590 1283 557 1233 520 1168 C498 1127 462 1070 441 1027 C459 986 514 970 558 994 C582 1030 612 1112 621 1157 C630 1209 645 1266 678 1292 C673 1302 631 1327 585 1316Z'
  interior='M594 1316 C600 1283 561 1223 538 1181 C506 1122 493 1094 463 1030 C493 994 514 998 546 1000 C571 1035 602 1110 612 1164 C621 1211 638 1269 666 1288 C658 1300 636 1321 594 1316Z'
  highlight='M604 1177 C596 1147 577 1083 545 1002 C557 995 570 1041 586 1068 C606 1108 609 1139 616 1183 C610 1179 608 1178 604 1177Z'
  crease='M597 1161 C589 1140 572 1122 566 1107 C575 1098 595 1104 600 1119 C606 1130 611 1159 615 1178 C604 1175 598 1174 597 1161Z'
  if wearable:
   # These lower curves match the separate wearable-foot drawing in ankle-local space.
   silhouette='M583 1320 C584 1312 587 1300 585 1290 C581 1266 554 1230 520 1168 C498 1127 462 1070 441 1027 C459 986 514 970 558 994 C582 1030 612 1112 621 1157 C630 1209 641 1251 655 1274 C660 1287 670 1296 683 1310 C657 1327 614 1332 583 1320Z'
   interior='M592 1321 C592 1314 594 1304 593 1294 C591 1271 564 1230 538 1181 C506 1122 493 1094 463 1030 C493 994 514 998 546 1000 C571 1035 602 1110 612 1164 C621 1211 632 1254 651 1283 C659 1295 669 1304 678 1314 C649 1324 615 1326 592 1321Z'
  source_tilt=-20
  palettes=('#060402','#B16630')
 else:
  silhouette='M149 1249 C134 1225 151 1213 171 1196 C193 1179 221 1123 233 1099 C260 1044 281 1001 304 969 C340 946 397 975 391 1040 C362 1082 341 1096 307 1140 C284 1166 241 1206 244 1235 C230 1245 206 1256 181 1266 C170 1263 161 1256 149 1249Z'
  interior='M158 1249 C145 1229 160 1217 178 1202 C202 1183 227 1130 240 1105 C267 1051 292 1003 311 978 C340 956 386 974 379 1035 C351 1074 333 1094 295 1134 C274 1160 231 1203 235 1235 C218 1244 205 1253 181 1260 C169 1256 165 1253 158 1249Z'
  # Carry the actual source's #693c1e cel shadow into the hidden calf cap.
  highlight='M264 1125 C271 1088 279 1049 299 1023 C325 1007 359 1005 377 1012 C371 1043 343 1088 296 1138 C285 1132 273 1128 265 1121Z'
  crease=''
  source_tilt=30
  palettes=('#070402','#B26730')
 axis=rotate((0,-1),source_tilt)
 pL=min(cloth_poly,key=lambda p:p[0]);pR=max(cloth_poly,key=lambda p:p[0])
 def boundary(pt0,sideSign):
  dx,dy=pt0[0]-new[0]+sideSign*4,new[1]-pt0[1]+9
  return math.degrees(math.atan2(dx,dy)+sideSign*math.asin(min(1,43/math.hypot(dx,dy))))-source_tilt
 # The hidden shin points into the garment, never intersecting bare sky above the hem.
 start,end=boundary(pL,1),boundary(pR,-1)
 ang=min(max(dr,start),end)
 def warp(p):
  v=sub(p,A)
  t=v[0]*axis[0]+v[1]*axis[1]
  r=lerp(theta,ang,sstep((t-24)/106))
  return add(new,rotate(v,r))
 def w(d):return svgcontour(d,warp)
 clip=side+'-calf-paint'
 paths=re.findall(r'<path d="([^"]+)" fill="([^"]+)"',ink)
 tones=path(w(highlight),'#D68644' if near else '#693C1E')
 if crease:
  tones+=path(w(crease),'#804620')
  c=9*sstep(1-min(pose['p'],1-pose['p'])/.11)
  tones+=path(w(f'M483 1092 C527 1109 536 {1153+c} 563 {1159+c} C552 {1161+c} 541 {1167+c} 536 {1180+c} C526 {1161+c} 496 1110 483 1092Z'),'#331F10')
 for i,(v,col) in enumerate(paths):
  if i<3 or near and i in (5,7,8,9,12,18,19,20):continue
  tones+=path(svgcontour(v,lambda p:warp(add(p,orig))),col)
 # Underlap the traced foot, taking the original edge slightly inside its opaque sole top.
 outer=w(silhouette)
 skin=w(interior)
 pose['illustrated_shin_rotation']=ang
 return path(outer,palettes[0])+path(skin,palettes[1])+f'<defs><clipPath id="{clip}"><path d="{skin}"/></clipPath></defs><g clip-path="url(#{clip})">{tones}</g>'

def hem_metrics(a,b,t,refA,refB,bob):
 shin=lambda p,d: add(p['ankle'],rotate(sub(d['joint'],d['ankle']),p['shin_rotation']))
 ac=shin(a,SOURCE['near']);bc=shin(b,SOURCE['far'])
 aa=shin(refA,SOURCE['near']);bb=shin(refB,SOURCE['far'])
 gap=ac[0]-bc[0];base=aa[0]-bb[0]
 # Left and right support follow the two legs without any palette/pattern reset at the half-cycle.
 c=.5*(ac[0]+bc[0]);c0=.5*(aa[0]+bb[0])
 # Narrow tolerance: the detailed plaid reads as a garment, not a new drawing each frame.
 scl=max(.84,min(1.035,.84+.16*(gap/max(1,base))**2))
 shift=39*math.tanh((c-c0)/64)
 h=.058*(a['lift']+b['lift'])
 return shift,scl,h,bob

def lungi(m):
 sx,k,dy,bob=m
 inn,(x0,y0)=ART['lungi']
 # x remains strictly monotone for every scanline. The plaid and ink contour warp together.
 def warp(pt0):
  x,y=add(pt0,(x0,y0))
  w=sstep((y-700)/480)
  return sub((452+(x-452)*(1+w*(k-1))+sx*w,y+bob-dy*w),(x0,y0))
 primary=re.search(r' d="([^"]+)"',inn).group(1)
 clip=svgcontour(primary,warp)
 color=re.sub(r' d="([^"]+)"',lambda a:' d="'+svgcontour(a.group(1),warp)+'"',inn)
 globalclip=svgcontour(clip,lambda p:add(p,(x0,y0)))
 poly=contour_points(globalclip)
 draw=f'<g transform="translate({f(x0)} {f(y0)})"><defs><clipPath id="trim-wrap"><path d="{clip}"/></clipPath></defs><g clip-path="url(#trim-wrap)">{color}</g></g>'
 return hem_complete(draw,warp,(x0,y0)),globalclip,poly 

def clean_art(key,draw):
 # Old split boundaries captured small colour slivers from the adjacent piece.
 if key=='wrap':
  draw=re.sub(r'fill="#(?:5A351B|AB612C|AF642F|523019|8E4E23)"','fill="#040304"',draw)
 if key=='far-arm':
  draw=re.sub(r'<path d="[^"]+" fill="#(?:052223|02090A|01090A)"/>','',draw)
 if key=='far-hand':
  draw=re.sub(r'<path d="[^"]+" fill="#050C0A"/>','',draw)
 if key=='far-calf':
  draw=re.sub(r'<path d="[^"]+" fill="#(?:190E07|110804|2C180C)"/>','',draw)
 return draw

def shadow():
 return '<ellipse cx="462" cy="1374" rx="299" ry="12" fill="#0b1113" opacity=".16"/>'
def layer(i,label,draw,tr=None,hide=False):
 return f'<g id="{i}" inkscape:groupmode="layer" inkscape:label="{label}"'+(f' transform="{tr}"' if tr else '')+(' style="display:none"' if hide else '')+'>'+draw+'</g>'
def phase_label(a,b):
 def bkg(p):
  return 'contact' if p<.018 else 'weight acceptance' if p<.135 else 'midstance' if p<.34 else 'heel rise' if p<.52 else 'toe push' if p<=STANCE else 'swing lift' if p<.75 else 'swing passing' if p<.875 else 'prepare contact'
 return f'Near {bkg(a)}, far {bkg(b)}'
def carriage(q):
 # Two elastic compressions per cycle. A weaker one-stride component
 # offsets the two steps without moving the contact drawing.
 # Quicker transfer under load, longer roll back onto the next heel.
 q=q+.16*(1-math.cos(2*q))
 def wave(harmonic,phase):return math.sin(harmonic*q+phase)-math.sin(phase)
 def heave(offset):
  return 11.36*wave(2,.51-2*offset)+1.06*wave(4,.68-4*offset)+.91*wave(1,-.42-offset)
 bob=heave(0)
 spine=.36*wave(2,.97)+.32*wave(1,.17)
 # Carrier turn moves the collar; a small local counterturn balances the gaze.
 # Blend in delayed displacement, never a fraction of the absolute torso height.
 neck=.95*heave(.026)+.05*bob
 fore=.84*wave(2,1.57)+1.10*wave(1,.56)
 nod=1.08*wave(2,.10)+.15*wave(1,-.20)-1.37*spine
 return bob,spine,neck,fore,nod

def calc(t):
 # Two vertical body oscillations per stride; zero at source pose.
 q=math.tau*t
 bob=carriage(q)[0]
 near,far=foot(t%1,SOURCE['near']),foot((t+.5)%1,SOURCE['far'])
 nT,near['shin_rotation'],near['knee']=calf_transform('near',near,bob)
 fT,far['shin_rotation'],far['knee']=calf_transform('far',far,bob)
 return near,far,nT,fT,bob
BASE=calc(0)

PIVOTS={'near':((405.,341.),(347.,551.),(292.,713.)),
        'far':((550.,414.),(614.,585.),(690.,700.))}
def articulation(side,q,bob,spine,body):
    s1,c1=math.sin(q),1-math.cos(q)
    s2,c2=math.sin(2*q),1-math.cos(2*q)
    shoulder,elbow,wrist=PIVOTS[side]
    if side=='near':
        upper=-9.1*c1-4.7*s1+1.0*c2+1.0*s2
        fore=-30*c1-11.8*s1+.42*c2+2.1*s2
        depth=1-.037*c1
        loose=2.1*s1-.82*s2
    else:
        upper=13.4*c1+5.9*s1+.8*s2
        fore=21.2*c1+6.8*s1+3.9*c2+2.1*s2
        depth=1+.034*c1+.013*s2-.006*s1
        loose=-1.5*s1-.7*s2
    bend=fore-upper
    axis=sub(elbow,shoulder)
    u=mul(axis,1/math.hypot(*axis))
    reduction=1-depth
    joint=add(shoulder,mul(axis,depth))
    a,b,c=1-reduction*u[0]**2,-reduction*u[0]*u[1],1-reduction*u[1]**2
    compression=f'translate({pt(shoulder)}) matrix({a:.6f} {b:.6f} {b:.6f} {c:.6f} 0 0) translate({pt(mul(shoulder,-1))})'
    rigid=body+f' rotate({f(upper)} {pt(shoulder)})'
    sleeve=rigid+' '+compression if depth!=1 else rigid
    gap=sub(joint,elbow)
    hand=rigid+f' translate({pt(gap)}) rotate({f(bend)} {pt(elbow)}) rotate({f(loose)} {pt(wrist)})'
    screen=lambda p:trunk_point(add(shoulder,rotate(sub(p,shoulder),upper)),spine,bob)
    coords=[screen(joint),screen(add(joint,rotate(sub(wrist,elbow),bend)))]
    return rigid,sleeve,hand,upper,bend,loose,coords,(u,reduction,joint)

def arm_warp(side,depth,turn):
    shoulder,elbow,wrist=PIVOTS[side]
    axis,compression,joint=depth
    fore=sub(wrist,elbow)
    u=mul(fore,1/math.hypot(*fore))
    def warp(p):
        rel=sub(p,elbow)
        projection=rel[0]*u[0]+rel[1]*u[1]
        w=sstep((projection+55)/110)
        a=sub(p,shoulder)
        compressed=sub(p,mul(axis,compression*(a[0]*axis[0]+a[1]*axis[1])))
        bent=add(joint,rotate(rel,turn))
        return lerp2(compressed,bent,w)
    return warp

def elbow_art(n,inner,warp):
    source,p=ART[n]
    convert=re.sub(r' d="([^"]+)"',lambda m:' d="'+svgcontour(m.group(1),lambda a:sub(warp(add(a,p)),p))+'"',source)
    return inner.replace(source,convert,1)
def resting():
 def parked(side,x):
  d=SOURCE[side]
  a=foot(.26,d)
  a['support']=add(a['support'],(x-a['ankle'][0],0))
  a['ankle']=(x,a['ankle'][1])
  T,a['shin_rotation'],a['knee']=calf_transform(side,a,0.)
  return a,T
 near,nT=parked('near',371.)
 far,fT=parked('far',516.)
 return near,far,nT,fT,0.

def trunk_point(p,spine,bob):
 return add((458,692+bob),rotate(sub(p,(458,692)),spine))

ARM_TRACE_GATE='M321 482C363 482 407 482 449 482C449 570 449 660 449 738C378 738 307 738 230 738C230 686 230 646 230 611C261 604 282 590 296 571C308 542 313 513 321 482Z'
ARM_EXPOSED_GATE='M329 475C370 475 410 475 449 475C449 570 449 660 449 738C378 738 307 738 230 738C230 686 230 646 230 611C255 608 281 591 293 570C300 557 306 540 310.4 526C312 520.8 314.4 514.8 317.2 507.9C320 501.2 322.3 493.9 324.6 487C326 482 327 478 329 475Z'
def near_arm_art(draw,warp,exposed=False):
    trim=svgcontour(ARM_EXPOSED_GATE if exposed else ARM_TRACE_GATE,warp)
    ink=elbow_art('arm-front',draw,warp)
    ink=re.sub(r'#[ED](?:5A53B|7A336|FB146|DAE3A|A9937|1982F)', '#A9632D',ink).replace('#EDAE3A','#A9632D').replace('#DA9937','#A9632D')
    return f'<defs><clipPath id="trim-arm-towel"><path d="{trim}"/></clipPath></defs><g clip-path="url(#trim-arm-towel)">{ink}</g>'
def uncovered_arm(t,still=False):
    q=math.tau*t
    _,spine,_,_,_=carriage(q)
    bob=0. if still else calc(t)[4]
    body=f'translate(0 {f(bob)}) rotate({f(spine)} 458 692)'
    T,_,_,_,bend,_,_,depth=articulation('near',q,bob,spine,body)
    return near_arm_art(frag('arm-front'),arm_warp('near',depth,bend),True),T

def frame(t,i):
 near,far,nT,fT,bob=resting() if i==0 else calc(t)
 q=math.tau*t
 _,spine,neck,fore,nod=carriage(q)
 body=f'translate(0 {f(bob)}) rotate({f(spine)} 458 692)'
 Tn,Sn,Wn,cn,bn,wn,joints_n,depth_n=articulation('near',q,bob,spine,body)
 Tf,Sf,Wf,cf,bf,wf,joints_f,depth_f=articulation('far',q,bob,spine,body)
 pivot=trunk_point((453+fore,228+neck-bob),spine,bob)
 headBob=pivot[1]-228
 headX=pivot[0]-453
 headPitch=spine+nod
 towelPitch=.48*math.sin(q)-.27*math.sin(q*2)-.22*spine
 nS=trans_rotate(near['ankle'],near['rotation'],SOURCE['near']['ankle'])
 fS=trans_rotate(far['ankle'],far['rotation'],SOURCE['far']['ankle'])
 hm=(0,.78,0.,0.) if i==0 else hem_metrics(near,far,t,BASE[0],BASE[1],bob)
 transforms=[None,fT,fS,nT,nS,None,Tf,Wf,Sf,f'translate({f(headX)} {f(headBob)}) rotate({f(headPitch)} 453 228)',body,Tn,Wn,Sn,body+f' rotate({f(towelPitch)} 395 275)']
 exact=i==1
 if not exact:
  wrapArt,wrapClip,wrapPoly=lungi(hm)

 # Source occlusion leaves tiny limb cut edges. Its normally hidden inner/cap art keeps those connected during the turn.
 expand=1. if i==0 else sstep(abs(cn)/14)
 coat_alpha=sstep(math.hypot(cn,cf)/11)
 vals=[]
 for j,((key,name,art),tr) in enumerate(zip(LAYERS,transforms)):
  draw=frag(art) if art else shadow()
  if not exact:
   if key=='wrap':draw=wrapArt
   if key in ('far-hand','far-arm'):
    if key=='far-arm':draw=elbow_art('arm-rear',draw,arm_warp('far',depth_f,bf))
    draw=f'<g clip-path="url(#behind-wrap)"><g transform="{tr}">{draw}</g></g>';tr=None
   if key=='gamcha':
    # Two disconnected three-pixel trace freckles below the tassel are not garment detail.
    draw=re.sub(r'<path d="M(?:80,406|79,416)[^"]*" fill="#(?:020B0A|010A0C)"/>','',draw)
    # The contact key carries a golden selvedge inside the sleeve cut. Own it on the actual towel,
    # in the exact same reference pose, so it no longer disappears on either side of the loop seam.
    selvedge=path('M409 289C391 310 377 344 369 369C364 381 361 392 358 401C352 420 345 439 341 450C336 461 334 468 332 473Q325 497 315 519Q305 541 299 558L294 555Q307 517 314 491Q319 467 325 445Q332 417 342 396Q358 352 380 319Q390 300 402 290Z','#d99931')
    warm=path('M409 290C391 313 379 342 373 364Q365 385 359 401Q351 424 341 451L332 472Q324 496 314 519Q307 539 300 555L298 549Q304 535 309 516Q317 499 325 474Q330 460 335 445Q344 425 351 401C361 374 371 346 386 321Q396 303 409 290Z','#e3a437')
    shoulder_join=path('M343 417Q337 453 331 472Q324 500 311 526L306 527Q310 511 315 487Q323 455 331 437Z','#090d0e')
    draw=shoulder_join+selvedge+warm+draw
   if key=='shirt':
    tail='M417 228 Q384 239 365 270 Q345 302 346 353 Q340 403 340 451 Q338 515 354 552 Q350 616 337 706 Q363 697 399 689 Q416 682 444 692 Q502 710 553 715 Q587 716 597 706 Q587 668 581 633 Q574 588 578 543 L579 506 Q583 456 581 421 Q576 363 556 335 L536 304 L535 274 L505 254 L496 273Z'
    backing=path(tail,'#22676c',THEME,7)+path('M348 358 Q340 403 340 451 Q338 515 354 552 Q350 616 337 706 L371 694 Q371 660 390 615 L376 552 Q377 527 364 501 L367 439 L375 389 L400 327Z','#154f55')+path('M351 420L355 477L378 516L361 518 L388 575L377 585L398 602L367 624L372 593L354 550L347 498Z','#0e262a')
    rearChest=path('M542 321Q557 333 565 351Q581 382 581 435L569 465L545 450Z','#236568')
    dorsal=path('M401 274 Q370 283 355 321 Q338 357 330 414 L324 478 Q333 505 349 514 L387 469 L416 403 L431 335 Q421 295 401 274Z','#23666b',THEME,7)+path('M369 333Q348 367 343 423L337 472L350 473L375 439L381 371Z','#1a5054')
    draw='<defs><clipPath id="trim-shirt"><path d="M316 212H607V719H315Z"/></clipPath><clipPath id="rear-chest-static"><path d="M531 334H585V436L577 451H545Z"/></clipPath></defs>'+backing+dorsal+rearChest+'<g clip-path="url(#rear-chest-static)">'+frag('sleeve-rear')+'</g><g clip-path="url(#trim-shirt)">'+draw+'</g>'
   if key=='near-arm':
    draw=near_arm_art(draw,arm_warp('near',depth_n,bn))
   if key=='near-sleeve':
    # Remove the strip of the stationary plaid towel that was captured along the cut sleeve edge.
    trim='M397 289Q437 283 455 318L477 368L474 467L453 510L416 527L383 516L337 495L328 488L335 468L341 449L347 429L354 409L363 388L372 367L379 347L388 327Z'
    draw=f'<defs><clipPath id="trim-front-sleeve"><path d="{trim}"/></clipPath></defs><g clip-path="url(#trim-front-sleeve)">'+draw+'</g>'
   if key=='far-sleeve':
    backing=path('M551 413 Q575 418 581 450 L602 500 L585 522 L562 516Z','#246169',THEME,6)
    draw=backing+'<defs><clipPath id="trim-far-sleeve"><path d="M535 427H621V550H535Z"/></clipPath></defs><g clip-path="url(#trim-far-sleeve)">'+draw+'</g>' 
   if key in ('near-calf','far-calf'):
    side='near' if key=='near-calf' else 'far'
    pose=near if side=='near' else far
    draw=calf_join(side,pose,bob,wrapPoly);tr=None
    if i:
     crop=key+'-guard'
     draw=f'<defs><clipPath id="{crop}"><path d="M0 1065H1122V1402H0Z"/></clipPath></defs><g clip-path="url(#{crop})">{draw}</g>'
   if key=='near-sleeve' and expand>.002:
    draw=f'<g opacity="{f(expand)}">'+path('M386 306 Q415 292 438 320 Q453 343 454 378 Q445 426 430 474 L388 472 Q360 451 354 417 Q354 349 386 306Z','#216469',THEME,7)+'</g>'+draw
  else:tr=None
  if not exact:draw=clean_art(key,draw)
  vals.append(layer(key,name,draw,tr,hide=(j==0)))
 meta={'frame':i,'time_ms':round(1000*t,4),'phase':phase_label(near['p'],far['p']),'label':phase_label(near['p'],far['p']),'near':near,'far':far,'bob':bob,'spine_pitch':spine,'head_x':headX,'head_bob':headBob,'head_pitch':headPitch,'wrap_width_scale':hm[1],'wrap_shift':hm[0],'towel_pitch':towelPitch,'near_arm':{'shoulder':cn,'elbow':bn,'wrist':wn,'joint_positions':joints_n},'far_arm':{'shoulder':cf,'elbow':bf,'wrist':wf,'joint_positions':joints_f}}
 defs='' if exact else f'<defs><clipPath id="behind-wrap"><path clip-rule="evenodd" d="M-100 -100H1222V1502H-100Z {wrapClip}"/></clipPath></defs>'
 xml=f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="{SVG}" xmlns:inkscape="{INK}"><title>Kadamtala · Walk {i:02}</title>'+defs+'\n'+'\n'.join(vals)+'\n</svg>'
 if exact:xml=(P/'Walk_01.svg').read_text(encoding='utf-8')
 return xml,meta

if __name__=='__main__':
 M=[]
 for i in range(1,N+1):
  xml,meta=frame((i-1)/N,i)
  file=P.parent/'walk'/f'Walk_{i:02}.svg'
  file.parent.mkdir(exist_ok=True)
  file.write_text(xml,encoding='utf-8',newline='\n')
  meta.update(filename=file.name,source_sha256=hashlib.sha256(xml.encode()).hexdigest())
  M.append(meta)
 manifest={'frame_count':N,'fps':FPS,'size':[W,H],'cycle_seconds':N/FPS,'contact_lanes':{s:round(v['ground'],3) for s,v in SOURCE.items()},'floor':[round(SOURCE[s]['ground'],3) for s in ('near','far')],'motion_px_per_cycle':SPEED,'stance_fraction':STANCE,'frames':M}
 for n in ('motion.json',):(P.parent/n).write_text(json.dumps(manifest,indent=2)+'\n')
 print(f'Wrote {N} native SVG frames')
