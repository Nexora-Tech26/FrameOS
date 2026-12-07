import ast,pathlib,sys,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from power_core import battery_health,batteries,temperatures
class Power(unittest.TestCase):
 def test_health(self):
  self.assertEqual(battery_health(45,50),90)
  self.assertIsNone(battery_health(45,0))
  self.assertIsNone(battery_health(None,50))
 def test_inventory(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d);p=root/'BAT0';p.mkdir()
   for k,v in {'type':'Battery','capacity':'75','energy_full':'45000','energy_full_design':'50000','status':'Discharging'}.items():(p/k).write_text(v)
   self.assertEqual(batteries(root)[0]['health'],90)
   z=root/'thermal_zone0';z.mkdir();(z/'temp').write_text('42000');(z/'type').write_text('cpu')
   self.assertEqual(temperatures(root),[('cpu',42)])
 def test_source(self):
  for n in ('power_core.py','power_panel.py','frame-settings.py'):ast.parse((R/'build'/n).read_text())
  self.assertIn('70-power-intelligence.sh',(R/'build/production-v2.sh').read_text())
  s=(R/'build/frame-taskbar/system.js').read_text()
  for name in ('org.freedesktop.UPower.PowerProfiles','net.hadess.PowerProfiles'):self.assertIn(name,s)
if __name__=='__main__':unittest.main()
