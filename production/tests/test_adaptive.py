import ast,pathlib,sys,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from adaptive_core import choose
class Adaptive(unittest.TestCase):
 def test_auto(self):
  self.assertEqual(choose('auto',4,4),'efficiency')
  self.assertEqual(choose('auto',8,2),'efficiency')
  self.assertEqual(choose('auto',8,4),'balanced')
  self.assertEqual(choose('auto',32,12),'performance')
  self.assertEqual(choose('auto',32,12,True),'efficiency')
  self.assertEqual(choose('auto',None,None),'balanced')
 def test_manual(self):
  for mode in ('efficiency','balanced','performance'):self.assertEqual(choose(mode,4,2,True),mode)
 def test_source(self):
  for name in ('adaptive.py','adaptive_panel.py','adaptive_core.py','frame-settings.py'):ast.parse((R/'build'/name).read_text())
  self.assertIn('ui-effective-profile',(R/'build/frame-taskbar/glass.js').read_text())
if __name__=='__main__':unittest.main()
