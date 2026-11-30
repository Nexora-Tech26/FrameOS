#!/usr/bin/python3
import pathlib,sys,shutil,re,xml.etree.ElementTree as ET
root=pathlib.Path(sys.argv[1])
assets=pathlib.Path("build/window-icons")
names={"close":"close","maximize":"maximize","restore":"restore","minimize":"minimize"}
for variant in ("Dark","Light"):
    for toolkit in ("gtk-3.0","gtk-4.0"):
        folder=root/"usr/share/themes"/("Frame-GTK-"+variant)/toolkit
        if not folder.is_dir(): continue
        dest=folder/"frame-controls";dest.mkdir(exist_ok=True)
        for file in assets.glob("*.svg"):
            ET.parse(file);shutil.copy2(file,dest/file.name)
        css=folder/"gtk.css"
        rules=["/* FrameOS actual window icon assets */"]
        for action in names:
            selector=f"windowcontrols button.{action}, headerbar button.titlebutton.{action}, .titlebar button.titlebutton.{action}"
            rules.append(f'{selector} {{ background-image: url("frame-controls/{action}.svg"); background-repeat: no-repeat; background-position: center; background-size: 13px 13px; }}')
            rules.append(", ".join(x.strip()+" image" for x in selector.split(","))+" { opacity: 0; }")
        rules.append("windowcontrols button, headerbar button.titlebutton { background-color: transparent; }")
        rules.append('windowcontrols, headerbar windowcontrols { background-color: #c9cdd4; border-radius: 999px; padding: 2px 3px; }')
        rules.append('windowcontrols button.close:hover, headerbar button.titlebutton.close:hover { background-color: #e1b1b7; }')
        # GTK3 Orchis sometimes supplies its own titlebutton asset for each state.
        # Repeat selectors for hover and active to keep the new artwork.
        for action in names:
            selectors=[f"windowcontrols button.{action}", f"headerbar button.titlebutton.{action}",f".titlebar button.titlebutton.{action}"]
            rules.append(", ".join(x+state for x in selectors for state in (":hover",":active",":backdrop"))+f' {{ background-image: url("frame-controls/{action}.svg"); }}')
        with css.open("a") as out: out.write("\n"+"\n".join(rules)+"\n")
# Apply the same complete theme and relative SVG paths to new GTK4 user configs.
src=root/"usr/share/themes/Frame-GTK-Dark/gtk-4.0"
dst=root/"etc/skel/.config/gtk-4.0"
shutil.copytree(src,dst,dirs_exist_ok=True)
print("FrameOS window SVG assets installed for GTK3 and GTK4")
