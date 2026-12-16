import sys
from pathlib import Path
from navigation import destination

try:
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('WebKit2', '4.1')
    from gi.repository import Gtk, Gdk, WebKit2, GLib
except (ImportError, ValueError) as error:
    sys.exit(f'{error}\nΓια εγκατάσταση δες το README.md.')

HOME = Path(__file__).with_name('home.html').resolve().as_uri()


class Browser(Gtk.Window):
    def __init__(self):
        super().__init__(title='iBlack WebKit')
        self.set_default_size(1100, 740)
        self.connect('destroy', lambda *_: Gtk.main_quit())
        self.connect('key-press-event', self.shortcut)
        layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(layout)
        bar = Gtk.Box(spacing=6, margin=8)
        layout.pack_start(bar, False, False, 0)
        self.view = WebKit2.WebView()
        self.address = Gtk.Entry(placeholder_text='Αναζήτηση ή διεύθυνση ιστού')
        self.address.connect('activate', self.navigate)

        def button(icon, label, action):
            widget = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
            widget.set_tooltip_text(label)
            widget.connect('clicked', lambda *_: action())
            bar.pack_start(widget, False, False, 0)
            return widget

        self.back = button('go-previous', 'Πίσω', self.view.go_back)
        self.forward = button('go-next', 'Μπροστά', self.view.go_forward)
        button('view-refresh', 'Ανανέωση', self.view.reload)
        button('go-home', 'Αρχική', self.home)
        bar.pack_start(self.address, True, True, 0)
        button('go-jump', 'Μετάβαση', self.address.activate)
        self.message = Gtk.Label()
        layout.pack_start(self.message, False, False, 0)
        layout.pack_start(self.view, True, True, 0)
        self.view.connect('notify::uri', self.sync)
        self.view.connect('load-changed', self.sync)
        self.view.connect('notify::title', self.update_title)
        self.view.connect('load-failed', self.failed)
        self.view.connect('notify::estimated-load-progress', self.progress)
        self.show_all()
        self.message.hide()
        self.home()
        self.focus_address()

    def home(self):
        self.view.load_uri(HOME)

    def focus_address(self):
        self.address.grab_focus()
        self.address.select_region(0, -1)

    def navigate(self, entry):
        try:
            url = destination(entry.get_text())
        except ValueError as error:
            self.message.set_text(str(error))
            self.message.show()
            return
        self.view.grab_focus()
        self.view.load_uri(url or HOME)

    def sync(self, view, event):
        if event == WebKit2.LoadEvent.STARTED:
            self.message.hide()
        uri = view.get_uri() or ''
        if not self.address.has_focus() or event == WebKit2.LoadEvent.COMMITTED:
            self.address.set_text('' if uri == HOME else uri)
        self.back.set_sensitive(view.can_go_back())
        self.forward.set_sensitive(view.can_go_forward())

    def update_title(self, view, *_):
        self.set_title((view.get_title() or 'Περιήγηση') + ' — iBlack WebKit')

    def progress(self, view, *_):
        p = view.get_estimated_load_progress()
        self.address.set_progress_fraction(p if p < 1 else 0)

    def failed(self, view, event, uri, error):
        if error.code != WebKit2.NetworkError.CANCELLED:
            self.message.set_text('Η φόρτωση απέτυχε. Έλεγξε τη διεύθυνση και τη σύνδεση.')
            self.message.show()
        return False

    def shortcut(self, window, event):
        key = Gdk.keyval_name(event.keyval)
        if event.state & Gdk.ModifierType.CONTROL_MASK:
            action = {'l': self.focus_address, 'r': self.view.reload,
                      'q': self.destroy}.get(key)
        elif event.state & Gdk.ModifierType.MOD1_MASK:
            action = {'Left': self.view.go_back, 'Right': self.view.go_forward,
                      'Home': self.home}.get(key)
        else:
            action = {'F5': self.view.reload, 'Escape': self.view.stop_loading}.get(key)
        if action:
            action()
            return True
        return False


if __name__ == '__main__':
    window = Browser()
    if '--smoke' in sys.argv:
        passed = []
        failures = []
        window.view.connect("load-failed", lambda *_: failures.append(True) or False)
        def check(view, event):
            if event == WebKit2.LoadEvent.FINISHED and view.get_uri() == HOME:
                passed.append(True)
                Gtk.main_quit()
        window.view.connect('load-changed', check)
        GLib.timeout_add_seconds(20, Gtk.main_quit)
    Gtk.main()
    if '--smoke' in sys.argv and (failures or not passed):
        sys.exit('Home page failed to load')
