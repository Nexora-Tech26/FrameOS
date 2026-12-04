import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Recovery(unittest.TestCase):
 def test_core(self):
  s=(ROOT/'frame-taskbar/extension.js').read_text()
  self.assertNotIn('_strut',s)
  self.assertNotIn('window-glass.js',s)
  self.assertIn('addChrome(this._bar,{affectsStruts:true',s)
  self.assertIn('m.y+m.height-h-inset-6',s)
  self.assertIn('set_size(w,h+inset+6)',s)
if __name__=='__main__':unittest.main()
