"""Render the installed walk SVGs to full-size transparent PNGs with Inkscape."""
from pathlib import Path
import subprocess
P=Path(__file__).resolve().parent.parent
if __name__=='__main__':
 (P/'png').mkdir(exist_ok=True)
 if not (P/'png'/'Walk_01.png').is_file():
  raise SystemExit('Missing locked png/Walk_01.png. Restore it from the extracted ZIP before rendering.')
 for i in range(2,25):
  name=f'Walk_{i:02}'
  subprocess.run(['inkscape',str(P/'walk'/(name+'.svg')),'-o',str(P/'png'/(name+'.png'))],check=True)
