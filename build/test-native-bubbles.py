import pathlib,tempfile,unittest
import native_style as ns
class NativeBubbles(unittest.TestCase):
 def test_gtk4_migration(self):
  with tempfile.TemporaryDirectory() as d:
   ns.CONFIG=pathlib.Path(d)
   for p in ns.paths():
    p.parent.mkdir();p.write_text(ns.BLOCK+'/* user */\n')
   marker=ns.CONFIG/'frameos'/'native-style-initialized';marker.parent.mkdir();marker.touch()
   ns.first_run();self.assertTrue(ns.enabled())
   self.assertNotIn(ns.GTK4_IMPORT,ns.paths()[0].read_text())
   self.assertIn(ns.GTK4_IMPORT,ns.paths()[1].read_text())
   ns.configure(False)
   for p in ns.paths():self.assertEqual(p.read_text(),'/* user */\n')
if __name__=='__main__':unittest.main()
