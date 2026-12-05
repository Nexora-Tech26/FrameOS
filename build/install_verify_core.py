"""Read-only validation of an installed target; not proof of bootability."""
from pathlib import Path
def fstab_mounts(text):
    return {parts[1] for line in text.splitlines() if (parts:=line.split('#',1)[0].split()) and len(parts)>=4}
def local_users(text):
    result=[]
    for line in text.splitlines():
        p=line.split(':')
        if len(p)==7 and p[2].isdigit() and 1000<=int(p[2])<60000 and p[0]!='frameos' and p[5].startswith('/home/') and not p[6].endswith(('nologin','false')):
            result.append(p[0])
    return result
def validate(root,efi):
    root=Path(root)
    def read(name):
        try:return (root/name).read_text()
        except OSError:return ''
    mounts=fstab_mounts(read('etc/fstab'))
    checks={
        'OS files':(root/'etc/os-release').is_file(),
        'Root filesystem configured':'/' in mounts,
        'User account configured':bool(local_users(read('etc/passwd'))),
        'Kernel and initramfs pair':any((root/'boot'/('initrd.img-'+p.name.removeprefix('vmlinuz-'))).is_file() for p in (root/'boot').glob('vmlinuz-*')),
        'GRUB configuration':bool(read('boot/grub/grub.cfg').strip()),
        'Live welcome removed':not (root/'etc/xdg/autostart/frameos-welcome.desktop').exists()
    }
    if efi:
        checks['EFI mount configured']='/boot/efi' in mounts
        checks['EFI loader present']=any(p.is_file() and p.suffix.casefold()=='.efi' and p.stat().st_size>0 for p in (root/'boot/efi/EFI').glob('*/*'))
    return checks
