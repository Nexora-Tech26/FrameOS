import ast,pathlib,sys,unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from application_core import remotes,enable_flathub,FLATHUB
class Platform(unittest.TestCase):
 def test_existing(self):
  with patch('application_core.run',return_value=(0,'flathub\thttps://example.invalid','')) as run:
   self.assertEqual(enable_flathub()[0],0);self.assertEqual(run.call_count,1)
 def test_add(self):
  with patch('application_core.run',side_effect=[(0,'',''),(0,'','')]) as run:
   self.assertEqual(enable_flathub()[0],0)
   run.assert_called_with(['flatpak','remote-add','--user','--if-not-exists','flathub',FLATHUB],timeout=120)
 def test_failure(self):
  with patch('application_core.run',return_value=(1,'','error')) as run:
   self.assertEqual(enable_flathub(),(1,'error'));self.assertEqual(run.call_count,1)
  with self.assertRaises(ValueError):remotes('bad')
 def test_source(self):
  for n in ('application_core.py','application_panel.py','linux-apps.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  self.assertIn('85-application-platform.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
