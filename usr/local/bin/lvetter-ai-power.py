#!/usr/bin/env python3
import time
import subprocess
import re

def get_active_window_id():
    try:
        root = subprocess.check_output(['xprop', '-root', '_NET_ACTIVE_WINDOW'], stderr=subprocess.DEVNULL).decode('utf-8')
        window_id = re.search(r'window id # (0x[0-9a-f]+)', root)
        if window_id:
            return window_id.group(1)
    except: pass
    return None

def get_window_info(window_id):
    info = {"class": "", "fullscreen": False}
    if not window_id: return info
    try:
        props = subprocess.check_output(['xprop', '-id', window_id, 'WM_CLASS', '_NET_WM_STATE'], stderr=subprocess.DEVNULL).decode('utf-8')
        # Zdobądź klasę okna (dokładna nazwa binarnego pliku)
        cls_match = re.search(r'WM_CLASS.*?=.*?"([^"]+)"$', props, re.MULTILINE)
        if cls_match:
            info["class"] = cls_match.group(1).lower()
        
        # Sprawdź, czy okno zażądało trybu pełnoekranowego
        if "_NET_WM_STATE_FULLSCREEN" in props:
            info["fullscreen"] = True
    except: pass
    return info

def get_cpu_temp():
    try:
        sensors = subprocess.check_output(['sensors'], stderr=subprocess.DEVNULL).decode('utf-8')
        for pattern in [r'Package id 0:\s+\+([\d\.]+)°C', r'Core 0:\s+\+([\d\.]+)°C', r'temp1:\s+\+([\d\.]+)°C']:
            temp = re.search(pattern, sensors)
            if temp: return float(temp.group(1))
    except: pass
    return 50.0

def set_cpu_governor(gov):
    try:
        subprocess.run(['sudo', 'cpufreq-set', '-g', gov], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except: pass

def notify(icon, title, body, urgency="low"):
    subprocess.run(['notify-send', '-u', urgency, '-i', icon, title, body], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def lvetter_ai_loop():
    # Dokładne identyfikatory binarek (niezawodne)
    focus_classes = ["libreoffice", "soffice", "evince", "okular", "code", "geany", "obsidian", "logseq", "anki"]
    game_classes = ["steam", "lutris", "heroic", "wine", "proton", "minecraft", "roblox", "retroarch"]
    
    current_state = "performance"
    set_cpu_governor("ondemand")

    while True:
        wid = get_active_window_id()
        win_info = get_window_info(wid)
        temp = get_cpu_temp()
        
        win_class = win_info["class"]
        is_fullscreen = win_info["fullscreen"]
        
        # Inteligentna Analiza Behawioralna:
        # Gra: Odpalona przez znanego klienta (Steam/Wine) LUB tryb Fullscreen (ale nie przeglądarka)
        is_gaming = any(g in win_class for g in game_classes) or win_class.startswith("steam_app_")
        if is_fullscreen and win_class not in ["firefox", "firefox-esr", "chromium", "vlc", "mpv"]:
            is_gaming = True
            
        is_focusing = any(f in win_class for f in focus_classes)
        
        if is_gaming and temp < 78.0 and current_state != "overclock":
            set_cpu_governor("performance") 
            notify('cpu', 'Lvetter AI: Tryb Gry (Overclock)', f'Wykryto renderowanie 3D/Fullscreen ({win_class}). Temperatura: {temp}°C. Zwiększono moc!', 'critical')
            current_state = "overclock"
            
        elif current_state == "overclock" and temp >= 82.0:
            set_cpu_governor("ondemand")
            notify('dialog-warning', 'Lvetter AI: Ochrona Termiczna', f'Temperatura krytyczna ({temp}°C). Zrzucanie taktowania.', 'normal')
            current_state = "performance"
            
        elif current_state == "overclock" and not is_gaming:
            set_cpu_governor("ondemand")
            notify('cpu', 'Lvetter AI: Koniec Gry', 'Wyłączono aplikację pełnoekranową. Powrót do standardu.', 'low')
            current_state = "performance"
            
        elif is_focusing and not is_gaming and current_state != "quiet":
            set_cpu_governor("powersave") 
            notify('battery-good-symbolic', 'Lvetter AI: Tryb Skupienia', f'Wykryto naukę/pracę ({win_class}). Wyciszono komputer.', 'low')
            current_state = "quiet"
            
        elif not is_focusing and not is_gaming and current_state == "quiet":
            set_cpu_governor("ondemand") 
            notify('cpu', 'Lvetter AI: Tryb Normalny', 'Zakończono skupienie. Przywrócono balanc.', 'low')
            current_state = "performance"
            
        time.sleep(4)

if __name__ == "__main__":
    lvetter_ai_loop()
