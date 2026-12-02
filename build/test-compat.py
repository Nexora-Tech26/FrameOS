import unittest
from compat_core import diagnose,PROFILES
class Diagnostics(unittest.TestCase):
 def test_vc(self):self.assertTrue(diagnose('missing vcruntime140.dll'))
 def test_net(self):self.assertTrue(diagnose('missing mscoree.dll'))
 def test_empty(self):self.assertEqual(diagnose(''),[])
 def test_profiles(self):self.assertEqual(PROFILES['Standard'],{})
if __name__=='__main__':unittest.main()
