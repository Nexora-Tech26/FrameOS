#!/usr/bin/python3
"""Manage only FrameOS's own marked GTK CSS import, preserving user CSS."""
import os,pathlib,sys,tempfile
CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME') or pathlib.Path.home()/'.config')
MARK='/* FrameOS managed native style */'
IMPORT='@import url("file:///usr/share/frameos/frame-gtk.css");'
BLOCK=MARK+'\n'+IMPORT+'\n'
GTK4_IMPORT='@import url("file:///usr/share/frameos/frame-gtk4-bubbles.css");\n'
def block_for(p):return BLOCK+(GTK4_IMPORT if p.parent.name=='gtk-4.0' else '')
def paths():return [CONFIG/v/'gtk.css' for v in ('gtk-3.0','gtk-4.0')]
def enabled():
 try:return all(p.is_file() and not p.is_symlink() and block_for(p) in p.read_text() for p in paths())
 except (OSError,UnicodeError):return False
def configure(active):
 for p in paths():
  if p.is_symlink():raise OSError('Custom CSS is a symlink; edit it manually: '+str(p))
 for p in paths():
  if not p.exists() and not active:continue
  p.parent.mkdir(parents=True,exist_ok=True)
  old=p.read_text() if p.exists() else ''
  clean=old.replace(BLOCK+GTK4_IMPORT,'').replace(BLOCK,'')
  new=block_for(p)+clean if active else clean
  if old==new:continue
  fd,tmp=tempfile.mkstemp(prefix='.frame-css-',dir=p.parent)
  try:
   with os.fdopen(fd,'w') as stream:stream.write(new)
   os.replace(tmp,p)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
def first_run():
 marker=CONFIG/'frameos'/'native-style-initialized'
 if marker.exists():
  # Migrate only users who already enabled the previous managed overlay.
  if all(p.is_file() and not p.is_symlink() and BLOCK in p.read_text() for p in paths()):configure(True)
  return
 # Respect existing custom style files. New installations get the overlay.
 if not any(p.exists() or p.is_symlink() for p in paths()):configure(True)
 marker.parent.mkdir(parents=True,exist_ok=True);marker.touch()
if __name__=='__main__':
 try:
  if '--first-run' in sys.argv:first_run()
  elif '--enable' in sys.argv:configure(True)
  elif '--disable' in sys.argv:configure(False)
  else:raise SystemExit('Use --first-run, --enable or --disable')
 except OSError as e:print(e,file=sys.stderr);raise SystemExit(1)
