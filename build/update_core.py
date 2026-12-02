import os,pathlib,re,subprocess
def command(args,timeout=60):
 p=subprocess.run(args,capture_output=True,text=True,timeout=timeout,env=dict(os.environ,LC_ALL='C'))
 if p.returncode:raise RuntimeError((p.stderr or p.stdout or 'Command failed')[-3000:])
 return p.stdout
def parse_apt(text):
 rows=[]
 for line in text.splitlines():
  m=re.match(r'^Inst (\S+) (?:\[([^]]+)\] )?\((\S+)(.*)\)$',line)
  if m:rows.append((m[1],m[2] or '',m[3], 'security' in m[4].lower()))
 return rows
def packages():return parse_apt(command(['apt-get','-s','upgrade','--with-new-pkgs']))
def flatpaks(scope='--user'):
 return command(['flatpak','remote-ls',scope,'--updates','--columns=application,version,origin'],120).strip()
def history():
 p=pathlib.Path('/var/log/apt/history.log')
 try:
  with p.open('rb') as stream:
   stream.seek(max(0,p.stat().st_size-16000));return stream.read().decode('utf-8','replace')
 except OSError:return 'APT history unavailable.'
def version():
 try:return pathlib.Path('/etc/frameos-build').read_text().strip()
 except OSError:return 'Unknown'
