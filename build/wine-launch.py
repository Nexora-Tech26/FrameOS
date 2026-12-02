#!/usr/bin/python3
import sys,os,subprocess
from wine_apps import target,env,prefix,BASE,key
try:
 if os.getuid()==0:raise ValueError('Wine must not run as root')
 name,relative=sys.argv[1:];p=target(name,relative)
 logs=BASE/'logs';logs.mkdir(parents=True,exist_ok=True)
 with (logs/(key(name,relative)+'.log')).open('wb') as log:
  rc=subprocess.run(['wine',str(p)],cwd=p.parent,env=env(name,relative),stdout=log,stderr=subprocess.STDOUT).returncode
 if rc:raise RuntimeError('Wine exited with code '+str(rc)+'. Log: '+str(logs/(key(name,relative)+'.log')))
except Exception as e:
 subprocess.run(['zenity','--error','--title=FrameOS Wine','--text='+str(e)])
