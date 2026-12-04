import ast,pathlib,unittest
ROOT=pathlib.Path(__file__).parent
class Polish(unittest.TestCase):
 def test_python(self):
  for name in ('frame-settings.py','native_style.py','frameui.py'):ast.parse((ROOT/name).read_text())
 def test_effect_lifecycle(self):
  s=(ROOT/'frame-taskbar/glass.js').read_text()
  self.assertIn('actor.visible&&radius>0',s);self.assertIn('actor.disconnect(visibility)',s)
 def test_focus(self):
  s=(ROOT/'frame-taskbar/extension.js').read_text();self.assertIn('_syncActiveApp()',s);self.assertIn('this._appButtons.set(id,b)',s)
if __name__=='__main__':unittest.main()
