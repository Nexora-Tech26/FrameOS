import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Polish(unittest.TestCase):
 def test_shell(self):
  css=(ROOT/'frame-taskbar/stylesheet.css').read_text()
  self.assertIn('border-radius:14px;min-width:28px;min-height:28px',css)
  self.assertIn('frame-control-link-content,.frame-start-tile-content,.frame-menu-row {background-color:transparent',css)
  self.assertIn('radius>0&&corner===0',(ROOT/'frame-taskbar/glass.js').read_text())
 def test_orchis(self):
  self.assertIn('cat build/frame-gtk.css >> "$css"',(ROOT/'install-frameui-theme.sh').read_text())
  self.assertIn('border-radius:12px',(ROOT/'frame-gtk.css').read_text())
 def test_installer(self):
  p=ROOT/'installer/branding/frameos'
  self.assertIn('QPushButton:default {background:#1764e8',(p/'stylesheet.qss').read_text())
  self.assertIn('Installing FrameOS',(p/'show.qml').read_text())
  self.assertIn('/usr/bin/calamares',(ROOT/'launch-installer.sh').read_text())
if __name__=='__main__':unittest.main()
