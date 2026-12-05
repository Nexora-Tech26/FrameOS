"""Native GTK4 confirmation/error dialogs for desktop command-line helpers."""
import sys

def dialog(kind,title,message):
    if kind not in ('question','error','info'):
        raise ValueError('Unsupported dialog kind')
    # Import lazily: routing and disk backend tests need no graphical session.
    try:
        import gi
        gi.require_version('Gtk','4.0')
        gi.require_version('Adw','1')
        from gi.repository import Gtk,Adw,GLib,Gdk
        if not Gtk.init_check() or Gdk.Display.get_default() is None:
            print(title+': '+message,file=sys.stderr)
            return False
        Adw.init()
        from frameui import setup
        setup(title,'org.frameos.HelperDialog')
        loop=GLib.MainLoop()
        accepted=False
        host=Adw.Window(title=title,default_width=480,default_height=220)
        host.set_content(Gtk.Box(orientation=Gtk.Orientation.VERTICAL))
        # MessageDialog is supported by existing FrameOS GTK4 applications.
        d=Adw.MessageDialog(transient_for=host,heading=title,body=message)
        if kind=='question':
            d.add_response('cancel','Cancel')
            d.add_response('continue','Continue')
            d.set_response_appearance('continue',Adw.ResponseAppearance.SUGGESTED)
            d.set_default_response('cancel')
            d.set_close_response('cancel')
        else:
            d.add_response('close','Close')
            d.set_default_response('close')
            d.set_close_response('close')
        def responded(widget,response):
            nonlocal accepted
            accepted=response=='continue'
            loop.quit()
        d.connect('response',responded)
        d.present()
        loop.run()
        host.destroy()
        return accepted
    except Exception as exc:
        # Fail closed, never authorize execution if a graphical prompt fails.
        print(title+': '+message+' ('+str(exc)+')',file=sys.stderr)
        return False
