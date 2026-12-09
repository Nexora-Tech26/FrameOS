import os,pathlib,json,shutil,re,subprocess
DATA=pathlib.Path(os.environ.get('XDG_DATA_HOME',str(pathlib.Path.home()/'.local/share')))/'frameos'
CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',str(pathlib.Path.home()/'.config')))/'frameos'
PROFILES={'Standard':{},'Verbose diagnostics':{'WINEDEBUG':'+timestamp,+pid,+seh,+loaddll'},'Software rendering':{'LIBGL_ALWAYS_SOFTWARE':'1','WINEDLLOVERRIDES':'dxgi,d3d11,d3d10core,d3d9=b'}}
TOOLS={'Wine':'wine','Wine configuration':'winecfg','Winetricks':'winetricks','Vulkan diagnostic':'vulkaninfo','Darling':'darling','Android ADB':'adb','DMG conversion':'dmg2img','Disk mounting':'udisksctl','Flatpak':'flatpak'}
def load():
 try:
  d=json.loads((CONFIG/'compatibility.json').read_text())
  return d if isinstance(d,dict) else {}
 except (OSError,ValueError):return {}
def save(profile):
 if profile not in PROFILES:raise ValueError('Unknown profile')
 CONFIG.mkdir(parents=True,exist_ok=True)
 tmp=CONFIG/'compatibility.tmp'
 tmp.write_text(json.dumps({'profile':profile}));os.replace(tmp,CONFIG/'compatibility.json')
def environment():
 profile=load().get('profile','Standard')
 if not isinstance(profile,str) or profile not in PROFILES:profile='Standard'
 return dict(os.environ,**PROFILES[profile])
def report():
 return '\n'.join(name+': '+(shutil.which(cmd) or 'Not installed') for name,cmd in TOOLS.items())
def diagnose(log):
 patterns=[(r'(?i)(vcruntime|msvcp)[0-9_]*\.dll','Visual C++ runtime may be missing.'),(r'(?i)(mscoree|hostfxr|coreclr)\.dll','A .NET runtime may be required.'),(r'(?i)(failed to create vulkan|vulkan initialization failed|VK_ERROR)','Check Vulkan drivers and GPU support.'),(r'(?i)(bad exe format|wrong architecture|c000007b)','Check executable architecture and 32-bit dependencies.')]
 return [hint for pattern,hint in patterns if re.search(pattern,log)]
def tail():
 p=DATA/'wine/default.log'
 try:
  with p.open('rb') as stream:
   stream.seek(max(0,p.stat().st_size-65536));return stream.read().decode('utf-8','replace')
 except OSError:return ''

def inspect_windows_file(path):
 """Read headers only; never execute selected files."""
 import struct
 p=pathlib.Path(path)
 with p.open('rb') as f:
  head=f.read(64)
  if head.startswith(bytes.fromhex('d0cf11e0a1b11ae1')):
   return 'Compound document (possible MSI); architecture not determined.'
  if len(head)<64 or head[:2]!=b'MZ':raise ValueError('Not a recognized PE executable or compound document')
  offset=struct.unpack_from('<I',head,60)[0]
  if offset<64 or offset>p.stat().st_size-24:raise ValueError('Invalid PE header offset')
  f.seek(offset)
  header=f.read(24)
  if len(header)!=24 or header[:4]!=b'PE\x00\x00':raise ValueError('Invalid PE signature')
  machine=struct.unpack_from('<H',header,4)[0]
  return 'PE architecture: '+{0x14c:'x86 (32-bit)',0x8664:'x86-64',0xaa64:'ARM64',0x1c4:'ARM Thumb-2'}.get(machine,f'Unknown (0x{machine:04x})')

def windows_runtime_report():
 return '\n'.join(label+': '+(shutil.which(cmd) or 'Not found in PATH') for label,cmd in [('Wine','wine'),('Wine boot','wineboot'),('MSI installer','msiexec'),('Winetricks','winetricks'),('Vulkan tools','vulkaninfo'),('Steam','steam')])
