import ast,pathlib,sys,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from security_core import parse_setting
class Security(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(parse_setting('# test\nENABLED=yes\n','ENABLED'),'yes')
  self.assertEqual(parse_setting('IPV6="yes"','IPV6'),'yes')
  self.assertIsNone(parse_setting(None,'ENABLED'))
 def test_policy(self):
  s=(R/'production/modules/90-production-security.sh').read_text()
  for token in ('DEFAULT_INPUT_POLICY="DROP"','DEFAULT_OUTPUT_POLICY="ACCEPT"','IPV6=yes','enable ufw.service apparmor.service'):self.assertIn(token,s)
  self.assertNotIn('chroot "$root" ufw enable',s)
  a=(R/'production/config/99-frameos-authentication').read_text()
  for k in ('Acquire::AllowInsecureRepositories','Acquire::AllowDowngradeToInsecureRepositories','APT::Get::AllowUnauthenticated'):self.assertIn(k+' "false"',a)
 def test_source(self):
  for n in ('security_core.py','security_panel.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  self.assertIn('90-production-security.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
