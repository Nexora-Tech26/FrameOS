"""User-session application platform, no implicit package transactions."""
import subprocess,shutil
FLATHUB='https://flathub.org/repo/flathub.flatpakrepo'
def run(args,timeout=10):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
        return p.returncode,p.stdout.strip(),p.stderr.strip()
    except (OSError,subprocess.TimeoutExpired) as e:return -1,'',str(e)
def remotes(scope):
    if scope not in ('user','system'):raise ValueError('Invalid scope')
    rc,out,err=run(['flatpak','remotes','--'+scope,'--columns=name,url'])
    return rc,[tuple(line.split('\t',1)) for line in out.splitlines() if '\t' in line],err
def enable_flathub():
    rc,entries,err=remotes('user')
    if rc!=0:return rc,err
    if any(n=='flathub' for n,_ in entries):return 0,'Existing user Flathub remote preserved.'
    rc,out,err=run(['flatpak','remote-add','--user','--if-not-exists','flathub',FLATHUB],timeout=120)
    return rc,out or err or 'Flathub enabled for this user.'
def inventory():
    return [(label,shutil.which(cmd) is not None) for label,cmd in [('APT','apt'),('Flatpak','flatpak'),('GNOME Software','gnome-software'),('Wine','wine'),('Snap','snap'),('AppImage integration','frameos-linux-apps')]]
