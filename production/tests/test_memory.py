import ast,pathlib,sys,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from memory_core import size_mib,meminfo
class Memory(unittest.TestCase):
 def test_sizes(self):
  for ram,expected in [(4096,2048),(8192,4096),(16384,8192),(32768,8192),(65536,8192)]:self.assertEqual(size_mib(ram),expected)
  with self.assertRaises(ValueError):size_mib(0)
 def test_meminfo(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'meminfo';p.write_text('MemTotal: 4194304 kB\nMemAvailable: 1000 kB\n')
   self.assertEqual(meminfo(p)['MemTotal'],4194304)
 def test_config(self):
  s=(R/'production/config/60-frameos-zram.conf').read_text()
  for token in ('min(ram / 2, 8192)','compression-algorithm = zstd','swap-priority = 100'):self.assertIn(token,s)
  for n in ('memory_core.py','memory_panel.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
if __name__=='__main__':unittest.main()
