import itertools,pathlib,tempfile,unittest
import frameicons_preferences as p
import frameicons as engine
class Preferences(unittest.TestCase):
 def test_roundtrip(self):
  for v in itertools.product(p.SHAPES,p.BACKGROUNDS,p.DEPTHS):
   self.assertEqual(p.parse(p.name_for(*v)),v)
   self.assertEqual(p.name_for(*v),engine.theme_name(*v))
 def test_external(self):
  for n in ('Fluent','Adwaita','FrameIcons-../Dark-Soft','FrameIcons-Squircle-Dark'):self.assertIsNone(p.parse(n))
 def test_installed(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d);folder=root/p.name_for(*p.DEFAULT);folder.mkdir();(folder/'index.theme').touch()
   self.assertEqual(p.installed([root]),{p.DEFAULT})
if __name__=='__main__':unittest.main()
