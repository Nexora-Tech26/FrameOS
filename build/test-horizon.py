import pathlib,unittest,xml.etree.ElementTree as ET,configparser
ROOT=pathlib.Path(__file__).parent
class Horizon(unittest.TestCase):
 def test_assets(self):
  for name in ('horizon-dark.svg','horizon-light.svg','frameos-wordmark.svg','horizon-backgrounds.xml'):ET.parse(ROOT/name)
  for name in ('horizon-dark.svg','horizon-light.svg'):
   node=ET.parse(ROOT/name).getroot();self.assertEqual((node.attrib['width'],node.attrib['height']),('2520','1680'))
 def test_install(self):
  script=(ROOT/'part45.sh').read_text()
  for name in ('horizon-dark.svg','horizon-light.svg','horizon-backgrounds.xml','horizon-defaults.conf','frameos-wordmark.svg'):self.assertIn(name,script)
 def test_gdm(self):
  c=configparser.ConfigParser();c.read(ROOT/'gdm-branding.conf');self.assertIn('logo',c['org/gnome/login-screen'])
if __name__=='__main__':unittest.main()
