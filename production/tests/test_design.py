import sys,unittest,tempfile,subprocess,json
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from frame_palette import gtk_colors
class Design(unittest.TestCase):
 def test_palettes(self):
  for mode in ('light','dark','oled'):
   colors=gtk_colors(mode)
   self.assertEqual(len(colors),16)
   self.assertTrue(all(x.startswith('#') for x in colors.values()))
  self.assertEqual(gtk_colors('oled')['window_bg_color'],'#000000')
 def test_generation(self):
  with tempfile.TemporaryDirectory() as d:
   subprocess.run([sys.executable,str(R/'production/design/generate.py'),d],check=True)
   self.assertIn('frame-oled',(Path(d)/'design-palette.css').read_text())
   self.assertIn('#000000',(Path(d)/'design-tokens.js').read_text())
if __name__=='__main__':unittest.main()
