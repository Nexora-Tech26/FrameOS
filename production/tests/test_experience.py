import ast,pathlib,unittest
R=pathlib.Path(__file__).resolve().parents[2]/'build'
class Experience(unittest.TestCase):
 def test_responsive_settings(self):
  s=(R/'frame-settings.py').read_text();ast.parse(s)
  for marker in ('Adw.OverlaySplitView','Adw.Breakpoint','max-width: 720sp','GObject.BindingFlags','set_sidebar','set_content','split_content(w,root)'):
   self.assertIn(marker,s)
 def test_icon_wrap(self):
  s=(R/'frameicons_panel.py').read_text();ast.parse(s);self.assertIn('Gtk.FlowBox',s)
 def test_refresh(self):
  s=(R/'image-manager.py').read_text();ast.parse(s);self.assertIn('generation!=self.generation',s)
 def test_prefix(self):
  s=(R/'app-manager.py').read_text();ast.parse(s);self.assertIn('i>=len(self.names)',s)
if __name__=='__main__':unittest.main()
