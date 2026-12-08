import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Recovery(unittest.TestCase):
 def test_core(self):
  s=(ROOT/'frame-taskbar/extension.js').read_text()
  g=(ROOT/'frame-taskbar/geometry.js').read_text()
  self.assertNotIn('_strut',s)
  self.assertNotIn('window-glass.js',s)
  self.assertIn('addChrome(this._bar,{affectsStruts:true',s)
  self.assertIn('barGeometry(m,this._layout,this._list.get_n_children())',s)
  self.assertIn('set_size(gbar.width,gbar.height)',s)
  self.assertIn('set_position(gbar.x,gbar.y)',s)
  self.assertIn('height=Math.min(mh,contentHeight+inset+6)',g)
  self.assertIn('y:m.y+mh-height',g)
if __name__=='__main__':unittest.main()
