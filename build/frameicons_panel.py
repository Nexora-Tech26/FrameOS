"""Native GTK4 / libadwaita FrameIcons configurator."""
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gdk,Gio
from frameicons_preferences import SHAPES,BACKGROUNDS,DEPTHS,DEFAULT,name_for,parse,installed
PREVIEW=(
 ('Files',('org.gnome.Nautilus','system-file-manager','nautilus')),
 ('Settings',('org.gnome.Settings','preferences-system','gnome-control-center')),
 ('Browser',('firefox','org.mozilla.firefox','web-browser')),
 ('Software',('org.gnome.Software','gnome-software','system-software-install')),
 ('Calendar',('org.gnome.Calendar','gnome-calendar','office-calendar')),
 ('Terminal',('org.gnome.Console','org.gnome.Terminal','utilities-terminal')))
def add_icons_page(page,settings):
 group=Adw.PreferencesGroup(title='FrameIcons',description='Personalize the shape, background and depth of application icons.');page.add(group)
 available=installed()
 if not available:
  group.add(Adw.ActionRow(title='FrameIcons is not installed',subtitle='Install the FrameOS icon pack to enable customization.'))
  return
 preview=Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE,min_children_per_line=2,max_children_per_line=6,column_spacing=12,row_spacing=12,homogeneous=True,activate_on_single_click=False)
 preview.add_css_class('frame-icons-preview')
 preview.set_margin_top(12);preview.set_margin_bottom(12)
 images=[]
 for label,names in PREVIEW:
  cell=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6,halign=Gtk.Align.CENTER)
  img=Gtk.Image(pixel_size=48);img.set_size_request(48,48);cell.append(img)
  text=Gtk.Label(label=label);text.add_css_class('caption');cell.append(text)
  preview.append(cell);images.append((img,names))
 # PreferencesGroup.add accepts arbitrary widgets; keep preview outside its list rows.
 group.add(preview)
 choices=[]
 for label,values,labels in (
  ('Icon shape',SHAPES,['Squircle','Circle','Rounded square']),
  ('Icon background',BACKGROUNDS,['Colorful','Dark','Light','None']),
  ('Icon depth',DEPTHS,['Soft 3D','Flat'])):
  r=Adw.ComboRow(title=label,model=Gtk.StringList.new(labels));group.add(r);choices.append((r,values))
 status=Adw.ActionRow(title='Current icon theme');group.add(status)
 controls=Adw.ActionRow(title='Restore defaults',subtitle='Squircle · Colorful · Soft 3D')
 reset=Gtk.Button(label='Reset',valign=Gtk.Align.CENTER);controls.add_suffix(reset);group.add(controls)
 syncing=False
 def selected():
  return tuple(values[r.get_selected()] for r,values in choices)
 def draw(name):
  theme=Gtk.IconTheme.new()
  display=Gdk.Display.get_default()
  if display:theme.set_search_path(Gtk.IconTheme.get_for_display(display).get_search_path())
  theme.set_theme_name(name)
  for image,names in images:
   icon=next((n for n in names if theme.has_icon(n)),'application-x-executable')
   paintable=theme.lookup_icon(icon,[],48,1,Gtk.TextDirection.NONE,Gtk.IconLookupFlags(0))
   image.set_from_paintable(paintable)
 def sync(*_):
  nonlocal syncing
  syncing=True
  try:
   name=settings.get_string('icon-theme');v=parse(name)
   opts=v if v in available else DEFAULT if DEFAULT in available else sorted(available)[0]
   for (r,values),value in zip(choices,opts):r.set_selected(values.index(value))
   status.set_subtitle(name)
   draw(name)
  finally:syncing=False
 def apply(*_):
  if syncing:return
  v=selected()
  if v not in available:
   sync();status.set_subtitle('This variant is not installed');return
  name=name_for(*v)
  if not settings.set_string('icon-theme',name):sync();status.set_subtitle('The system rejected the change');return
  sync()
 def restore(*_):
  if DEFAULT in available:settings.set_string('icon-theme',name_for(*DEFAULT));sync()
 reset.set_sensitive(DEFAULT in available)
 reset.connect('clicked',restore)
 for r,_ in choices:r.connect('notify::selected',apply)
 sid=settings.connect('changed::icon-theme',sync)
 # Disconnect when the group is destroyed/unrooted to avoid retaining old windows.
 def detached(widget,*_):
  nonlocal sid
  if widget.get_root() is None and sid:
   settings.disconnect(sid);sid=0
 group.connect('notify::root',detached)
 sync()
