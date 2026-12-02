import unittest,tempfile,pathlib
import wine_apps as w
class Apps(unittest.TestCase):
 def test_prefix_and_scan(self):
  old=w.BASE
  with tempfile.TemporaryDirectory() as d:
   try:
    w.BASE=pathlib.Path(d)
    p=w.prefix('test')/'drive_c/Program Files/Example';p.mkdir(parents=True);(p/'app.exe').touch();(p/'uninstall.exe').touch()
    self.assertEqual(w.scan('test'),['Program Files/Example/app.exe'])
    self.assertIn('test',w.prefixes())
    with self.assertRaises(ValueError):w.prefix('../escape')
    with self.assertRaises(ValueError):w.target('test','../../outside.exe')
   finally:w.BASE=old
 def test_key(self):self.assertNotEqual(w.key('a','x.exe'),w.key('b','x.exe'))
if __name__=='__main__':unittest.main()
