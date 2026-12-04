import ast,pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Palette(unittest.TestCase):
 def test_python(self):
  p=(ROOT/'frameui.py').read_text();ast.parse(p)
  for token in ('#1c1d22','#f0f1f5','#1764e8','get_high_contrast','notify::dark'):self.assertIn(token,p)
 def test_shell(self):
  self.assertIn("240,241,245':'28,29,34",(ROOT/'frame-taskbar/glass.js').read_text())
  self.assertIn('#dbe8ff',(ROOT/'frame-taskbar/stylesheet.css').read_text())
if __name__=='__main__':unittest.main()
