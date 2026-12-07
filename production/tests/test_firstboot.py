import ast,pathlib,sys,tempfile,unittest,json
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from firstboot_core import eligible,atomic_json
class FirstBoot(unittest.TestCase):
 def test_guard(self):
  self.assertTrue(eligible('quiet splash','ext4',True,False))
  for cmd,fs,installed,done in [('boot=casper','ext4',True,False),('boot=live','ext4',True,False),('','overlay',True,False),('','ext4',False,False),('','ext4',True,True)]:
   self.assertFalse(eligible(cmd,fs,installed,done))
 def test_atomic(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'state.json';atomic_json(p,{'status':'collected'})
   self.assertEqual(json.loads(p.read_text()),{'status':'collected'})
   self.assertEqual(p.stat().st_mode & 0o777,0o600)
 def test_source(self):
  ast.parse((R/'build/hardware-firstboot.py').read_text())
  s=(R/'production/config/frameos-hardware-firstboot.service').read_text()
  for token in ('ConditionPathExists=','ConditionKernelCommandLine=!boot=casper','TimeoutStartSec=90','NoNewPrivileges=true'):self.assertIn(token,s)
  self.assertIn('78-smart-firstboot.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
