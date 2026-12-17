"""Authoring build: native profile slots, live SVG atlas, and draw-order-neutral swaps."""
from pathlib import Path
from copy import deepcopy
from xml.etree import ElementTree as ET
import argparse, gzip, base64, re, json
from look import apply as apply_native_look
from rig import ART, LAYERS, SOURCE, SVG, INK, path, svgcontour, lungi, frame, P, calf_join, calc, hem_metrics, BASE, resting, uncovered_arm

S='{'+SVG+'}';X='{'+INK+'}'
ET.register_namespace('',SVG)
ET.register_namespace('inkscape',INK)
ROOT=P.parent
SLOTS=ROOT/'wardrobe'
OUT=ROOT/'studio'
DEFAULTS={'shirt':'original','wrap':'original','gamcha':'original','shoes':'original'}
ART_ORDER=('ground','far-calf','far-foot','near-calf','near-foot','wrap','far-arm','far-hand','far-sleeve','head-layer','shirt','near-arm','near-hand','near-sleeve','gamcha')
FOOT={
 'near':{
  'shape':'M583 1320C584 1312 587 1300 585 1290 C601 1296 614 1297 632 1289 C643 1285 649 1278 655 1274 C660 1287 670 1296 683 1310C700 1324 714 1325 733 1325C741 1325 748 1327 754 1326C767 1324 781 1325 785 1334C791 1347 782 1359 770 1365C752 1375 719 1379 684 1378C659 1380 618 1375 599 1372C583 1369 579 1352 583 1320Z',
  'skin':'M592 1321C592 1314 594 1304 593 1294 C593 1292 592.5 1290 592.4 1288 C606 1291 617 1292 633 1287 C641 1284 644 1281 647.7 1278 C648.8 1279.8 650 1281.2 651 1283 C659 1295 669 1304 678 1314 C694 1328 713 1331 733 1331 C744 1331 749 1333 755 1332 C766 1330 777 1332 780 1337 C785 1346 777 1357 767 1361 C741 1371 714 1373 685 1372 C657 1376 621 1369 601 1367 C590 1364 588 1352 592 1321Z',
  'shade':'M587 1327C597 1348 611 1357 637 1357C672 1360 702 1353 718 1355C738 1359 769 1353 785 1340C786 1353 778 1360 768 1365C747 1376 717 1376 684 1376C661 1377 633 1376 607 1371C590 1369 583 1362 587 1327Z',
  'toe':'M730 1328Q747 1337 748 1347M747 1328Q764 1337 766 1345M764 1328Q778 1333 780 1339',
  'windows':['M581 1280C602 1270 649 1270 672 1286C672 1290 675 1299 678 1303C660 1317 646 1336 630 1350C616 1356 597 1353 588 1350C581 1344 579 1311 581 1280Z','M667 1353Q686 1316 694 1321Q706 1329 711 1354Q694 1359 667 1353Z','M704 1310C731 1310 754 1319 777 1316C789 1316 792 1334 787 1345C778 1358 738 1362 720 1359C719 1342 711 1321 704 1310Z'],
  'strap':'M638 1364 C647 1341 662 1319 682 1303 C692 1305 704 1311 712 1323 C722 1337 729 1352 738 1367 Q725 1371 708 1368 C705 1350 698 1335 690 1327 C680 1336 673 1351 665 1366 Q652 1370 638 1364Z',
  'ankleOpen':'M655 1274C660 1287 670 1296 683 1310C700 1324 714 1325 733 1325C741 1325 748 1327 754 1326C767 1324 781 1325 785 1334C791 1347 782 1359 770 1365C752 1375 719 1379 684 1378C659 1380 618 1375 599 1372C583 1369 579 1352 583 1320 C584 1312 586 1301 585 1290',
  'stitched':'M647 1359 C655 1339 668 1322 683 1310 M713 1362 C711 1351 705 1337 700 1328'
 },
 'far':{
  'shape':'M153 1236C150 1241 148 1246 149 1251C149 1257 150 1262 155 1268C173 1284 194 1297 215 1310C235 1327 257 1337 282 1340C299 1338 312 1331 311 1318C311 1306 299 1300 286 1296C274 1291 263 1285 259 1270C256 1258 250 1244 241 1231C221 1228 204 1230 187 1244C178 1250 170 1247 153 1236Z',
  'shade':'M150 1252C155 1266 174 1277 192 1290C218 1302 243 1317 270 1322C288 1327 302 1325 310 1319C309 1331 294 1337 282 1337C257 1337 235 1327 215 1310C194 1297 173 1284 155 1268C150 1262 149 1257 150 1252Z',
  'toe':'M268 1296Q278 1302 281 1311M281 1297Q292 1303 294 1313M293 1302Q303 1306 306 1314',
  'windows':['M134 1234C142 1218 205 1217 245 1229L249 1240Q230 1246 215 1251Q197 1260 194 1270Q174 1268 158 1256Q145 1247 134 1246Z','M215 1277Q232 1269 241 1267Q246 1283 246 1309Q229 1304 215 1277Z','M249 1255Q260 1276 272 1286Q290 1294 308 1306L309 1315Q295 1325 262 1325Q263 1301 249 1255Z'],
  'strap':'M179 1297 C199 1278 221 1260 245 1249 C258 1257 264 1284 267 1303 C268 1316 271 1327 274 1336 Q261 1339 246 1333 C247 1313 245 1297 240 1281 C227 1290 217 1306 207 1315 Q190 1309 179 1297Z',
  'ankleOpen':'M241 1231C250 1244 256 1258 259 1270C263 1285 274 1291 286 1296C299 1300 311 1306 311 1318C312 1331 299 1338 282 1340C257 1337 235 1327 215 1310C194 1297 173 1284 155 1268C150 1262 149 1257 149 1251C149 1248 148 1245 147 1242',
  'stitched':'M188 1297 C203 1282 222 1266 243 1256 M252 1328 C252 1311 250 1296 246 1284'
 }
}

def node(tag,**attrs):
 return ET.Element(S+tag,attrs)
def tree(s):
 return ET.fromstring(s)
def clone(obj):
 return deepcopy(obj)
def root(title,view='0 0 1122 1402'):
 a=node('svg',width='1122',height='1402',viewBox=view)
 t=node('title');t.text=title;a.append(t);return a
def group(id,label=None):
 a=node('g',id=id)
 if label:a.attrib.update({X+'groupmode':'layer',X+'label':label})
 return a
def artpath(d,fill,stroke=None,w=5):
 a=node('path',d=d,fill=fill)
 if stroke:a.attrib.update({'stroke':stroke,'stroke-width':str(w),'stroke-linecap':'round','stroke-linejoin':'round'})
 return a
def set_scope(e,pre):
 ids={x.get('id'):pre+x.get('id') for x in e.iter() if x.get('id')}
 for x in e.iter():
  for k,v in x.items():
   if k=='id':x.set(k,ids[v])
   elif k.endswith('href') and v.startswith('#') and v[1:] in ids:x.set(k,'#'+ids[v[1:]])
   elif 'url(#' in v:x.set(k,re.sub(r'url\(#([^)]+)\)',lambda m:'url(#'+ids.get(m[1],m[1])+')',v))
 return e
def write(e,p):ET.ElementTree(e).write(p,encoding='utf-8',xml_declaration=True)
def xml(e):return ET.tostring(e,encoding='unicode')
def direct(e):
 return {k.get('id'):k for k in list(e) if k.tag==S+'g'}
def source_foot(side):
 src,orig=ART[SOURCE[side]['shoe']]
 pose=node('g',transform='translate(%s %s)'%orig);pose.extend(tree('<g xmlns="'+SVG+'">'+src+'</g>'));return pose
def crop(id,paths,complement=False):
 d=node('defs');p=node('clipPath',id=id);d.append(p)
 if complement:
  far='M-200 -200H1322V1602H-200Z '
  p.append(node('path',d=far+' '.join(paths),**{'clip-rule':'evenodd'}))
 else:
  for q in paths:p.append(artpath(q,'#fff'))
 return d
def sole_boundary(side):
 return 'M575 1350Q631 1360 678 1359Q737 1361 806 1335V1410H575Z' if side=='near' else 'M114 1261Q164 1288 191 1297Q233 1326 276 1329Q299 1333 320 1316V1370H114Z'
def feet(side):
 f=FOOT[side]
 d=group('foot-'+side+'-anatomy','Bare foot and toes')
 if side=='near':
  d.extend([artpath(f['shape'],'#060402'),artpath(f['skin'],'#B16630')])
  d.append(crop('near-foot-shade',[f['skin']]))
  tone=node('g',**{'clip-path':'url(#near-foot-shade)'})
  tone.extend([artpath(f['shade'],'#8D4C26'),artpath(f['toe'],'none','#5F301F',2.15)])
  d.append(tone)
 else:
  d.extend([artpath(f['shape'],'#B16630'),artpath(f['shade'],'#8D4C26'),artpath(f['ankleOpen'],'none','#0D0906',6.5),artpath(f['toe'],'none','#5F301F',2.15)])
 shoe=group('sandal-'+side+'-leather','Hand-cut straps and sole')
 sid='shoe-'+side+'-skin-window'
 shoe.append(crop(sid,f['windows'],True))
 layer=node('g',**{'clip-path':'url(#'+sid+')'});layer.append(source_foot(side));shoe.append(layer)
 skin=group('foot-'+side+'-visible','Original exposed skin details')
 cid='foot-'+side+'-skin-window'
 skin.append(crop(cid,f['windows']))
 layer=node('g',**{'clip-path':'url(#'+cid+')'});layer.append(source_foot(side));skin.append(layer)
 return d,shoe,skin,woven_sandal(side)

def woven_sandal(side,foot=None):
 f=FOOT[side]
 kit=group('sandal-'+side+'-woven','Woven sandal assembly')
 hull='woven-'+side+'-hull'
 defs=node('defs');mask=node('clipPath',id=hull);defs.append(mask);kit.append(defs)
 raw=source_foot(side)
 for p in raw:
  p.set('transform',raw.get('transform'));mask.append(p)
 if side=='near':
  mask.append(artpath('M555 1208H716V1349H555Z','#fff'))
 top=node('g',**{'clip-path':'url(#'+hull+')'})
 if side=='far':
  heel=group('sandal-far-heel-bed','Woven heel bed')
  heel.extend([
   artpath('M121 1257 C122 1249 129 1245 137 1247 C147 1250 157 1257 166 1266 L183 1285L189 1304Q147 1290 118 1272Z','#263631','#0E1715',3.6),
   artpath('M127 1256Q138 1253 150 1262L168 1277','#526D63'),
   artpath('M121 1259Q150 1273 190 1296L190 1301Q151 1284 121 1266Z','#29372E')])
  top.append(heel)
 if foot is not None:
  notch='woven-'+side+'-foot-guard'
  top.append(crop(notch,[sole_boundary(side)],True))
  under=node('g',**{'clip-path':'url(#'+notch+')'})
  under.append(foot);top.append(under)
 strap=group('sandal-'+side+'-woven-upper','Woven V straps and stitches')
 strap.extend([artpath(f['strap'],'#314B46','#0D1615',5.5),artpath(f['stitched'],'none','#729084',2.8)])
 top.append(strap);kit.append(top)
 sole=group('sandal-'+side+'-registered-sole','Registered outsole')
 clip='shoe-'+side+'-sole'
 sole.append(crop(clip,[sole_boundary(side)]))
 layer=node('g',**{'clip-path':'url(#'+clip+')'})
 layer.append(source_foot(side));sole.append(layer);kit.append(sole)
 return kit

def palette(e,kind):
 out=clone(e)
 for p in out.iter(S+'path'):
  for attr in ('stroke','fill'):
   c=p.get(attr,'')
   if not re.fullmatch('#[0-9a-fA-F]{6}',c):continue
   r,g,b=(int(c[i:i+2],16) for i in (1,3,5))
   if kind=='iron' and 20<g and g>r*1.18 and b>r*1.12: new=(min(205,round(g*1.68)),min(128,round(g*.82)),max(18,round(g*.63)))
   elif kind=='linen' and r>g*1.15 and g>b*1.14 and r>32:new=(min(226,round(r*.91+20)),min(226,round(r*.94+25)),min(214,round(r*.82+25)))
   elif kind=='undyed' and max(r,g,b)>10:
    v=max(r,g,b); luminosity=.35*r+.39*g+.26*b
    stripe=r>1.27*b and r>86 and g>55
    new=(min(195,round(1.01*luminosity+16)),min(214,round(1.16*luminosity+22)),min(200,round(1.02*luminosity+17))) if not stripe else (min(184,round(v*.63)),min(203,round(v*.8)),min(171,round(v*.60)))
   else:continue
   p.set(attr,'#%02x%02x%02x'%new)
 return out

def replace_group(e,r):
 cid=r.get('id')
 old=direct(e)[cid];i=list(e).index(old);e.remove(old);e.insert(i,clone(r))
def annotate(item,key):
 # Label editable source planes without reordering a single art path.
 for i,p in enumerate(item.iter(S+'path')):
  col=p.get('fill','').lower()
  if not re.fullmatch('#[0-9a-f]{6}',col):continue
  r,g,b=(int(col[j:j+2],16) for j in (1,3,5))
  role='Ink'
  if key=='wrap':
   role='Fold / shadow' if max(r,g,b)<49 else 'Plaid and border ink' if r>b or b>g*1.43 else 'Fabric plane'
  elif key=='gamcha':
   role='Weave / fringe ink'
  elif key in ('shirt','near-sleeve','far-sleeve'):role='Seam / dark fold' if max(r,g,b)<66 else 'Cloth plane'
  else:return item
  p.set(X+'label',role+' '+str(i+1))
 return item

def outfit_slots():
 # Reference profile artwork is exact original; alternate palettes operate on the live panels.
 # Palette entries target authored colors, not composited pixels.
 base=tree(frame(0,0)[0]);pieces=direct(base)
 keyspaces=[('shirt',['shirt','near-sleeve','far-sleeve'],'iron'),('wrap',['wrap'],'undyed'),('gamcha',['gamcha'],'linen')]
 meta={}
 for slot,names,style in keyspaces:
  original=root('Original '+slot);alt=root(style.title()+' '+slot)
  for k in names:
   a=annotate(clone(pieces[k]),k);a.attrib.pop('transform',None)
   if k in ('wrap','gamcha'):
    # Definition geometry uses the single neutral key; animation uses the live frame-specific cut.
    pass
   original.append(a);alt.append(palette(a,style))
  folder=SLOTS/slot;folder.mkdir(exist_ok=True)
  write(original,folder/'original.svg');write(alt,folder/(style+'.svg'))
  meta[slot]={'selector':names,'choices':['original',style]+(['none'] if slot=='gamcha' else [])}
 for side in FOOT:
  a,b,c,d=feet(side)
  folder=SLOTS/'footwear';folder.mkdir(exist_ok=True)
  for x in (a,b,c,d):
   doc=root(x.get(X+'label'));doc.append(x);write(doc,folder/(x.get('id')+'.svg'))
 meta['gamcha']['selector']=['gamcha','shirt','far-sleeve','near-sleeve','near-arm']
 meta['gamcha']['underlayer']={'original':'covered','linen':'finished','none':'finished'}
 meta['shoes']={'selector':['near-calf','near-foot','far-calf','far-foot'],'choices':['original','woven','bare'],'ankles':{k:list(SOURCE[k]['ankle']) for k in FOOT},'note':'All shoe drawings are local to original ankle. Barefoot mode is for look development; it does not certify barefoot ground contact.'}
 return meta

def remove_scarf(e):
 e=clone(e)
 for p in e.iter(S+'path'):
  c=p.get('fill','')
  if not re.fullmatch('#[0-9a-fA-F]{6}',c):continue
  r,g,b=(int(c[i:i+2],16) for i in (1,3,5))
  if r>1.17*g and g>1.39*b and g>90:
   p.set('fill','#%02x%02x%02x'%(round(g*.27),round(g*.65),round(g*.67)))
 return e

COLLAR_INSERT={'#22686d','#25686c','#1c5f62','#121d19','#1e6368','#205f62','#227075','#196064','#1a6063'}
def collar_coupled(g,shirt):
 out=clone(g)
 for p in out.iter(S+'path'):
  if p.get('fill','').lower() in COLLAR_INSERT:
   p.set(X+'label','Shirt-owned collar inset')
   p.set('data-material','shirt')
   if shirt=='iron':p.set('fill',palette(p,'iron').get('fill'))
 return out

def is_scarf_state(tag,state):
 return tag is None or state==tag or tag=='uncovered' and state!='original'

def read_face():
 a=SLOTS/'face'/'head-modular.svg';m=SLOTS/'face'/'face.json'
 if not a.exists():return None,{}
 return ET.parse(a).getroot(),json.loads(m.read_text()) if m.exists() else {}

class Atlas:
 def __init__(self,face,face_meta):
  self.all=node('defs')
  self.face=face
  self.fmeta=face_meta
  self.table={}
  self.looks={}
 def cache(self,e):
  row=xml(e)
  if row not in self.table:
   idx='st-art-%04d'%len(self.table)
   e=set_scope(clone(e),idx+'-')
   e.set('id',idx)
   self.all.append(e)
   self.table[row]=idx
  return self.table[row]
 def use(self,e,**attrs):
  id=self.cache(e)
  return node('use',href='#'+id,**attrs)
 def stage(self,mode):
  paths=sorted((ROOT/('walk' if mode=='walk' else 'poses')).glob('*.svg'))
  frames=[]
  # At the approved contact key the source is a traced, scarf-on cutout.
  # Reuse the existing reconstructed frame at the exact same phase for
  # modular exposed cloth only. Its neutral transforms are the same pose;
  # source F01, the reference silhouette and the track never change.
  contact_underlayers=direct(tree(frame(0,2)[0])) if mode=='walk' else {}
  for j,p in enumerate(paths):
   src=ET.parse(p).getroot()
   prefix=f'st-{mode}-{j}-'
   scene=node('g',id=prefix+'frame',display='none')
   for d in src.findall(S+'defs'):
    scene.append(set_scope(clone(d),prefix))
   parts=direct(src)
   for key in ART_ORDER:
    g=parts[key]
    outer=clone(g)
    set_scope(outer,prefix)
    ink=node('g')
    ink.extend(list(clone(g)))
    if key in ('shirt','near-sleeve','far-sleeve','wrap','gamcha'):annotate(ink,key)
    outer[:]=[]
    if key in ('far-arm','far-hand'):
     # These pieces refer to per-frame wrap holdout in the root scene.
     for e in g:
      e=clone(e)
      for obj in e.iter():
       if obj.get('clip-path')=='url(#behind-wrap)':obj.set('clip-path','url(#'+prefix+'behind-wrap)')
      outer.append(e)
    elif key in ('far-foot','near-foot'):
     side=key.split('-')[0]
     a,b,c,d=feet(side)
     # Default draw: separated native skin and leather on one ankle pivot. Base
     # immutable contact reference remains in walk/Walk_01.svg, not underneath.
     fair=woven_sandal(side,clone(a))
     outer.extend([self.use(b,**{'data-slot':'shoes','data-preset':'original'}),self.use(c,**{'data-slot':'shoes','data-preset':'original'}),self.use(a,**{'data-slot':'shoes','data-preset':'bare','data-bare-option':side}),self.use(fair,**{'data-slot':'shoes','data-preset':'woven'})])
     # The acting files wrap shoes in a local bind-translation before the body
     # matrix. Reapply to every alternative, not just the original artwork.
     if mode=='act':
      wrap=node('g',transform=list(g)[0].get('transform',''))
      wrap.extend(list(outer));outer[:]=[wrap]
    elif key=='near-calf':
     t=j/24
     near,far,_,_,bob=resting() if mode=='act' else calc(t)
     metrics=(0,.78,0.,0.) if mode=='act' else hem_metrics(near,far,t,BASE[0],BASE[1],bob)
     _,_,clothing=lungi(metrics)
     g=tree('<g xmlns="'+SVG+'">'+calf_join('near',near,bob,clothing,wearable=True)+'</g>')
     receiver=group('near-shin-articulated','Shared ankle curve for woven and barefoot')
     if mode=='act':receiver.extend(list(g))
     else:
      room='near-shin-guard'
      receiver.append(crop(room,['M0 1065H1122V1402H0Z']))
      g.set('clip-path','url(#'+room+')');receiver.append(g)
     if mode=='walk' and j==0:
      # Preserve just the original black hem underlap where the cloth occluded
      # the contact key's traced shin. The movable calf and sole stay separate.
      hem='f01-contact-hem-underlap'
      receiver.append(crop(hem,['M480 1139H548V1156Q545 1165 539 1175H480Z']))
      scarf_side=node('g',**{'clip-path':'url(#'+hem+')'})
      scarf_side.append(clone(ink));receiver.append(scarf_side)
     outer.extend([self.use(ink,**{'data-slot':'shoes','data-preset':'original'}),
                   self.use(receiver,**{'data-slot':'shoes','data-preset':'bare woven'})])
    elif key=='head-layer' and self.face is not None:
     self.face_layer(outer,ink)
    else:
     slot='shirt' if key in ('shirt','near-sleeve','far-sleeve') else key
     sty={'shirt':'iron','wrap':'undyed','gamcha':'linen'}.get(slot)
     alt=ink
     if mode=='walk' and j==0 and key in ('shirt','near-sleeve','far-sleeve','gamcha'):
      a=contact_underlayers[key]
      alt=node('g')
      b=node('g',transform=a.get('transform',''))
      if not b.get('transform'):b.attrib.pop('transform',None)
      b.extend(list(clone(a)))
      annotate(b,key);alt.append(b)
     if key=='near-arm' and (mode=='walk' or any(
         'trim-arm-towel' in x.get('id','') for x in ink.iter(S+'clipPath'))):
      draw,tr=uncovered_arm(j/24 if mode=='walk' else 0,still=(mode=='act'))
      clean=tree('<g xmlns="'+SVG+'">'+draw+'</g>')
      if mode=='walk' and j==0:clean.set('transform',tr)
      outer.extend([self.use(ink,**{'data-slot':'gamcha','data-preset':'original'}),
                    self.use(clean,**{'data-slot':'gamcha','data-preset':'linen none'})])
     elif slot=='shirt':
      clean=remove_scarf(alt) if key!='shirt' else alt
      outer.extend(self.use(art,**{'data-slot':'shirt','data-preset':pal,'data-scarf':cover})
                   for cover,panel in [('original',ink),('uncovered',clean)]
                   for pal,art in [('original',panel),('iron',palette(panel,'iron'))])
     elif slot=='gamcha':
      variants=[('original',ink),('linen',palette(alt,'linen'))]
      outer.extend(self.use(collar_coupled(panel,pal),**{'data-slot':'gamcha','data-preset':style,'data-shirt':pal})
                   for style,panel in variants for pal in ('original','iron'))
     elif sty:
      outer.extend([self.use(ink,**{'data-slot':slot,'data-preset':'original'}),
                    self.use(palette(ink,sty),**{'data-slot':slot,'data-preset':sty})])
     else:
      outer.append(self.use(ink))
    scene.append(outer)
   frames.append(scene)
  return frames
 def face_layer(self,outer,prior):
  defs=self.face.findall(S+'defs')
  original=direct(self.face)
  if len(original)==1 and 'head-layer' in original:
   wrapper=original['head-layer'];original=direct(wrapper);defs+=wrapper.findall(S+'defs')
  face=node('g')
  face.extend(clone(d) for d in defs)
  slots=self.fmeta.get('slots',{})
  for key,obj in original.items():
   face.append(clone(obj))
  # Keep all group targets in one shared editable head master.
  face_ref=self.cache(face)
  self.looks['master']=face_ref
  self.looks['original']=self.cache(prior)
  outer.extend([node('use',href='#'+face_ref,**{'data-slot':'face-active','data-preset':'modular'}),node('use',href='#'+self.looks['original'],**{'data-slot':'face-active','data-preset':'source'})])
 def variants(self):
  out={}
  if 'master' not in self.looks:return out
  ot=next(x for x in self.all if x.get('id')==self.looks['master'])
  original=direct(ot)
  slots=self.fmeta.get('slots',{})
  for key,options in slots.items():
   if not isinstance(options,dict):continue
   if self.looks['master']+'-'+key not in original:continue
   select={}
   for opt,file in options.items():
    if file is None:select[opt]=None;continue
    f=SLOTS/'face'/file
    sv=ET.parse(f).getroot()
    g=next((x for x in sv.iter(S+'g') if x.get('id')==key),None)
    if g is None:raise ValueError(f'No slot {key} in {f}')
    include=node('g')
    include.extend(clone(d) for d in sv.findall(S+'defs'));include.append(clone(g))
    select[opt]=self.cache(include)
   out[key]=select
  return out

def browser(face,meta):
 a=Atlas(face,meta)
 walk=a.stage('walk');poses=a.stage('act');alts=a.variants()
 stage=root('Kadamtala layered rig studio', '0 -16 1122 1418')
 stage.set('id','rig')
 stage.append(a.all)
 stage.extend(walk+poses)
 payload=base64.b64encode(gzip.compress(xml(stage).encode(),compresslevel=7,mtime=0)).decode()
 p=Path(__file__).with_name('studio.html').read_text()
 p=p.replace('/*__STAGE__*/',json.dumps(payload)).replace('/*__FACE__*/',json.dumps(alts)).replace('/*__MASTER__*/',json.dumps(a.looks.get('master',''))).replace('/*__PRESETS__*/',json.dumps(meta.get('presets',{})))
 (ROOT/'Studio.html').write_text(p)
 print('Unique art blocks',len(a.table),'atlas compressed bytes',len(payload),'face alternatives',alts)

def strip_unused(g,states):
 for obj in list(g):
  slot=obj.get('data-slot');cover=obj.get('data-scarf')
  preset=states.get(slot,'original')
  if slot and (preset not in obj.get('data-preset','').split() or not is_scarf_state(cover,states['gamcha']) or obj.get('data-shirt',states['shirt'])!=states['shirt']):
   if obj.get('data-bare-option') is not None and states.get('preserve-bare-option'):
    obj.set('display','none')
   else:g.remove(obj)
  else:
   for key in ('data-slot','data-preset','data-scarf','data-shirt'):obj.attrib.pop(key,None)
   strip_unused(obj,states)

def expand(g,byid):
 for i,el in enumerate(list(g)):
  if el.tag==S+'use':
   part=clone(byid[el.get('href')[1:]])
   part.attrib.pop('id',None)
   if el.get('display') is not None:part.set('display',el.get('display'))
   expand(part,byid)
   g.remove(el);g.insert(i,part)
  else:
   expand(el,byid)

def label_branch(obj,key,picks):
 obj.set('data-look-slot',key);obj.set('data-look-options',picks)
 obj.set(X+'groupmode','layer')
 obj.set(X+'label',('Scarf state: ' if key=='scarf' else '')+' / '.join(picks.split()))

def bank_scene(scene,states):
 layers=direct(scene)
 for side in ('far','near'):
  keys=[k for k in layers if k.endswith('-'+side+'-calf') or k.endswith('-'+side+'-foot')]
  if len(keys)!=2:continue
  slots=[layers[k] for k in keys]
  i=list(scene).index(slots[0])
  kit=group('kit-'+side+'-ankle',side.title()+' leg and footwear · show one preset')
  for shoe,name in [('original','Leather'),('woven','Woven'),('bare','Barefoot')]:
   mode=group('kit-'+side+'-'+shoe,name+' · calf + foot')
   mode.set('data-look-slot','shoes');mode.set('data-look-options',shoe)
   mode.extend(clone(g) for g in slots)
   strip_unused(mode,dict(states,shoes=shoe,**{'face-active':'modular'}))
   kit.append(set_scope(mode,'kit-'+side+'-'+shoe+'-'))
  for g in slots:scene.remove(g)
  scene.insert(i,kit)
 # Keep both shoulder conditions and both scarf drawings for the current
 # shirt; the other color can be installed in the Studio before exporting.
 for g in list(scene):
  for item in list(g.findall(S+'use')):
   slot=item.get('data-slot')
   cover=item.get('data-scarf')
   if item.get('data-shirt',states['shirt'])!=states['shirt']:
    g.remove(item);continue
   if slot=='shirt' and states['shirt'] in item.get('data-preset','').split() and cover:
    label_branch(item,'scarf','linen none' if cover=='uncovered' else 'original')
   if slot=='gamcha':
    label_branch(item,'scarf',item.get('data-preset',''))
   if item.get('data-look-slot'):
    for key in ('data-slot','data-preset','data-scarf','data-shirt'):item.attrib.pop(key,None)
 strip_unused(scene,dict(states,**{'face-active':'modular'}))

def expand_banked(container,byid,serial):
 for i,el in enumerate(list(container)):
  if el.tag==S+'use':
   ref=el.get('href')[1:]
   part=clone(byid[ref]);part.attrib.pop('id',None)
   serial[0]+=1
   set_scope(part,'ink-%03d-'%serial[0])
   for key in ('data-look-slot','data-look-options','display',X+'groupmode',X+'label'):
    if el.get(key) is not None:part.set(key,el.get(key))
   expand_banked(part,byid,serial)
   del container[i];container.insert(i,part)
  else:expand_banked(el,byid,serial)

def native(scene,master,map_,byid,look,states,bank=False):
 doc=root('Kadamtala · Editable right profile','0 -16 1122 1418')
 doc.set('height','1418')
 byid=dict(byid)
 if master and look:
  head=clone(byid[master])
  beard=look.get('beard','original')
  for part in head.iter():
   mode=part.get('data-neck')
   if mode is None:continue
   if (mode=='full')==(beard=='original'):part.attrib.pop('display',None)
   else:part.set('display','none')
  for slot,choice in look.items():
   local=next(e for e in head.iter(S+'g') if e.get('id')==master+'-'+slot)
   sel=map_[slot][choice]
   if not (bank and slot in ('beard','moustache') and choice=='none'):
    del local[:]
    if sel:local.append(node('use',href='#'+sel))
  byid[master]=head
 scene=clone(scene)
 if bank:
  bank_scene(scene,states)
  expand_banked(scene,byid,[0])
 else:
  strip_unused(scene,dict(states,**{'face-active':'modular','preserve-bare-option':True}))
  expand(scene,byid)
 doc.extend(list(scene))
 if bank:
  doc.set('data-rig-look','kadamtala/v1')
  original_beard=look.get('beard','original')
  doc.set('data-beard-kind',original_beard if original_beard!='none' else 'original')
  for slot in ('beard','moustache'):
   for entry in doc.iter(S+'g'):
    if (entry.get('id') or '').endswith('-'+master+'-'+slot):
     entry.set('data-look-slot',slot);entry.set('data-look-options','on')
  apply_native_look(doc,shoes=states['shoes'],scarf=states['gamcha'],
                    beard='off' if original_beard=='none' else 'on',
                    moustache='off' if look.get('moustache')=='none' else 'on')
 seen=set()
 for e in doc.iter():
  id=e.get('id')
  if id in seen:e.attrib.pop('id')
  elif id:seen.add(id)
 for e in doc.iter():
  for value in e.attrib.values():
   assert all(ref in seen for ref in re.findall(r'url\(#([^)]+)\)',value)),value
 return doc

def render_native(face,meta,od):
 a=Atlas(face,meta);walk=a.stage('walk');poses=a.stage('act')
 variants=a.variants();byid=direct(a.all)
 preset=meta.get('presets',{})
 master=a.looks.get('master')
 choices=('neutral','blink','speak','alert','smile','angry')
 for mode,sequence in [('walk',walk),('acting',poses)]:
  d=od/mode;d.mkdir(parents=True,exist_ok=True)
  for i,scene in enumerate(sequence):
   look=preset.get(choices[i],{}) if mode=='acting' else {}
   write(native(scene,master,variants,byid,look,DEFAULTS,bank=True),d/(f'Kadamtala_{i+1:02}.svg'))
 d=od/'examples';d.mkdir(exist_ok=True)
 for name in ('angry','trimmed','bald-clean-shaved'):
  look=preset.get(name)
  if look:
   wardrobe=dict(DEFAULTS) if name=='angry' else dict(DEFAULTS,shirt='iron',wrap='undyed',gamcha='none',shoes='woven')
   write(native(poses[0],master,variants,byid,look,wardrobe,bank=True),d/(name+'.svg'))

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--probe-foot',action='store_true')
 p.add_argument('--native',type=Path,help='Write 24 walk and six acting SVGs with expanded native paths.')
 p.add_argument('--without-studio',action='store_true')
 args=p.parse_args()
 w=outfit_slots()
 (SLOTS/'manifest.json').write_text(json.dumps(w,indent=2)+'\n')
 if args.probe_foot:return
 face,meta=read_face()
 if not args.without_studio:browser(face,meta)
 if args.native:render_native(face,meta,args.native)
if __name__=='__main__':main()
