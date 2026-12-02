import unittest,pathlib
ROOT=pathlib.Path(__file__).parent
class Stabilization(unittest.TestCase):
 def test_welcome(self):
  for name in ('welcome-live.py','welcome.desktop','installer/branding/frameos/branding.desc'):
   text=(ROOT/name).read_text().lower()
   self.assertNotIn('(experimental)',text);self.assertNotIn('(development)',text)
 def test_installer(self):
  for name in ('settings.conf','modules/mount.conf','modules/preflight.conf','branding/frameos/stylesheet.qss'):
   self.assertTrue((ROOT/'installer'/name).is_file(),name)
if __name__=='__main__':unittest.main()
