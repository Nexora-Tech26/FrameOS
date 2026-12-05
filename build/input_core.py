"""Read-only input inventory via udev metadata; never opens event devices."""
from pathlib import Path
import subprocess
TYPES={'ID_INPUT_TOUCHPAD':'Touchpad','ID_INPUT_TOUCHSCREEN':'Touchscreen','ID_INPUT_KEYBOARD':'Keyboard','ID_INPUT_MOUSE':'Mouse','ID_INPUT_TABLET':'Tablet','ID_INPUT_JOYSTICK':'Controller','ID_INPUT_POINTINGSTICK':'Pointing stick'}
def classify(properties):
    return [label for key,label in TYPES.items() if properties.get(key)=='1']
def parse_properties(text):
    return dict(line.split('=',1) for line in text.splitlines() if '=' in line)
def inventory(root=Path('/sys/class/input')):
    result=[]
    for event in sorted(root.glob('event*')):
        try:
            p=subprocess.run(['udevadm','info','--query=property','--path='+str(event.resolve())],capture_output=True,text=True,timeout=2)
            if p.returncode:continue
            props=parse_properties(p.stdout)
            types=classify(props)
            if not types:continue
            try:name=(event/'device/name').read_text().strip()
            except OSError:name=event.name
            result.append((name,', '.join(types)))
        except (OSError,subprocess.TimeoutExpired):continue
    return result
