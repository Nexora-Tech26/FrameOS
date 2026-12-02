import importlib.util,pathlib,unittest
spec=importlib.util.spec_from_file_location('router',pathlib.Path(__file__).with_name('universal-open.py'))
router=importlib.util.module_from_spec(spec);spec.loader.exec_module(router)
class Routing(unittest.TestCase):
 def test_formats(self):
  for filename,expected in [('Setup.EXE','windows'),('x.msi','windows'),('x.DMG','image'),('x.iso','image'),('x.deb','deb'),('My App.AppImage','appimage'),('x.flatpak','flatpak'),('x.flatpakref','flatpak'),('x.apk','android'),('Example.app','mac'),('x.txt','unknown')]:
   with self.subTest(filename=filename):self.assertEqual(router.route(filename),expected)
if __name__=='__main__':unittest.main()
