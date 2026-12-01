import ast,io,json,pathlib,subprocess,sys,urllib.request,urllib.parse,zipfile
root=pathlib.Path(sys.argv[1])
dest=root/'usr/share/gnome-shell/extensions'
version=subprocess.check_output(['chroot',str(root),'gnome-shell','--version'],text=True).strip().split()[-1].split('.')[0]
panel='dash-to-panel@jderose9.github.com'
menu='arcmenu@arcmenu.com'
dock='dash-to-dock@micxgx.gmail.com'
def get(url):
 for i in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'FrameOS'}),timeout=45) as f:return f.read()
  except Exception:
   if i==2:raise
for uuid in (panel,menu):
 info=json.loads(get('https://extensions.gnome.org/extension-info/?'+urllib.parse.urlencode({'uuid':uuid,'shell_version':version})))
 release=info.get('shell_version_map',{}).get(version)
 link=('/download-extension/'+urllib.parse.quote(uuid,safe='@.')+'.shell-extension.zip?version_tag='+str(release['pk'])) if release and release.get('pk') else info.get('download_url')
 if not link:raise RuntimeError('No compatible release '+uuid)
 with zipfile.ZipFile(io.BytesIO(get(urllib.parse.urljoin('https://extensions.gnome.org/',link)))) as z:
  meta=json.loads(z.read('metadata.json'))
  assert meta['uuid']==uuid and version in [str(v).split('.')[0] for v in meta['shell-version']],meta
  for item in z.infolist():
   p=pathlib.PurePosixPath(item.filename)
   if p.is_absolute() or '..' in p.parts or (item.external_attr>>16)&0o170000==0o120000:raise ValueError('Unsafe ZIP')
  target=dest/uuid;target.mkdir(parents=True,exist_ok=True);z.extractall(target)
  subprocess.run(['glib-compile-schemas','--strict',str(target/'schemas')],check=True)
  print(uuid,meta.get('version'),meta['shell-version'])
assert (dest/dock/'metadata.json').is_file()
p=root/'etc/dconf/db/local.d/20-frame-desktop'
lines=p.read_text().splitlines()
conflicts={dock,panel,menu,'openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','frame-taskbar@frameos'}
for i,line in enumerate(lines):
 if line.startswith('enabled-extensions='):
  ids=ast.literal_eval(line.split('=',1)[1])
  lines[i]='enabled-extensions='+repr([x for x in ids if x not in conflicts]+[panel,menu])
lines+=['','[org/frameos/desktop]',"layout='classic'"]
p.write_text('\n'.join(lines)+'\n')
