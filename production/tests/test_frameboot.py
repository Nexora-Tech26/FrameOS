import pathlib,unittest,xml.etree.ElementTree as ET
R=pathlib.Path(__file__).resolve().parents[2]
class FrameBoot(unittest.TestCase):
 def test_live(self):
  s=(R/'production/config/frameboot-live.cfg').read_text()
  self.assertIn('set default=0',s);self.assertIn('set timeout=5',s)
  entries=s.split('menuentry ')[1:]
  self.assertEqual(len(entries),3)
  self.assertIn('quiet splash',entries[0]);self.assertNotIn('nomodeset',entries[0])
  self.assertIn('nomodeset',entries[2])
 def test_installed(self):
  s=(R/'production/config/99-frameboot.cfg').read_text()
  self.assertIn('GRUB_RECORDFAIL_TIMEOUT=15',s)
  self.assertNotIn('nomodeset',s)
  ET.parse(R/'production/config/frameboot-logo.svg')
 def test_order(self):
  s=(R/'build/production-v2.sh').read_text()
  self.assertLess(s.index('79-frameboot.sh'),s.index('inroot update-initramfs -u -k all'))
  self.assertIn('grub-script-check',s)
if __name__=='__main__':unittest.main()
