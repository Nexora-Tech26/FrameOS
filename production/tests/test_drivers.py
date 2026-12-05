import ast,pathlib,sys,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from driver_core import category,pci_inventory,usb_inventory
class Drivers(unittest.TestCase):
 def test_categories(self):
  self.assertEqual(category('0x030000'),'Graphics')
  self.assertEqual(category('0x028000'),'Network')
 def test_inventory(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d);p=root/'0000:01:00.0';p.mkdir()
   for k,v in {'class':'0x030000','vendor':'0x10de','device':'0x1234'}.items():(p/k).write_text(v)
   self.assertEqual(pci_inventory(root)[0][1],'Graphics')
   self.assertEqual(pci_inventory(root)[0][3],'')
   self.assertEqual(usb_inventory(root),[])
 def test_source(self):
  for n in ('driver_core.py','driver_panel.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  self.assertIn('75-universal-drivers.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
