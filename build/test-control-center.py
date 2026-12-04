import pathlib,unittest
ROOT=pathlib.Path(__file__).parent/'frame-taskbar'
class Controls(unittest.TestCase):
 def test_bubbles(self):
  s=(ROOT/'extension.js').read_text();self.assertIn('a.set_height(48)',s);self.assertIn('this._sizeBubble(this._system.actor)',s)
 def test_controls(self):
  s=(ROOT/'system.js').read_text()
  for label in ('Wi-Fi networks','Bluetooth devices','Network & VPN','Display','Power settings','All settings'):self.assertIn(label,s)
  for panel in ('wifi','bluetooth','network','display','power'):self.assertIn("['gnome-control-center','"+panel+"']",s)
  self.assertIn('bodyScroll.set_child(body)',s)
if __name__=='__main__':unittest.main()
