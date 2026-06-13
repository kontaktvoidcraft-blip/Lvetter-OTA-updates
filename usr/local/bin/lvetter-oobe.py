#!/usr/bin/env python3
import gi
import os
import subprocess
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, Pango, GLib

class OOBEWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Lvetter OS - First Time Setup")
        self.set_default_size(800, 600)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_decorated(False)
        self.fullscreen()
        
        # Add CSS
        css_provider = Gtk.CssProvider()
        css = b"""
        window {
            background-color: #2C3290;
            background-image: url('/usr/share/lvetter/wallpaper.png');
            background-size: cover;
            background-position: center;
        }
        #main-box {
            background-color: rgba(44, 50, 144, 0.4);
            border-radius: 30px;
            box-shadow: 0px 15px 40px rgba(0,0,0,0.6);
            margin: 20px;
            padding: 30px;
            border: 1px solid rgba(255,255,255,0.15);
        }
        label.title {
            color: white;
            font-size: 36px;
            font-weight: bold;
            font-family: Inter;
            text-shadow: 0px 4px 10px rgba(0,0,0,0.5);
        }
        label.subtitle {
            color: #E0E0E0;
            font-size: 18px;
            font-family: Inter;
            margin-bottom: 30px;
            text-shadow: 0px 2px 5px rgba(0,0,0,0.5);
        }
        entry {
            background-color: rgba(255, 255, 255, 0.15);
            color: white;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.3);
            padding: 15px;
            font-size: 16px;
            margin-bottom: 20px;
            box-shadow: inset 0px 2px 5px rgba(0,0,0,0.1);
        }
        entry:focus {
            border-color: #4BCCEE;
            background-color: rgba(255, 255, 255, 0.25);
        }
        button {
            background-color: rgba(90, 87, 202, 0.8);
            color: white;
            border-radius: 12px;
            padding: 15px 30px;
            font-size: 18px;
            font-weight: bold;
            border: 1px solid rgba(255, 255, 255, 0.2);
            margin-top: 20px;
            box-shadow: 0px 5px 15px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
        }
        button:hover {
            background-color: rgba(75, 204, 238, 0.9);
            box-shadow: 0px 8px 25px rgba(75, 204, 238, 0.4);
        }
        """
        css_provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        main_box.set_name("main-box")
        main_box.set_halign(Gtk.Align.CENTER)
        main_box.set_valign(Gtk.Align.CENTER)
        
        # Outer overlay container with a scrollable area just in case
        overlay = Gtk.Overlay()
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        
        # Center the box inside the scrolled window
        viewport = Gtk.Viewport()
        viewport.set_shadow_type(Gtk.ShadowType.NONE)
        viewport.add(main_box)
        scrolled.add(viewport)
        
        overlay.add(scrolled)
        self.add(overlay)

        # Logo
        try:
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale("/usr/share/lvetter/logo.jpg", 120, 120, True)
            image = Gtk.Image.new_from_pixbuf(pixbuf)
            main_box.pack_start(image, False, False, 10)
        except Exception:
            pass

        title = Gtk.Label(label="Witaj w Lvetter OS")
        title.get_style_context().add_class("title")
        main_box.pack_start(title, False, False, 10)

        subtitle = Gtk.Label(label="Skonfiguruj swoje konto, aby rozpocząć.")
        subtitle.get_style_context().add_class("subtitle")
        main_box.pack_start(subtitle, False, False, 10)

        # Inputs
        self.nick_entry = Gtk.Entry()
        self.nick_entry.set_placeholder_text("Twoja Nazwa (Nick)")
        self.nick_entry.set_width_chars(30)
        main_box.pack_start(self.nick_entry, False, False, 0)

        self.pass_entry = Gtk.Entry()
        self.pass_entry.set_placeholder_text("Nowe Hasło")
        self.pass_entry.set_visibility(False)
        main_box.pack_start(self.pass_entry, False, False, 0)
        
        self.pass_confirm = Gtk.Entry()
        self.pass_confirm.set_placeholder_text("Potwierdź Hasło")
        self.pass_confirm.set_visibility(False)
        main_box.pack_start(self.pass_confirm, False, False, 0)
        
        # Theme Combo
        theme_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        theme_label = Gtk.Label(label="Motyw: ")
        theme_label.override_color(Gtk.StateFlags.NORMAL, Gdk.RGBA(1.0, 1.0, 1.0, 1.0))
        theme_box.pack_start(theme_label, False, False, 0)
        
        self.theme_combo = Gtk.ComboBoxText()
        self.theme_combo.append("dark", "Ciemny (Domyślny)")
        self.theme_combo.append("light", "Jasny")
        self.theme_combo.set_active(0)
        theme_box.pack_start(self.theme_combo, True, True, 0)
        main_box.pack_start(theme_box, False, False, 10)

        self.error_label = Gtk.Label(label="")
        self.error_label.override_color(Gtk.StateFlags.NORMAL, Gdk.RGBA(1.0, 0.3, 0.3, 1.0))
        main_box.pack_start(self.error_label, False, False, 10)

        btn = Gtk.Button(label="Zakończ Konfigurację")
        btn.connect("clicked", self.on_finish_clicked)
        btn.set_halign(Gtk.Align.CENTER)
        main_box.pack_start(btn, False, False, 0)

    def on_finish_clicked(self, widget):
        nick = self.nick_entry.get_text()
        passwd = self.pass_entry.get_text()
        conf = self.pass_confirm.get_text()
        theme = self.theme_combo.get_active_id()

        if not nick or not passwd:
            self.error_label.set_text("Wypełnij wszystkie pola.")
            return
        if passwd != conf:
            self.error_label.set_text("Hasła nie pasują do siebie.")
            return

        self.error_label.set_text("Konfigurowanie systemu...")
        GLib.idle_add(self.do_setup, nick, passwd, theme)

    def do_setup(self, nick, passwd, theme):
        try:
            # Change full name
            subprocess.run(["sudo", "chfn", "-f", nick, "lvetter"], check=False)
            
            # Change password
            proc = subprocess.Popen(["sudo", "chpasswd"], stdin=subprocess.PIPE, text=True)
            proc.communicate(f"lvetter:{passwd}\n")
            
            # Mark OOBE as done
            os.makedirs(os.path.expanduser("~/.config"), exist_ok=True)
            with open(os.path.expanduser("~/.config/lvetter_oobe_done"), "w") as f:
                f.write("done\n")
            
            # Remove SDDM autologin
            subprocess.run(["sudo", "sed", "-i", "/^\\[Autologin\\]/,$d", "/etc/sddm.conf"], check=False)
            subprocess.run(["sudo", "sed", "-i", "/^\\[Autologin\\]/,$d", "/etc/sddm.conf.d/zz-lvetter.conf"], check=False)
            
            # Remove temporary NOPASSWD for lvetter
            subprocess.run(["sudo", "rm", "-f", "/etc/sudoers.d/lvetter-oobe-nopasswd"], check=False)
            
            # Apply theme if light
            if theme == "light":
                # Very basic GTK theme switch logic could be added here
                # E.g., sed in config files or gsettings
                pass
            
            # Start desktop components now
            subprocess.Popen(["feh", "--bg-scale", "/usr/share/lvetter/wallpaper.png"])
            subprocess.Popen(["picom", "--config", os.path.expanduser("~/.config/picom/picom.conf"), "-b"])
            subprocess.Popen(["tint2", "-c", os.path.expanduser("~/.config/tint2/tint2rc")])
            subprocess.Popen(["dunst", "-config", os.path.expanduser("~/.config/dunst/dunstrc")])
            subprocess.Popen(["nm-applet"])
            subprocess.Popen(["thunar", "--daemon"])
            
            self.destroy()
            Gtk.main_quit()
        except Exception as e:
            self.error_label.set_text(f"Error: {e}")
            return False

if __name__ == '__main__':
    win = OOBEWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
