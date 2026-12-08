import pathlib,sys,tempfile,unittest,ast
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from toolkit_core import paired_theme
class Toolkits(unittest.TestCase):
 def test_pairing(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d)
   for name in ('FrameUI-Light','FrameUI-Dark','Other'):
    p=root/name/'gtk-3.0';p.mkdir(parents=True);(p/'gtk.css').write_text('')
   self.assertEqual(paired_theme('FrameUI-Light',True,root),'FrameUI-Dark')
   self.assertEqual(paired_theme('FrameUI-Dark',False,root),'FrameUI-Light')
   self.assertEqual(paired_theme('Other',True,root),'Other')
   self.assertEqual(paired_theme('FrameUI-missing',True,root),'FrameUI-missing')
 def test_missing_and_invalid_pair(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d)
   p=root/'FrameUI-Light'/'gtk-3.0';p.mkdir(parents=True);(p/'gtk.css').write_text('')
   self.assertEqual(paired_theme('FrameUI-Light',True,root),'FrameUI-Light')
   self.assertEqual(paired_theme('FrameUI/../Other',True,root),'FrameUI/../Other')
 def test_source(self):
  for name in ('toolkit-sync.py','toolkit_core.py','frame-settings.py','theme-studio.py'):
   ast.parse((R/'build'/name).read_text())
  self.assertIn('30-toolkit-integration.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
