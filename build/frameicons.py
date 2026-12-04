#!/usr/bin/env python3
"""Build original FrameIcons backgrounds around licensed upstream application art.
Rasterize source artwork once using librsvg, then embed it in portable SVGs.
Never rewrite symbolic, MIME, folder, status or device icons.
"""
import base64,configparser,hashlib,itertools,json,pathlib,re,subprocess,sys
SHAPES=('Squircle','Circle','Rounded')
BACKGROUNDS=('Color','Dark','Light','None')
DEPTHS=('Soft','Flat')
PALETTE=('#347fe3','#7454cf','#159b83','#e48a38','#c94c87','#526780')
NAME=re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.+@-]*$')
def theme_name(shape,background,depth):
 if shape not in SHAPES or background not in BACKGROUNDS or depth not in DEPTHS:raise ValueError('Unknown icon variant')
 return f'FrameIcons-{shape}-{background}-{depth}'
def app_dirs(theme):
 cfg=configparser.ConfigParser(interpolation=None,strict=False)
 cfg.read(theme/'index.theme',encoding='utf-8')
 if not cfg.has_section('Icon Theme'):return []
 names=cfg.get('Icon Theme','Directories',fallback='')+','+cfg.get('Icon Theme','ScaledDirectories',fallback='')
 return [theme/n for n in names.split(',') if n and cfg.has_section(n) and cfg.get(n,'Context',fallback='').lower()=='applications' and not pathlib.Path(n).is_absolute() and '..' not in pathlib.Path(n).parts]
def collect(themes):
 result={}
 for theme in themes:
  for folder in sorted(app_dirs(theme),key=lambda p:('scalable' not in str(p),str(p))):
   if not folder.is_dir():continue
   for p in sorted(folder.iterdir()):
    if p.suffix.lower() not in ('.svg','.png') or 'symbolic' in p.stem.lower() or not NAME.fullmatch(p.stem):continue
    if p.is_file():result.setdefault(p.stem,p)
 return result
def svg(name,png,shape,background,depth):
 # A superellipse-like Bezier path rather than merely rounded corners.
 path={'Squircle':'M48 4 C82 4 92 14 92 48 S82 92 48 92 4 82 4 48 14 4 48 4Z','Circle':'M48 4 A44 44 0 1 1 47.99 4Z','Rounded':'M20 4 H76 Q92 4 92 20 V76 Q92 92 76 92 H20 Q4 92 4 76 V20 Q4 4 20 4Z'}[shape]
 color=PALETTE[int(hashlib.sha256(name.encode()).hexdigest()[:8],16)%len(PALETTE)]
 color={'Dark':'#282b33','Light':'#f1f3f8','Color':color}.get(background,'none')
 layers=''
 if background!='None':
  if depth=='Soft':layers+=f'<path d="{path}" fill="#000" opacity=".16" transform="translate(0 2)"/>'
  layers+=f'<path d="{path}" fill="{color}"/>'
  if depth=='Soft':layers+=f'<path d="{path}" fill="url(#shine)" stroke="#fff" stroke-opacity=".15"/>'
 size=80 if background=='None' else 64
 offset=(96-size)//2
 return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="96" height="96" viewBox="0 0 96 96"><defs><linearGradient id="shine" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".20"/><stop offset="1" stop-color="#000" stop-opacity=".10"/></linearGradient></defs>{layers}<image x="{offset}" y="{offset}" width="{size}" height="{size}" xlink:href="data:image/png;base64,{base64.b64encode(png).decode()}"/></svg>'
def build(root,out):
 fluent=sorted(p for p in root.glob('Fluent*') if (p/'index.theme').is_file())
 colloid=sorted(p for p in root.glob('Colloid*') if (p/'index.theme').is_file())
 if not fluent:raise RuntimeError('Fluent base theme is missing')
 # Prefer unsuffixed base, then other variants. Colloid only fills gaps.
 fluent.sort(key=lambda p:(p.name!='Fluent',len(p.name),p.name))
 colloid.sort(key=lambda p:(p.name!='Colloid',len(p.name),p.name))
 sources=collect(fluent[:1]+colloid[:1])
 if not sources:raise RuntimeError('No application icons found')
 inherited=','.join([fluent[0].name]+([colloid[0].name] if colloid else [])+['Adwaita','hicolor'])
 variants=list(itertools.product(SHAPES,BACKGROUNDS,DEPTHS))
 for shape,bg,depth in variants:
  dest=out/theme_name(shape,bg,depth)
  (dest/'scalable/apps').mkdir(parents=True,exist_ok=True)
  (dest/'index.theme').write_text(f'[Icon Theme]\nName={dest.name}\nComment=FrameOS application icons\nInherits={inherited}\nDirectories=scalable/apps\n\n[scalable/apps]\nSize=96\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Applications\n')
 count=0;cache={}
 for name,src in sources.items():
  try:
   if src.suffix.lower()!='.svg':continue
   # Deduplicate symlink aliases and identical source files.
   key=src.resolve()
   if key not in cache:cache[key]=subprocess.check_output(['rsvg-convert','-w','96','-h','96',str(src)],stderr=subprocess.DEVNULL,timeout=10)
   png=cache[key]
  except (OSError,subprocess.SubprocessError):continue
  if not png.startswith(b'\x89PNG\r\n\x1a\n'):continue
  for shape,bg,depth in variants:
   dest=out/theme_name(shape,bg,depth)/'scalable/apps'/f'{name}.svg'
   dest.write_text(svg(name,png,shape,bg,depth))
  count+=1
 if count==0:raise RuntimeError('No application icons rendered')
 return {'icons':count,'variants':len(variants),'inherits':inherited}
if __name__=='__main__':print(json.dumps(build(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]))))
