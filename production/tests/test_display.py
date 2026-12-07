import ast,pathlib,sys,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from display_core import merge_feature,scale_label
class Display(unittest.TestCase):
 def test_merge(self):
  feature='scale-monitor-framebuffer'
  self.assertEqual(merge_feature(['other'],feature,True,[feature]),['other',feature])
  self.assertEqual(merge_feature(['other',feature],feature,False,[feature]),['other'])
  self.assertEqual(merge_feature([feature],feature,True,[feature]),[feature])
  with self.assertRaises(ValueError):merge_feature([],feature,True,[])
 def test_scale(self):
  self.assertEqual(scale_label(1.25),'125%')
 def test_sources(self):
  for name in ('display_core.py','display_panel.py','frame-settings.py'):
   ast.parse((R/'build'/name).read_text())
  self.assertIn('40-display-engine.sh',(R/'build/production-v2.sh').read_text())
if __name__=='__main__':unittest.main()
