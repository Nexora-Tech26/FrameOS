#!/usr/bin/python3
import argparse,json,os,pathlib,re,time,tempfile
p=argparse.ArgumentParser(description='Publish a live activity to FrameOS')
p.add_argument('id');p.add_argument('--clear',action='store_true');p.add_argument('--label');p.add_argument('--kind',choices=['timer','stopwatch','download','upload','build','recording','call','task'],default='task');p.add_argument('--detail',default='');p.add_argument('--ttl',type=int,default=120);p.add_argument('--seconds',type=int);p.add_argument('--elapsed',type=int);p.add_argument('--progress',type=float)
a=p.parse_args()
if not re.fullmatch(r'[A-Za-z0-9._-]{1,80}',a.id) or a.id in ('.','..'):p.error('invalid id')
runtime=os.environ.get('XDG_RUNTIME_DIR')
if not runtime:p.error('XDG_RUNTIME_DIR not set')
d=pathlib.Path(runtime)/'frameos-activities';d.mkdir(mode=0o700,exist_ok=True)
if d.is_symlink() or d.stat().st_uid!=os.getuid():p.error('unsafe activity directory')
target=d/(a.id+'.json')
if a.clear:target.unlink(missing_ok=True);raise SystemExit(0)
if not a.label:p.error('--label required')
now=time.time();record={'label':a.label[:60],'kind':a.kind,'detail':a.detail[:80],'expires':now+max(1,min(86400,a.ttl))}
if a.seconds is not None:record['deadline']=now+max(0,a.seconds)
if a.elapsed is not None:record['started']=now-max(0,a.elapsed)
if a.progress is not None:record['progress']=a.progress
fd,path=tempfile.mkstemp(dir=d)
try:
 with os.fdopen(fd,'w') as f:json.dump(record,f)
 os.replace(path,target)
finally:
 if os.path.exists(path):os.unlink(path)
