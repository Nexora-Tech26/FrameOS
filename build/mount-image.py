#!/usr/bin/python3
import os,sys,pathlib,subprocess,tempfile,re,json,time
def run(*args):
 return subprocess.check_output(args,stderr=subprocess.STDOUT,text=True,env=dict(os.environ,LC_ALL='C')).strip()
def mount(p):
 cache=pathlib.Path(os.environ.get('XDG_CACHE_HOME',str(pathlib.Path.home()/'.cache')))/'frameos/images'
 cache.mkdir(parents=True,exist_ok=True,mode=0o700)
 tmp=None;loop=None;mounted=[]
 try:
  raw=p
  if p.suffix.lower()=='.dmg':
   # UDIF footer distinguishes compressed/container DMG from raw disk images.
   with p.open('rb') as src:
    src.seek(max(0,p.stat().st_size-512));udif=src.read(4)==b'koly'
   if udif:
    fd,tmp=tempfile.mkstemp(prefix='image-',suffix='.img',dir=cache);os.close(fd)
    run('dmg2img',str(p),tmp);raw=pathlib.Path(tmp)
  result=run('udisksctl','loop-setup','--read-only','--file',str(raw))
  match=re.search(r'/dev/loop[0-9]+',result)
  if not match:raise RuntimeError('No loop device returned: '+result)
  loop=match.group()
  if tmp:
   # The loop driver retains an open reference; no persistent cache file needed.
   os.unlink(tmp);tmp=None
  for _ in range(10):
   tree=json.loads(run('lsblk','-J','-p','-o','NAME,FSTYPE,MOUNTPOINT',loop))
   def nodes(items):
    for item in items:
     yield item
     yield from nodes(item.get('children',[]))
   entries=list(nodes(tree['blockdevices']))
   if any(x.get('fstype') for x in entries):break
   time.sleep(.5)
  errors=[]
  for item in entries:
   if not item.get('fstype'):continue
   dev=item['name']
   if not re.fullmatch(re.escape(loop)+r'(p[0-9]+)?',dev):continue
   try:
    point=item.get('mountpoint')
    if not point:
     mount_error=''
     try:run('udisksctl','mount','--block-device',dev,'--options','ro')
     except subprocess.CalledProcessError as e:mount_error=e.output or str(e)
     point=run('lsblk','-dn','-o','MOUNTPOINT',dev).strip()
     if not point and mount_error:raise RuntimeError(mount_error)
    if not point:raise RuntimeError('Mount failed: '+str(item.get('fstype')))
    mounted.append(point);subprocess.Popen(['nautilus',point])
   except Exception as e:errors.append(str(e))
  if not mounted:raise RuntimeError('No supported filesystem could be mounted. APFS, encrypted DMG and some compressed variants are unsupported. '+ '; '.join(errors))
 finally:
  if tmp:pathlib.Path(tmp).unlink(missing_ok=True)
  if loop and not mounted:
   subprocess.run(['udisksctl','loop-delete','--block-device',loop],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
if __name__=='__main__':
 try:
  if os.getuid()==0:raise ValueError('Run as desktop user, not root.')
  p=pathlib.Path(sys.argv[1]).resolve(strict=True)
  if not p.is_file():raise ValueError('Choose a disk image file.')
  mount(p)
 except Exception as e:
  message=getattr(e,'output',None) or str(e)
  subprocess.run(['zenity','--error','--title=FrameOS Disk Image','--text='+message,'--width=500'])
  sys.exit(1)
