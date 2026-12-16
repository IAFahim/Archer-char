"""Pose and swap installer. Preserves local ink and installs all body groups at a single transform per part."""
from pathlib import Path
from xml.etree import ElementTree as ET
from rig import SVG,INK,frame,P,LAYERS,PIVOTS
from copy import deepcopy
import json,sys,math,re
ET.register_namespace('',SVG);ET.register_namespace('inkscape',INK)
S='{'+SVG+'}';I='{'+INK+'}'
ROOT=P.parent
BOX={'width':'1122','height':'1418','viewBox':'0 -16 1122 1418'}
def master():
 return ET.fromstring(frame(0,0)[0])
def get_layers(svg):
 return {g.get('id'):g for g in svg.findall(S+'g')}
def plain(g):
 a=deepcopy(g);tr=a.attrib.pop('transform',None)
 if a.get('id') in ('near-foot','far-foot') and tr:
  child=ET.Element(S+'g',{'transform':tr});child.extend(list(a));a[:]=[child]
 if a.get('id') in ('far-arm','far-hand'):
  child=a.find(S+'g')
  inner=child.find(S+'g')
  a.remove(child)
  a.extend(list(inner))
 if a.get('id')=='ground':a.attrib.pop('style',None)
 return a
def save(asset,path):
 ET.ElementTree(asset).write(path,encoding='utf-8',xml_declaration=True)
def root(title):
 a=ET.Element(S+'svg',BOX.copy())
 ET.SubElement(a,S+'title').text='Kadamtala · '+title
 return a
def parts():
 bind=master()
 for g in get_layers(bind).values():
  a=root(g.get(I+'label'));a.append(plain(g));save(a,ROOT/'parts'/(g.get('id')+'.svg'))
 defs=bind.find(S+'defs')
 a=root('Lungi hold-out');a.append(defs);save(a,P/'holdout.svg')
def readparts():
 return {k:get_layers(ET.parse(ROOT/'parts'/(k+'.svg')).getroot())[k] for k,_,_ in LAYERS}
def readslot(name):
 return get_layers(ET.parse(ROOT/'swaps'/(name+'.svg')).getroot())
def Rt(deg,p):
 a=math.radians(deg);c=math.cos(a);s=math.sin(a)
 return (c,s,-s,c,p[0]-p[0]*c+p[1]*s,p[1]-p[0]*s-p[1]*c)
def chain(m,n):
 a,b,c,d,e,f=m;g,h,i,j,k,l=n
 return a*g+c*h,b*g+d*h,a*i+c*j,b*i+d*j,a*k+c*l+e,b*k+d*l+f
def point(m,p):
 a,b,c,d,e,f=m;x,y=p
 return [round(a*x+c*y+e,3),round(b*x+d*y+f,3)]
def matrix(m):
 return 'matrix('+' '.join(f'{n:.8f}'.rstrip('0').rstrip('.') for n in m)+')'
def dress(face='base',arm='base',lean=0,look=0,far=23,near=-12,towel=0,title='Rest',parts=None):
 ink=deepcopy(parts if parts else readparts());spec=json.loads((ROOT/'swaps'/'swaps.json').read_text())
 if face!='base':
  if face not in spec or not face.startswith('head-'):raise ValueError(face)
  ink.update(readslot(face))
 if arm!='base':
  if arm not in spec or not arm.startswith('arm-'):raise ValueError(arm)
  ink.update(readslot(arm));near=spec[arm]['shoulderAngle']
 carrier=chain(Rt(.1,(463,688)),(1,0,0,1,0,-22))
 body=chain(carrier,Rt(lean,(461,689)))
 transforms={}
 for key in ink:
  if key in ('wrap','near-calf','near-foot','far-calf','far-foot','ground'):m=carrier
  elif key=='head-layer':m=chain(body,Rt(look,(453,228)))
  elif key=='shirt':m=body
  elif key=='gamcha':m=chain(body,Rt(towel,(395,275)))
  elif key.startswith('near-'):m=chain(body,Rt(near,PIVOTS['near'][0]))
  else:m=chain(body,Rt(far,PIVOTS['far'][0]))
  transforms[key]=m
 rootnode=root(title)
 hold=ET.parse(P/'holdout.svg').getroot().find(S+'defs')
 hold.find(S+'clipPath').find(S+'path').set('transform',matrix(carrier))
 rootnode.append(hold)
 for key,label,_ in LAYERS:
  g=ink[key]
  g.set(I+'groupmode','layer');g.set(I+'label',label)
  if key=='ground':g.set('style','display:none')
  if key=='shirt':g.insert(0,ET.Element(S+'path',{'d':'M332 692L382 671L395 702Q361 715 333 714Z','fill':'#030607'}))
  if key in ('far-arm','far-hand'):
   layer=ET.SubElement(rootnode,S+'g',g.attrib.copy())
   clip=ET.SubElement(layer,S+'g',{'clip-path':'url(#behind-wrap)'})
   g.attrib.clear()
   clip.append(g)
  else:rootnode.append(g)
  g.set('transform',matrix(transforms[key]))
 positions={}
 for side in ('near','far'):
  joints=PIVOTS[side]
  if side=='near' and arm!='base':joints=(joints[0],spec[arm]['elbow'],spec[arm]['wrist'])
  positions[side]={j:point(transforms[side+'-arm'],p) for j,p in zip(('shoulder','elbow','wrist'),joints)}
 positions['head']=point(body,(453,228));positions['gamcha']=point(body,(395,275))
 poses=frame_foot()
 for side in ('near','far'):
  positions[side]['ankle']=point(carrier,poses[side]['ankle'])
  positions[side]['knee']=point(carrier,poses[side]['knee'])
 return rootnode,dict(matrices=transforms,pivots=positions)
def frame_foot():
 from rig import resting
 a,b=resting()[:2]
 return {'near':a,'far':b}
DESIGNS=[
 ('01-rest',dict(title='At ease')),
 ('02-listen',dict(title='Listen',face='head-blink',lean=1,look=3,near=-16,far=18,towel=.45)),
 ('03-explain',dict(title='Explain',face='head-speak',arm='arm-open',lean=1.6,look=-2,far=21,towel=-.5)),
 ('04-warn',dict(title='Warning',face='head-alert',arm='arm-stop',lean=-2.3,look=1.3,far=26,towel=.55)),
 ('05-indicate',dict(title='This way',face='head-smile',arm='arm-point',lean=1.5,look=-1.7,far=29,towel=.5)),
 ('06-brace',dict(title='Braced',face='head-frown',arm='arm-fist',lean=2.9,look=4.2,far=18,towel=1.1))]
def writeposes():
 data={}
 for slug,args in DESIGNS:
  a,b=dress(**args)
  save(a,ROOT/'poses'/(slug+'.svg'))
  data[slug]=dict(settings=args,**b)
 (ROOT/'poses'/'pivots.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':
 if len(sys.argv)==1:parts();writeposes()
 elif len(sys.argv)==4:
  face,arm,dest=sys.argv[1:];a,b=dress(face,arm,title='Custom combination')
  if Path(dest).exists():raise FileExistsError(dest)
  save(a,Path(dest))
 else:sys.exit('Usage: python3 source/pose.py [head-alert arm-point output.svg]')
