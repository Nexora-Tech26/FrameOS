import ast,pathlib,unittest,xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).parent
class Experience(unittest.TestCase):
 def test_settings_sections(self):
  tree=ast.parse((ROOT/'frame-settings.py').read_text())
  sections=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SECTIONS' for t in n.targets))
  self.assertEqual(len(sections),len({x[0] for x in sections}))
  self.assertTrue({'Appearance','Recovery','Updates','Applications'}.issubset({x[0] for x in sections}))
 def test_brand(self):
  ET.parse(ROOT/'frame-lock-wallpaper.svg')
  self.assertNotIn('(Development)',(ROOT/'configure-live.sh').read_text())
if __name__=='__main__':unittest.main()
