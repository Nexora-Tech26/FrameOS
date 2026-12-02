import unittest,ast,pathlib
class Files(unittest.TestCase):
 def test_context_routes(self):
  p=pathlib.Path(__file__).with_name('frameos-nautilus.py')
  tree=ast.parse(p.read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='action_for')
  ns={'pathlib':pathlib};exec(compile(ast.Module(body=[fn],type_ignores=[]),str(p),'exec'),ns)
  for name,label in [('SETUP.EXE','Run with Wine'),('disk.DMG','Mount disk image'),('Test.app','Open macOS application'),('file.txt',None)]:
   self.assertEqual(ns['action_for'](name),label)
if __name__=='__main__':unittest.main()
