import ast,pathlib,subprocess,unittest
R=pathlib.Path(__file__).resolve().parents[2]
class QA(unittest.TestCase):
 def test_python_sources(self):
  for p in (R/'build').rglob('*.py'):
   ast.parse(p.read_text(),filename=str(p))
 def test_shell_modules(self):
  for p in [*(R/'production/modules').glob('*.sh'),R/'production/tests/verify_rootfs.sh']:
   subprocess.run(['bash','-n',str(p)],check=True)
 def test_integration(self):
  s=(R/'build/production-v2.sh').read_text()
  self.assertLess(s.index('96-installation-engine.sh'),s.index('verify_rootfs.sh'))
  self.assertLess(s.index('verify_rootfs.sh'),s.index('inroot update-initramfs -u -k all'))
  self.assertIn('cancel-in-progress: false',(R/'.github/workflows/build.yml').read_text())
if __name__=='__main__':unittest.main()
