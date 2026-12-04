import itertools,pathlib,tempfile,unittest,xml.etree.ElementTree as ET
import frameicons as fi
class Icons(unittest.TestCase):
 def test_variants(self):
  names={fi.theme_name(*v) for v in itertools.product(fi.SHAPES,fi.BACKGROUNDS,fi.DEPTHS)}
  self.assertEqual(len(names),24)
  for v in itertools.product(fi.SHAPES,fi.BACKGROUNDS,fi.DEPTHS):ET.fromstring(fi.svg('org.example.App',b'test',*v))
 def test_symbolic_exclusion(self):
  with tempfile.TemporaryDirectory() as d:
   t=pathlib.Path(d);p=t/'scalable/apps';p.mkdir(parents=True)
   (t/'index.theme').write_text('[Icon Theme]\nDirectories=scalable/apps\n[scalable/apps]\nContext=Applications\n')
   for n in ('app.svg','app-symbolic.svg'):(p/n).touch()
   self.assertEqual(set(fi.collect([t])),{'app'})
 def test_no_background(self):
  s=fi.svg('app',b'png','Circle','None','Soft')
  self.assertNotIn('<path',s)
if __name__=='__main__':unittest.main()
