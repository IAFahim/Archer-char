"""Build three standalone, labelled SVG model sheets from the final files."""
from pose import *
XL='http://www.w3.org/1999/xlink'
ET.register_namespace('xlink',XL)
BOUNDS=json.loads((P/'bounds.json').read_text())
SPECS=json.loads((ROOT/'swaps'/'swaps.json').read_text())
def scoped(node,pref):
 for obj in node.iter():
  if 'id' in obj.attrib:obj.set('id',pref+obj.get('id'))
  for k,v in obj.items():
   if 'url(#' in v:obj.set(k,v.replace('url(#','url(#'+pref))
def txt(layer,x,y,text,size=16,colour='#162624',weight=600):
 a=ET.SubElement(layer,S+'text',{'x':str(x),'y':str(y),'font-family':'DejaVu Sans,sans-serif','font-size':str(size),'fill':colour,'font-weight':str(weight)})
 a.text=text
def rect(layer,x,y,w,h,fill):
 return ET.SubElement(layer,S+'rect',dict(x=str(x),y=str(y),width=str(w),height=str(h),fill=fill))
def group(layer,name,title):
 return ET.SubElement(layer,S+'g',{'id':name,I+'groupmode':'layer',I+'label':title})
def sheet(name,title,label,cells,cols,W,H):
 rows=(len(cells)+cols-1)//cols
 w=cols*W+64;h=rows*H+154
 a=ET.Element(S+'svg',{'width':str(w),'height':str(h),'viewBox':f'0 0 {w} {h}'})
 ET.SubElement(a,S+'title').text='Kadamtala · '+title
 art=ET.SubElement(a,S+'defs');cache={}
 bg=group(a,'template','Sheet labels and background')
 rect(bg,0,0,w,h,'#f5f2e9')
 txt(bg,43,42,'KADAMTALA    /    RIGHT PROFILE',15,'#316560')
 txt(bg,43,87,title,36)
 txt(bg,43,h-21,label,13,'#316560')
 for i,(folder,slug,caption) in enumerate(cells):
  x=36+i%cols*W;y=109+i//cols*H
  rect(bg,x,y,W-8,H-8,'#deeae3' if i%2==0 else '#e6eee7')
  rect(bg,x+16,y+H-50,W-40,1,'#b6c9bf')
  txt(bg,x+16,y+H-23,caption,15)
  item=ET.parse(ROOT/folder/(slug+'.svg')).getroot();prefix='k%02d-'%i
  parent=group(a,'cell-'+slug,caption)
  l,t,r,b=BOUNDS.get(slug,(-14,-18,938,1417) if folder=='walk' else (160,-34,918,1402))
  z=min((W-54)/(r-l),(H-86)/(b-t))
  u=x+(W-8)/2-z*(l+r)/2;v=y+(H-37)/2-z*(t+b)/2
  parent.set('transform',f'translate({u:.6f} {v:.6f}) scale({z:.8f})')
  if slug.startswith('arm-'):
   for g in item.findall(S+'g'):g.set('transform',f"rotate({SPECS[slug]['shoulderAngle']} 405 341)")
  for node in item:
   if node.tag==S+'title':continue
   if node.tag==S+'g' and node.get('id') not in ('far-arm','far-hand','ground'):
    ink=ET.Element(S+'g')
    ink.extend(list(node))
    key=ET.tostring(ink)
    if key not in cache:
     tag='ink-%03d'%len(cache)
     cache[key]=tag;scoped(ink,tag+'-');ink.set('id',tag);art.append(ink)
    node[:]=[ET.Element(S+'use',{'{'+XL+'}href':'#'+cache[key]})]
   scoped(node,prefix)
   parent.append(node)
 ids=[e.get('id') for e in a.iter() if e.get('id')]
 assert len(ids)==len(set(ids))
 for e in a.iter():
  for k,v in e.items():
   if k.endswith('href'):assert v.startswith('#') and v[1:] in ids
   for ref in re.findall(r'url\(#([^)]+)\)',v):assert ref in ids
 save(a,ROOT/'sheets'/(name+'.svg'))
def main():
 sheet('01-gait','Walk keys','24 fps    /    24 frames    /    835 units of travel per loop    /    Near and far are camera-relative.',[('walk',f'Walk_{i:02}',f'F{i:02}   {j}') for i,j in zip(range(1,25,3),('Near contact','Down','Passing','Up','Far contact','Down','Passing','Up'))],4,316,485)
 sheet('02-acting','Acting poses','Shared stance    /    Six examples    /    Head and hand choices can also be combined independently.',[('poses',slug,slug[:2]+'   '+spec['title']) for slug,spec in DESIGNS],3,372,518)
 parts=[('parts',key,label) for key,label,_ in LAYERS]
 swaps=[('swaps',key,('Face   ' if key.startswith('head') else 'Arm   ')+SPECS[key]['label']) for key in sorted(SPECS,key=lambda s:(not s.startswith('head'),s))]
 sheet('03-parts','Parts and swaps','Isolated art shown at individual scales.   /   Source files retain shared coordinates and pivots.',parts+swaps,6,258,294)
if __name__=='__main__':main()
