#!/usr/bin/env python3
import gi
gi.require_version('GdkPixbuf','2.0')
from gi.repository import Gio, GLib, GdkPixbuf
from pathlib import Path
from collections import Counter
import colorsys

def sample(path):
    if not path.is_file() or path.stat().st_size > 64*1024*1024:
        raise ValueError('Unsupported wallpaper')
    p=GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path),64,64,True)
    data=p.get_pixels(); stride=p.get_rowstride(); n=p.get_n_channels()
    bins=Counter()
    for y in range(p.get_height()):
        for x in range(p.get_width()):
            i=y*stride+x*n
            if n==4 and data[i+3]<128: continue
            r,g,b=data[i:i+3]
            h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
            if s>=0.18 and 0.12<l<0.88:
                bins[int(h*24)%24]+=1
    if not bins: raise ValueError('No chromatic sample')
    h=(bins.most_common(1)[0][0]+0.5)/24
    return '#'+''.join(f'{round(c*255):02X}' for c in colorsys.hls_to_rgb(h,0.5,0.55))

def main():
    bg=Gio.Settings.new('org.gnome.desktop.background')
    ui=Gio.Settings.new('org.gnome.desktop.interface')
    frame=Gio.Settings.new('org.frameos.desktop')
    def refresh(*args):
        if not frame.get_boolean('adaptive-colors'): return
        try:
            key='picture-uri-dark' if ui.get_string('color-scheme')=='prefer-dark' else 'picture-uri'
            f=Gio.File.new_for_uri(bg.get_string(key))
            if not f.is_native() or not f.get_path(): return
            frame.set_string('adaptive-accent',sample(Path(f.get_path())))
        except Exception as exc:
            print('Frame Colors: preserving previous accent:',exc,flush=True)
    bg.connect('changed::picture-uri',refresh)
    bg.connect('changed::picture-uri-dark',refresh)
    ui.connect('changed::color-scheme',refresh)
    frame.connect('changed::adaptive-colors',refresh)
    refresh()
    GLib.MainLoop().run()
if __name__=='__main__': main()
