"""Switch paired parts in an exported Kadamtala SVG without the Studio or rebuilding the art."""
import argparse,re
from pathlib import Path
from xml.etree import ElementTree as ET

SVG='http://www.w3.org/2000/svg'
INK='http://www.inkscape.org/namespaces/inkscape'
ET.register_namespace('',SVG)
ET.register_namespace('inkscape',INK)
OPTIONS={'shoes':('original','woven','bare'),'scarf':('original','linen','none'),'beard':('on','off'),'moustache':('on','off')}

def without_display(style):
 parts=[];i=0;nest=0;quote=None;escape=False;comment=False
 for j,c in enumerate(style):
  if comment:
   if c=='/' and j and style[j-1]=='*':comment=False
  elif escape:escape=False
  elif c=='\\':escape=True
  elif quote:
   if c==quote:quote=None
  elif c in ("'",'"'):quote=c
  elif c=='/' and style[j:j+2]=='/*':comment=True
  elif c=='(':nest+=1
  elif c==')':nest=max(0,nest-1)
  elif c==';' and not nest:parts.append(style[i:j+1]);i=j+1
 if i<len(style):parts.append(style[i:])
 return ''.join(p for p in parts if not re.match(r'(?is)^\s*display\s*:',re.sub(r'/\*.*?\*/','',p,flags=re.S)))

def apply(root,**look):
 if root.get('data-rig-look')!='kadamtala/v1':
  raise ValueError('This must be a native look-banked Kadamtala SVG.')
 for key,value in look.items():
  if value not in OPTIONS.get(key,()):raise ValueError(f'{key}: {value}')
  root.set('data-'+key,value)
 neck='full' if look.get('beard')=='on' and root.get('data-beard-kind','original')=='original' else 'shaven'
 for e in root.iter():
  key=e.get('data-look-slot')
  goal=e.get('data-look-options')
  if key in look:
   visible=look[key] in goal.split()
  elif 'beard' in look and e.get('data-neck'):
   visible=neck==e.get('data-neck')
  else:continue
  if e.get('style') is not None:
   style=without_display(e.get('style'))
   if style.strip():e.set('style',style)
   else:e.attrib.pop('style',None)
  if visible:e.attrib.pop('display',None)
  else:e.set('display','none')
 return root

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('input',type=Path)
 p.add_argument('output',type=Path)
 for key,opts in OPTIONS.items():p.add_argument('--'+key,choices=opts)
 args=p.parse_args()
 if args.output.exists():p.error('Choose a new output file; the original is not overwritten.')
 doc=ET.parse(args.input)
 apply(doc.getroot(),**{k:getattr(args,k) for k in OPTIONS if getattr(args,k) is not None})
 with args.output.open('xb') as dst:doc.write(dst,encoding='utf-8',xml_declaration=True)
if __name__=='__main__':main()
