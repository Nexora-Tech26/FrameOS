"""Installed-system first boot guard and atomic report helpers."""
import os,json,tempfile
from pathlib import Path
def eligible(cmdline,fstype,installed,completed):
    args=cmdline.split()
    return installed and not completed and fstype not in ('overlay','squashfs','tmpfs','') and not any(x=='boot=casper' or x=='boot=live' or x.startswith('live-media=') for x in args)
def atomic_json(path,data):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.frameos-',dir=path.parent)
    try:
        with os.fdopen(fd,'w') as stream:
            json.dump(data,stream,ensure_ascii=False,indent=2)
            stream.write('\n');stream.flush();os.fsync(stream.fileno())
        os.chmod(tmp,0o600)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
