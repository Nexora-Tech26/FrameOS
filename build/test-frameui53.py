import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Design(unittest.TestCase):
 def test_layout(self):
  css=(ROOT/'frame-app.css').read_text()
  self.assertIn('.frame-window {padding:0',css)
  self.assertIn('headerbar windowcontrols',css)
  self.assertNotIn('.frame-sidebar-bubble',css)
  settings=(ROOT/'frame-settings.py').read_text()
  for marker in ('Adw.OverlaySplitView','root.set_sidebar(side)','root.set_content(content)','split_content(w,root)'):
   self.assertIn(marker,settings)
 def test_install(self):
  self.assertIn('Orchis-theme.git',(ROOT/'install-frameui-theme.sh').read_text())
  self.assertIn('install-frameui-theme.sh',(ROOT/'part53.sh').read_text())
if __name__=='__main__':unittest.main()
