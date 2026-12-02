import unittest,tempfile,pathlib
from unittest.mock import patch
import recovery_core as r
class Recovery(unittest.TestCase):
 def test_backup(self):
  with tempfile.TemporaryDirectory() as d,patch.object(r,'BACKUPS',pathlib.Path(d)),patch.object(r,'run',return_value='[desktop]\n'):
   p=r.backup();self.assertIn(p.name,r.list_backups());self.assertEqual(len(list(p.glob('*.ini'))),len(r.SECTIONS))
   with self.assertRaises(ValueError):r.restore('../escape')
   self.assertTrue(r.restore(p.name).exists())
if __name__=='__main__':unittest.main()
