import ast,pathlib,sys,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from framesetup_core import live,disks
class Setup(unittest.TestCase):
 def test_live(self):
  self.assertTrue(live('quiet boot=casper splash'));self.assertFalse(live('quiet root=/dev/sda'))
 def test_disks(self):
  data=disks('{"blockdevices":[{"type":"disk","path":"/dev/sda","size":1000,"ro":false,"rm":true},{"type":"part","path":"/dev/sda1"}]}')
  self.assertEqual(len(data),1);self.assertTrue(data[0]['removable'])
 def test_source(self):
  for n in ('framesetup.py','framesetup_core.py'):ast.parse((R/'build'/n).read_text())
  s=(R/'production/modules/95-framesetup.sh').read_text()
  self.assertIn('frameos-install-legacy',s);self.assertIn('frameos-install"',s)
if __name__=='__main__':unittest.main()
