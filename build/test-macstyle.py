import pathlib,unittest
R=pathlib.Path(__file__).parent
class MacStyle(unittest.TestCase):
 def test_upstream(self):
  self.assertIn('--tweaks macos',(R/'install-frameui-theme.sh').read_text())
  self.assertIn("button-layout=':minimize,maximize,close'",(R/'production-v2.sh').read_text())
 def test_gtk4(self):
  for file in ('frame-app.css','frame-gtk4-bubbles.css'):
   s=(R/file).read_text()
   for value in ('#ff5f57','#febc2e','#28c840','windowcontrols','border-radius:50%','min-width:12px;min-height:12px','-gtk-icon-size:8px'):self.assertIn(value,s)
if __name__=='__main__':unittest.main()
