import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Minimal(unittest.TestCase):
 def test_control(self):
  code=(ROOT/'frame-taskbar/system.js').read_text()
  self.assertNotIn('const maintenance=',code)
  self.assertIn("['frameos-settings']",code)
 def test_settings(self):
  code=(ROOT/'frame-settings.py').read_text()
  self.assertIn('Adw.ExpanderRow',code)
  self.assertIn('Adw.ComboRow',code)
 def test_shell_css_scope(self):
  css=(ROOT/'frame-taskbar/stylesheet.css').read_text()
  self.assertNotIn('.popup-menu-content',css)
  self.assertNotIn('.quick-settings',css)
if __name__=='__main__':unittest.main()
