import ast,pathlib,sys,unittest,tempfile
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from hardware_core import identity,match_profile,family
class Hardware(unittest.TestCase):
 def test_exact(self):
  data={'sys_vendor':'Microsoft Corporation','product_name':'Surface Pro 4','product_version':'1','board_name':'board'}
  profile={'name':'test fixture','match':dict(data)}
  self.assertEqual(match_profile(data,[profile]),profile)
  self.assertIsNone(match_profile(dict(data,product_version='2'),[profile]))
  self.assertIsNone(match_profile(data,[{'match':{'sys_vendor':'Microsoft Corporation'}}]))
  self.assertEqual(family(data),'Microsoft Surface')
 def test_empty(self):
  with tempfile.TemporaryDirectory() as d:self.assertEqual(identity(pathlib.Path(d))['product_name'],'')
 def test_sources(self):
  for n in ('hardware_core.py','hardware_panel.py','hardware-detect.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  s=(R/'build/production-v2.sh').read_text()
  self.assertNotIn('bash build/install-frameicons.sh',s)
  self.assertIn('76-fluent-icons.sh',s)
  self.assertIn('77-hardware-intelligence.sh',s)
if __name__=='__main__':unittest.main()
