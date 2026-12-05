import ast,pathlib,sys,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from frame_dialog import dialog
APPS=('android-bridge','app-manager','compat-center','frame-settings','gaming-center','image-manager','layout-preview','linux-apps','mac-bridge','modes','recovery-center','theme-studio','update-center','welcome-live','windows-bridge','workspace')
class Native(unittest.TestCase):
 def test_apps(self):
  for app in APPS:
   s=(R/'build'/f'{app}.py').read_text()
   ast.parse(s)
   self.assertIn('Adw.Application',s,app)
   self.assertIn('require_version',s,app)
 def test_helpers(self):
  for app in ('universal-open','mount-image','frame_dialog'):
   s=(R/'build'/f'{app}.py').read_text()
   ast.parse(s)
   self.assertNotIn("'zenity'",s)
  with self.assertRaises(ValueError):dialog('invalid','test','test')
 def test_install(self):
  self.assertIn('build/frame_dialog.py',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
