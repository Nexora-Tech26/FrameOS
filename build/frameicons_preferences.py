"""Pure helpers for the installed FrameIcons variants, without GTK dependencies."""
from pathlib import Path
from itertools import product
SHAPES=('Squircle','Circle','Rounded')
BACKGROUNDS=('Color','Dark','Light','None')
DEPTHS=('Soft','Flat')
DEFAULT=('Squircle','Color','Soft')
PREFIX='FrameIcons-'
def name_for(shape,background,depth):
 if shape not in SHAPES or background not in BACKGROUNDS or depth not in DEPTHS:raise ValueError('Unknown FrameIcons option')
 return PREFIX+'-'.join((shape,background,depth))
def parse(name):
 if not name.startswith(PREFIX):return None
 parts=name[len(PREFIX):].split('-')
 if len(parts)!=3:return None
 try:return tuple(parts) if name_for(*parts)==name else None
 except ValueError:return None
def installed(roots=None):
 if roots is None:roots=(Path('/usr/share/icons'),Path.home()/'.local/share/icons',Path.home()/'.icons')
 result=set()
 for root in roots:
  for v in product(SHAPES,BACKGROUNDS,DEPTHS):
   if (Path(root)/name_for(*v)/'index.theme').is_file():result.add(v)
 return result
