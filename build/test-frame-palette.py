import ast,pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Palette(unittest.TestCase):
 def test_python(self):
  p=(ROOT/'frameui.py').read_text();ast.parse(p)
  for token in ('gtk_colors','get_high_contrast','notify::dark','oled-palette'):self.assertIn(token,p)
 def test_shell(self):
  glass=(ROOT/'frame-taskbar/glass.js').read_text()
  palette=(ROOT/'frame-taskbar/palette.js').read_text()
  self.assertIn("import {resolvePalette} from './palette.js'",glass)
  self.assertIn("resolvePalette(mode,this.settings.get_boolean('adaptive-colors'),this.settings.get_string('adaptive-accent'))",glass)
  self.assertIn('palette.surface',glass)
  self.assertIn('PALETTES[mode] ?? PALETTES.dark',palette)
  self.assertIn('if (!enabled ||',palette)
  self.assertIn('#dbe8ff',(ROOT/'frame-taskbar/stylesheet.css').read_text())
if __name__=='__main__':unittest.main()
