import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Design(unittest.TestCase):
 def test_layout(self):
  css=(ROOT/'frame-app.css').read_text()
  self.assertIn('.frame-window {padding:0',css)
  self.assertIn('headerbar windowcontrols',css)
  self.assertNotIn('.frame-sidebar-bubble',css)
  self.assertIn('spacing=0',(ROOT/'frame-settings.py').read_text())
 def test_install(self):
  self.assertIn('Orchis-theme.git',(ROOT/'install-frameui-theme.sh').read_text())
  self.assertIn('install-frameui-theme.sh',(ROOT/'part53.sh').read_text())
if __name__=='__main__':unittest.main()
