#!/usr/bin/python3
import subprocess,pathlib
from update_core import packages
if not pathlib.Path('/run/casper').exists():
 try:
  rows=packages()
  if rows:subprocess.run(['notify-send','FrameOS updates',str(len(rows))+' package updates available in the local index. Open Frame Update Center.'],check=False)
 except Exception:pass
