import re,pathlib,unittest,xml.etree.ElementTree as ET
R=pathlib.Path(__file__).resolve().parents[2]
class FrameBoot(unittest.TestCase):
 def test_live(self):
  s=(R/'production/config/frameboot-live.cfg').read_text()
  self.assertIn('set default=0',s);self.assertIn('set timeout=5',s)
  entries=dict(re.findall(r'menuentry "([^"]+)"\s*\{([^}]+)\}',s))
  self.assertEqual(set(entries),{'Try FrameOS','FrameOS Safe Graphics','FrameOS Safe Desktop','FrameOS Recovery (text console)','UEFI Firmware Settings'})
  self.assertIn('quiet splash',entries['Try FrameOS'])
  self.assertNotIn('nomodeset',entries['Try FrameOS'])
  self.assertIn('nomodeset',entries['FrameOS Safe Graphics'])
  self.assertIn('frameos.safe',entries['FrameOS Safe Graphics'])
  self.assertIn('frameos.safe',entries['FrameOS Safe Desktop'])
  self.assertIn('systemd.unit=multi-user.target',entries['FrameOS Recovery (text console)'])
  self.assertIn('nomodeset',entries['FrameOS Recovery (text console)'])
  self.assertIn('fwsetup',entries['UEFI Firmware Settings'])
  self.assertIn('submenu "Advanced Options"',s)
  self.assertIn('if [ "$grub_platform" = "efi" ]; then',s)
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
