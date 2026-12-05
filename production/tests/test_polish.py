import pathlib,unittest
R=pathlib.Path(__file__).resolve().parents[2]
class Polish(unittest.TestCase):
 def test_window_layout(self):
  self.assertIn("button-layout=':minimize,maximize,close'",(R/'build/production-v2.sh').read_text())
 def test_glass_guard(self):
  s=(R/'build/frame-taskbar/glass.js').read_text()
  self.assertIn('radius>0&&corner===0',s)
  self.assertIn('Math.max(requestedAlpha,0.84)',s)
 def test_controls(self):
  for p in ('frame-app.css','frame-gtk4-bubbles.css'):
   s=(R/'build'/p).read_text()
   for marker in ('min-width:12px;min-height:12px','-gtk-icon-size:8px',':focus-visible',':backdrop',':disabled'):
    self.assertIn(marker,s)
if __name__=='__main__':unittest.main()
