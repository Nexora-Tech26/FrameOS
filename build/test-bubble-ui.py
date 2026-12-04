import ast,pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class BubbleUI(unittest.TestCase):
 def test_window_content(self):
  for name in ('frame-settings','theme-studio','workspace','modes','update-center','recovery-center','compat-center','app-manager','image-manager','welcome-live'):
   source=(ROOT/(name+'.py')).read_text();ast.parse(source)
   self.assertIn('split_content(w,root)' if name=='frame-settings' else 'window_content(w,root)',source,name)
 def test_native_controls(self):
  css=(ROOT/'frame-app.css').read_text()
  self.assertIn('headerbar windowcontrols',css)
  self.assertIn('@view_bg_color',css)
  self.assertIn('frame-window-content > headerbar',css)
if __name__=='__main__':unittest.main()
