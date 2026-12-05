import ast,pathlib,sys,unittest,tempfile
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from input_core import classify,parse_properties,inventory
class Input(unittest.TestCase):
 def test_classification(self):
  self.assertEqual(classify(parse_properties('ID_INPUT_TOUCHPAD=1\nID_INPUT_MOUSE=0\n')),['Touchpad'])
  self.assertEqual(classify({'ID_INPUT_KEYBOARD':'1','ID_INPUT_TOUCHSCREEN':'1'}),['Touchscreen','Keyboard'])
  self.assertEqual(classify({}),[])
 def test_empty(self):
  with tempfile.TemporaryDirectory() as d:self.assertEqual(inventory(pathlib.Path(d)),[])
 def test_sources(self):
  for n in ('input_core.py','input_panel.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  self.assertIn('55-input-intelligence.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
