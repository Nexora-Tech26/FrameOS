import pathlib,tempfile,unittest
import native_style as ns
class NativeStyle(unittest.TestCase):
 def test_preserve(self):
  with tempfile.TemporaryDirectory() as d:
   ns.CONFIG=pathlib.Path(d)
   p=ns.paths()[0];p.parent.mkdir();p.write_text('button {color:red;}\n')
   ns.configure(True);ns.configure(True)
   self.assertEqual(p.read_text().count(ns.BLOCK),1)
   self.assertTrue(ns.enabled())
   ns.configure(False)
   self.assertEqual(p.read_text(),'button {color:red;}\n')
 def test_existing(self):
  with tempfile.TemporaryDirectory() as d:
   ns.CONFIG=pathlib.Path(d);p=ns.paths()[0];p.parent.mkdir();p.write_text('custom')
   ns.first_run();self.assertEqual(p.read_text(),'custom');self.assertFalse(ns.enabled())
if __name__=='__main__':unittest.main()
