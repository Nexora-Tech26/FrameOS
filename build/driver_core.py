"""Read-only PCI/USB hardware inventory; no driver installation side effects."""
from pathlib import Path
import subprocess
def read(p):
    try:return p.read_text().strip()
    except OSError:return ''
def driver(p):
    try:return (p/'driver').resolve(strict=True).name
    except OSError:return ''
def category(code):
    return {'03':'Graphics','02':'Network','04':'Multimedia','01':'Storage','0c':'Serial bus'}.get(code.removeprefix('0x')[:2],'Other')
def pci_inventory(root=Path('/sys/bus/pci/devices')):
    rows=[]
    for p in sorted(root.glob('*')):
        code=read(p/'class');kind=category(code)
        if kind=='Other':continue
        rows.append((p.name,kind,read(p/'vendor')+':'+read(p/'device'),driver(p)))
    return rows
def usb_inventory(root=Path('/sys/bus/usb/devices')):
    rows=[]
    for p in sorted(root.glob('*')):
        vid=read(p/'idVendor');pid=read(p/'idProduct')
        if not vid or not pid:continue
        rows.append((read(p/'product') or p.name,vid+':'+pid))
    return rows
def command(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=20)
        return (p.stdout.strip() or p.stderr.strip() or 'No output',p.returncode)
    except (OSError,subprocess.TimeoutExpired) as e:return (str(e),-1)
def report():
    import platform
    lines=['Kernel: '+platform.release()]
    root=Path('/sys/class/dmi/id')
    lines+=['System: '+read(root/'sys_vendor')+' '+read(root/'product_name'),'PCI devices:']
    lines.extend(f'{name} · {kind} · {ids} · {drv or "No bound driver"}' for name,kind,ids,drv in pci_inventory())
    lines+=['USB devices:']
    lines.extend(f'{name} · {ids}' for name,ids in usb_inventory())
    state,rc=command(['mokutil','--sb-state'])
    lines+=['Secure Boot: '+state if rc==0 else 'Secure Boot state unavailable']
    return '\n'.join(lines)
