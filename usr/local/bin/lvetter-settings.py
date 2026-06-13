#!/usr/bin/env python3
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, Pango
import os
import re
import subprocess

CONFIG_DIR = os.path.expanduser("~/.config")
PICOM_CONF = os.path.join(CONFIG_DIR, "picom/picom.conf")
TINT2_CONF = os.path.join(CONFIG_DIR, "tint2/tint2rc")

class LvetterSettings(Gtk.Window):
    def __init__(self):
        super().__init__(title="Ustawienia Systemu")
        self.set_default_size(800, 550)
        self.set_position(Gtk.WindowPosition.CENTER)

        # Transparency for Liquid Glass
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual and screen.is_composited():
            self.set_visual(visual)
        
        css = b"""
        window { background-color: #FAFAFA; }
        label { color: #333333; font-family: Inter; }
        .sidebar { background-color: #F0F0F0; border-right: 1px solid #DDDDDD; }
        .sidebar-btn { padding: 15px; border-radius: 8px; color: #333333; text-align: left; background: transparent; box-shadow: none; border: none; transition: all 0.3s ease; }
        .sidebar-btn:hover { background-color: #E0E0E0; }
        .sidebar-btn:checked { background-color: #E3F2FD; color: #0D47A1; font-weight: bold; }
        .section-title { font-size: 20px; font-weight: bold; margin-bottom: 20px; color: #1565C0; text-shadow: none; }
        .apply-btn { background-color: #1976D2; color: white; border-radius: 6px; padding: 12px 20px; font-weight: bold; transition: all 0.3s ease; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .apply-btn:hover { background-color: #1565C0; }
        .apply-btn:active { background-color: #0D47A1; }
        scale trough { background-color: #E0E0E0; border-radius: 5px; }
        scale highlight { background-color: #1976D2; }
        scale slider { box-shadow: 0 2px 4px rgba(0,0,0,0.2); }
        scale slider:hover { background-color: #64B5F6; }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        main_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.add(main_box)

        # Sidebar
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        sidebar.set_size_request(200, -1)
        sidebar.get_style_context().add_class("sidebar")
        sidebar.set_margin_top(20)
        sidebar.set_margin_start(10)
        sidebar.set_margin_end(10)
        main_box.pack_start(sidebar, False, False, 0)

        # Stack (Content)
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_UP_DOWN)
        self.stack.set_transition_duration(300)
        
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.stack)
        main_box.pack_start(scroll, True, True, 0)

        # Appearance Tab
        page1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        page1.set_margin_top(30); page1.set_margin_bottom(30); page1.set_margin_start(40); page1.set_margin_end(40)
        
        lbl = Gtk.Label(label="Wygląd i Animacje (Liquid Glass)")
        lbl.get_style_context().add_class("section-title")
        lbl.set_halign(Gtk.Align.START)
        page1.pack_start(lbl, False, False, 0)

        self.blur_scale = self.create_scale(page1, "Moc Rozmycia Tła (Blur) [1 - 40]", PICOM_CONF, r"blur-strength\s*=\s*(\d+);", 18, 1, 40)
        self.corner_scale = self.create_scale(page1, "Zaokrąglenie Okien [0 - 30]", PICOM_CONF, r"corner-radius\s*=\s*(\d+);", 18, 0, 30)
        self.fade_scale = self.create_scale(page1, "Szybkość Zanikania Okien [1 - 20]", PICOM_CONF, r"fade-delta\s*=\s*(\d+);", 4, 1, 20)
        
        # Animacje (Combo)
        hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        lbl_anim = Gtk.Label(label="Styl Animacji Okien:")
        hbox.pack_start(lbl_anim, False, False, 0)
        self.anim_combo = Gtk.ComboBoxText()
        self.anim_combo.append("arch", "Arch Linux (Płynne Zanikanie)")
        self.anim_combo.append("kde", "KDE Plasma (Szybkie)")
        self.anim_combo.append("liquid", "Liquid Glass (Miękkie)")
        self.anim_combo.set_active(0)
        hbox.pack_start(self.anim_combo, False, False, 0)
        page1.pack_start(hbox, False, False, 10)
        
        self.stack.add_named(page1, "appearance")

        # Taskbar Tab
        page2 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        page2.set_margin_top(30); page2.set_margin_bottom(30); page2.set_margin_start(40); page2.set_margin_end(40)
        
        lbl2 = Gtk.Label(label="Pasek Zadań (Taskbar)")
        lbl2.get_style_context().add_class("section-title")
        lbl2.set_halign(Gtk.Align.START)
        page2.pack_start(lbl2, False, False, 0)

        self.panel_h_scale = self.create_scale(page2, "Wysokość Paska (Piksele) [30 - 80]", TINT2_CONF, r"panel_size\s*=\s*\S+\s+(\d+)", 64, 30, 80)
        self.icon_scale = self.create_scale(page2, "Rozmiar Ikon Launcher'a [16 - 64]", TINT2_CONF, r"launcher_icon_size\s*=\s*(\d+)", 36, 16, 64)
        
        self.stack.add_named(page2, "taskbar")

        # System & Display Tab
        page3 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        page3.set_margin_top(30); page3.set_margin_bottom(30); page3.set_margin_start(40); page3.set_margin_end(40)
        
        lbl3 = Gtk.Label(label="System i Ekran")
        lbl3.get_style_context().add_class("section-title")
        lbl3.set_halign(Gtk.Align.START)
        page3.pack_start(lbl3, False, False, 0)

        res_btn = Gtk.Button(label="Zmień Rozdzielczość / Odświeżanie (ARandR)")
        res_btn.connect("clicked", lambda x: subprocess.Popen(["arandr"]))
        page3.pack_start(res_btn, False, False, 0)

        wp_btn = Gtk.Button(label="Zmień Tapetę (PCManFM)")
        wp_btn.connect("clicked", lambda x: subprocess.Popen(["pcmanfm", "--desktop-pref"]))
        page3.pack_start(wp_btn, False, False, 0)
        
        self.stack.add_named(page3, "system")

        # Updates Tab
        page4 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        page4.set_margin_top(30); page4.set_margin_bottom(30); page4.set_margin_start(40); page4.set_margin_end(40)
        
        lbl4 = Gtk.Label(label="Aktualizacje Lvetter OS (OTA)")
        lbl4.get_style_context().add_class("section-title")
        lbl4.set_halign(Gtk.Align.START)
        page4.pack_start(lbl4, False, False, 0)
        
        info_lbl = Gtk.Label(label="Kliknij poniżej, aby zaktualizować jądro i aplikacje bez konieczności robienia formatu komputera. Wymaga internetu.")
        info_lbl.set_line_wrap(True)
        info_lbl.set_halign(Gtk.Align.START)
        page4.pack_start(info_lbl, False, False, 10)

        up_btn = Gtk.Button(label="Sprawdź i Zainstaluj Aktualizacje")
        up_btn.get_style_context().add_class("apply-btn")
        up_btn.connect("clicked", lambda x: subprocess.Popen(["gnome-console", "--", "bash", "-c", "sudo /usr/local/bin/lvetter-ota-updater.sh; echo 'Gotowe! Wciśnij ENTER'; read"]))
        page4.pack_start(up_btn, False, False, 0)
        
        self.stack.add_named(page4, "updates")

        # Sidebar Buttons
        group = Gtk.RadioButton(label="Pędzel Wygląd")
        group.get_style_context().add_class("sidebar-btn")
        group.set_mode(False)
        group.connect("toggled", self.on_nav, "appearance")
        sidebar.pack_start(group, False, False, 0)

        btn2 = Gtk.RadioButton(label="Pasek Pasek Zadań", group=group)
        btn2.get_style_context().add_class("sidebar-btn")
        btn2.set_mode(False)
        btn2.connect("toggled", self.on_nav, "taskbar")
        sidebar.pack_start(btn2, False, False, 0)

        btn3 = Gtk.RadioButton(label="Monitor System i Ekran", group=group)
        btn3.get_style_context().add_class("sidebar-btn")
        btn3.set_mode(False)
        btn3.connect("toggled", self.on_nav, "system")
        sidebar.pack_start(btn3, False, False, 0)
        
        btn4 = Gtk.RadioButton(label="Aktualizacje OTA", group=group)
        btn4.get_style_context().add_class("sidebar-btn")
        btn4.set_mode(False)
        btn4.connect("toggled", self.on_nav, "updates")
        sidebar.pack_start(btn4, False, False, 0)

        # Apply Button inside Sidebar
        apply_btn = Gtk.Button(label="Zastosuj (Restart UI)")
        apply_btn.get_style_context().add_class("apply-btn")
        apply_btn.connect("clicked", self.apply_changes)
        
        spacer = Gtk.Box()
        sidebar.pack_start(spacer, True, True, 0)
        sidebar.pack_start(apply_btn, False, False, 10)

    def on_nav(self, widget, name):
        if widget.get_active():
            self.stack.set_visible_child_name(name)

    def create_scale(self, parent, label_text, config_path, regex, default_val, min_v, max_v):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        lbl = Gtk.Label(label=label_text)
        lbl.set_halign(Gtk.Align.START)
        box.pack_start(lbl, False, False, 0)
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, min_v, max_v, 1)
        scale.set_value(self.get_config_val(config_path, regex, default_val))
        box.pack_start(scale, False, False, 0)
        parent.pack_start(box, False, False, 15)
        return scale

    def get_config_val(self, path, regex, default):
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
                m = re.search(regex, content)
                if m: return float(m.group(1))
        except Exception: pass
        return default

    def set_config_val(self, path, regex, replacement):
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            content = re.sub(regex, replacement, content)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception as e:
            print(f"Error: {e}")

    def apply_changes(self, widget):
        blur = int(self.blur_scale.get_value())
        corner = int(self.corner_scale.get_value())
        fade = int(self.fade_scale.get_value())
        panel_h = int(self.panel_h_scale.get_value())
        icons = int(self.icon_scale.get_value())

        anim_style = self.anim_combo.get_active_id()
        if anim_style == "kde": fade = 12
        elif anim_style == "liquid": fade = 3
        else: fade = 6

        self.set_config_val(PICOM_CONF, r"blur-strength\s*=\s*\d+;", f"blur-strength = {blur};")
        self.set_config_val(PICOM_CONF, r"corner-radius\s*=\s*\d+;", f"corner-radius = {corner};")
        self.set_config_val(PICOM_CONF, r"fade-delta\s*=\s*\d+;", f"fade-delta = {fade};")
        
        self.set_config_val(TINT2_CONF, r"panel_size\s*=\s*(\S+)\s+\d+", rf"panel_size = \g<1> {panel_h}")
        self.set_config_val(TINT2_CONF, r"launcher_icon_size\s*=\s*\d+", f"launcher_icon_size = {icons}")
        
        subprocess.Popen("pkill picom; picom --experimental-backends --config ~/.config/picom/picom.conf -b", shell=True)
        subprocess.Popen("pkill tint2; tint2 -c ~/.config/tint2/tint2rc &", shell=True)

if __name__ == "__main__":
    app = LvetterSettings()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()
