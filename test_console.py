import os
import threading
import unittest
from urllib.request import urlopen
from urllib.error import HTTPError
from serve_home import Home, HTTPServer, PAGE


class ConsolePage(unittest.TestCase):
    def setUp(self):
        server = HTTPServer(("127.0.0.1", 0), Home)
        self.url = "http://127.0.0.1:%s/" % server.server_port
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

    def test_only_home_is_served(self):
        with urlopen(self.url, timeout=5) as response:
            self.assertEqual(response.read(), PAGE)
        with self.assertRaises(HTTPError) as error:
            urlopen(self.url + "browser.py", timeout=5)
        self.assertEqual(error.exception.code, 404)

    @unittest.skipUnless(os.getenv("DISPLAY"), "Requires X11 and WebKitGTK")
    def test_webkit(self):
        from browser import Gtk, WebKit2, GLib
        win = Gtk.Window()
        win.set_default_size(1280, 720)
        view = WebKit2.WebView()
        win.add(view)
        win.show_all()
        results = []

        def done(web, result, *_):
            try:
                results.append(web.evaluate_javascript_finish(result).to_boolean())
            finally:
                Gtk.main_quit()

        def loaded(web, event):
            if event == WebKit2.LoadEvent.FINISHED:
                web.evaluate_javascript("""
                (function(){
                  var a=document.querySelectorAll('nav a');
                  if(a.length!==4 || !document.querySelector('input[name=q]'))return false;
                  a[0].focus();
                  var e=document.createEvent('Event');
                  e.initEvent('keydown',true,true);
                  e.keyCode=39;
                  document.dispatchEvent(e);
                  if(document.activeElement!==a[1])return false;
                  var theme=document.getElementById("theme");
                  var initial=theme.getAttribute("aria-pressed");
                  theme.click();
                  if(theme.getAttribute("aria-pressed")===initial)return false;
                  theme.click();
                  function byId(id){return document.getElementById(id);}
                  if(!byId('clock').textContent || !byId('date').textContent)return false;
                  if(document.querySelector('header').getBoundingClientRect().top<40)return false;
                  byId('add').click();
                  byId('site').value='example.org';
                  byId('editor').querySelector('button').click();
                  var fav=byId('list').querySelector('a');
                  if(!fav || fav.href!=='https://example.org/')return false;
                  byId('add').click();
                  byId('site').value='https://example.org/';
                  byId('label').value='Example';
                  byId('editor').querySelector('button').click();
                  if(byId('list').children.length!==1 || byId('list').querySelector('a').textContent!=='Example')return false;
                  window.confirm=function(){return true;};
                  byId('list').querySelector('button').click();
                  if(byId('list').children.length)return false;
                  return theme.getAttribute("aria-pressed")===initial &&
                    document.documentElement.scrollWidth<=window.innerWidth;
                })()
                """, -1, None, None, None, done, None)

        view.connect("load-changed", loaded)
        view.load_uri(self.url)
        timer = GLib.timeout_add_seconds(20, Gtk.main_quit)
        Gtk.main()
        if results:
            GLib.source_remove(timer)
        win.destroy()
        self.assertEqual(results, [True])
