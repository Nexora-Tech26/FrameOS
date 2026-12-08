"""Read-only toolkit inventory and exact installed theme pairing."""
from pathlib import Path
import shutil
import subprocess
import os
import re

THEMES=Path('/usr/share/themes')
def paired_theme(current,dark,root=THEMES):
    if not re.fullmatch(r'FrameUI[A-Za-z0-9_-]*',current) or not (root/current/'gtk-3.0/gtk.css').is_file():
        return current
    # Match the exact variant, not another size or color.
    if 'Dark' in current:
        light=current.replace('Dark','Light',1)
        candidates=[current] if dark else [light,current.replace('-Dark','',1)]
    elif 'Light' in current:
        candidates=[current.replace('Light','Dark',1)] if dark else [current]
    else:
        candidates=[current+'-Dark'] if dark else [current]
    return next((n for n in candidates if (root/n/'gtk-3.0/gtk.css').is_file()),current)

PACKAGES=('kvantum','qt5-style-kvantum','qt6-style-kvantum','adwaita-qt','adwaita-qt6','qgnomeplatform-qt5','qgnomeplatform-qt6','qt5ct','qt6ct','xdg-desktop-portal','xdg-desktop-portal-gnome','xdg-desktop-portal-gtk','wine','flatpak','libreoffice-gtk3')
def inventory():
    rows=[]
    for p in PACKAGES:
        try:
            r=subprocess.run(['dpkg-query','-W','-f=${Status}',p],capture_output=True,text=True,timeout=4)
            installed=r.returncode==0 and r.stdout.strip()=='install ok installed'
        except (OSError,subprocess.TimeoutExpired):installed=False
        rows.append((p,installed))
    return rows
def report():
    lines=['Installed toolkit integration packages:']
    lines.extend(p+': '+('installed' if ok else 'not installed') for p,ok in inventory())
    lines+=['','Session: '+os.environ.get('XDG_SESSION_TYPE','unknown'),
            'QT_QPA_PLATFORMTHEME: '+os.environ.get('QT_QPA_PLATFORMTHEME','not forced'),
            'GTK_THEME: '+os.environ.get('GTK_THEME','not forced'),
            'QT_QPA_PLATFORM: '+os.environ.get('QT_QPA_PLATFORM','automatic'),
            'Wayland socket: '+('available' if os.environ.get('WAYLAND_DISPLAY') else 'not advertised'),
            'Electron Ozone hint: '+os.environ.get('ELECTRON_OZONE_PLATFORM_HINT','not forced'),
            'Flatpak: '+('available' if shutil.which('flatpak') else 'not installed'),
            'Third-party applications may use their own appearance.']
    return '\n'.join(lines)
