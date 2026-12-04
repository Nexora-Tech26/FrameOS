import pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class MinimalApps(unittest.TestCase):
 def test_shared_css(self):
  self.assertIn('frame-app.css',(ROOT/'frameui.py').read_text())
  self.assertIn('frame-app.css',(ROOT/'part41.sh').read_text())
 def test_installer(self):
  css=(ROOT/'installer/branding/frameos/stylesheet.qss').read_text()
  for selector in ('QPushButton:disabled','QLineEdit:focus','QTableView','QProgressBar::chunk'):
   self.assertIn(selector,css)
 def test_notification_controls(self):
  src=(ROOT/'frame-taskbar/notifications.js').read_text()
  self.assertIn('Clear all notifications',src)
  self.assertIn('Math.ceil((offset+total)/7)',src)
if __name__=='__main__':unittest.main()
