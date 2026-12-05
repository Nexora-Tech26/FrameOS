import ast,pathlib,sys,unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from media_core import parse_devices,set_default,snapshot
class Media(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(parse_devices('[{"name":"alsa_output.test","description":"Speakers","state":"RUNNING"}]')[0]['description'],'Speakers')
  with self.assertRaises(ValueError):parse_devices('{}')
 def test_default(self):
  with patch('media_core.run',return_value=(0,'')) as run:
   self.assertEqual(set_default('sink','alsa_output.test'),(True,''))
   run.assert_called_once_with(['pactl','set-default-sink','alsa_output.test'])
  for kind,name in [('invalid','device'),('sink','--help'),('source','')]:
   with self.assertRaises(ValueError):set_default(kind,name)
 def test_unavailable(self):
  with patch('media_core.run',return_value=(-1,'Unavailable')):
   _,devices,defaults=snapshot()
   self.assertFalse(devices['sinks']['ok']);self.assertEqual(defaults['source'],'')
 def test_source(self):
  for n in ('media_core.py','media_panel.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  self.assertIn('80-media-engine.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
