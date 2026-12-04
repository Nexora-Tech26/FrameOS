import ast,pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Palette(unittest.TestCase):
 def test_python(self):
  p=(ROOT/'frameui.py').read_text();ast.parse(p)
  for token in ('#18191d','#f2f3f6','#0057d9','get_high_contrast','notify::dark'):self.assertIn(token,p)
 def test_shell(self):
  self.assertIn("249,249,252':'31,32,38",(ROOT/'frame-taskbar/glass.js').read_text())
  self.assertIn('#dbe8ff',(ROOT/'frame-taskbar/stylesheet.css').read_text())
if __name__=='__main__':unittest.main()
