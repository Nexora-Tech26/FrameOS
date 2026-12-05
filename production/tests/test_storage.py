import ast,pathlib,sys,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from storage_core import choose,schedulers,inventory
class Storage(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(choose('sda','1',['none','bfq','mq-deadline'],'ata'),'bfq')
  self.assertEqual(choose('sda','0',['none','mq-deadline'],'ata'),'mq-deadline')
  self.assertEqual(choose('nvme0n1','0',['none','mq-deadline'],'nvme'),'none')
  self.assertEqual(choose('sda','1',['none','mq-deadline'],'ata'),'mq-deadline')
  for name in ('dm-0','loop0','zram0','md0','sda1','vda','nvme0n1p1'):
   self.assertIsNone(choose(name,'0',['none'],'ata'))
  self.assertIsNone(choose('sda','0',['mq-deadline'],'usb'))
  self.assertIsNone(choose('sda','1',['none'],'ata'))
 def test_parse(self):
  self.assertEqual(schedulers('none [mq-deadline] bfq'),('mq-deadline',['none','mq-deadline','bfq']))
  with tempfile.TemporaryDirectory() as d:self.assertEqual(inventory(pathlib.Path(d)),[])
 def test_sources(self):
  for n in ('storage_core.py','storage-apply.py','storage_panel.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  self.assertIn('65-storage-engine.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
