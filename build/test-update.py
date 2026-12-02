import unittest
from update_core import parse_apt
class Updates(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(parse_apt('Inst foo [1.0] (2.0 Ubuntu:security [amd64])'),[('foo','1.0','2.0',True)])
 def test_empty(self):self.assertEqual(parse_apt('Reading package lists...'),[])
if __name__=='__main__':unittest.main()
