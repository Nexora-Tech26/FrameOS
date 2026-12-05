"""Read-only multimedia diagnostics, executed in the desktop user's session."""
import json,subprocess
def run(args,timeout=4):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
        return p.returncode,p.stdout.strip() or p.stderr.strip()
    except (OSError,subprocess.TimeoutExpired) as e:return -1,str(e)
def parse_devices(text):
    data=json.loads(text)
    if not isinstance(data,list):raise ValueError('Expected device list')
    return [{'name':x['name'],'description':str(x.get('description') or x['name']),'state':str(x.get('state','Unknown'))} for x in data if isinstance(x,dict) and isinstance(x.get('name'),str)]
def snapshot():
    services={}
    for name in ('pipewire.service','pipewire-pulse.service','wireplumber.service','xdg-desktop-portal.service','xdg-desktop-portal-gnome.service'):
        rc,out=run(['systemctl','--user','is-active',name])
        services[name]=out if rc>=0 else 'Unavailable'
    devices={}
    for kind in ('sinks','sources'):
        rc,out=run(['pactl','--format=json','list',kind])
        try:devices[kind]={'ok':rc==0,'items':parse_devices(out) if rc==0 else [],'error':out if rc else ''}
        except (ValueError,TypeError):devices[kind]={'ok':False,'items':[],'error':'Invalid audio server response'}
    defaults={}
    for kind in ('sink','source'):
        rc,out=run(['pactl','get-default-'+kind]);defaults[kind]=out if rc==0 else ''
    return services,devices,defaults
def set_default(kind,name):
    if kind not in ('sink','source') or not isinstance(name,str) or not name or name.startswith('-') or '\x00' in name:raise ValueError('Invalid audio device')
    rc,out=run(['pactl','set-default-'+kind,name])
    return rc==0,out
