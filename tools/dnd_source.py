"""GTK window that is one drag source of two files. Used with vptr in a nested compositor."""
import sys, gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk
w = Gtk.Window(title='dnd-source')
b = Gtk.EventBox(); b.add(Gtk.Label(label='drag me')); w.add(b)
b.drag_source_set(Gdk.ModifierType.BUTTON1_MASK, [], Gdk.DragAction.COPY)
b.drag_source_add_uri_targets()
b.connect('drag-data-get', lambda _w, _c, data, _i, _t: data.set_uris(sys.argv[1:]))
w.connect('destroy', Gtk.main_quit); w.show_all(); Gtk.main()
