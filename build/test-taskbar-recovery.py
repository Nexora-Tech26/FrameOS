import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Recovery(unittest.TestCase):
 def test_isolation(self):
  s=(ROOT/'frame-taskbar/extension.js').read_text()
  self.assertNotIn("import {WindowGlass}",s)
  self.assertIn("import('./window-glass.js')",s)
  self.assertIn('addChrome(this._bar,{affectsStruts:true',s)
  self.assertIn('FRAME_TASKBAR_CORE_ERROR',s)
 def test_safe_glass(self):
  s=(ROOT/'frame-taskbar/window-glass.js').read_text()
  self.assertIn('radius=0;',s)
  self.assertNotIn("this.watch(global.display,'restacked'",s)
if __name__=='__main__':unittest.main()
