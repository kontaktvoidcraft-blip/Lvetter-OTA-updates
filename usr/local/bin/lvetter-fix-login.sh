#!/bin/bash
# LVETTER OS - NUCLEAR LOGIN FIX
# RUNS BEFORE LIGHTDM TO FIX ALL ISSUES!

# 1. DELETE ANY LIVE-BUILD DEFAULT USER (IF EXISTS)
if id "live" &>/dev/null; then
    echo "LVETTER FIX: Deleting default 'live' user"
    userdel -r -f live 2>/dev/null || true
fi

# 2. ENSURE OUR USERS EXIST WITH CORRECT PASSWORDS
if ! id "lvetter" &>/dev/null; then
    useradd -m -s /bin/bash -G sudo,audio,video,plugdev,netdev lvetter
fi
echo "lvetter:lvetter" | chpasswd

if ! id "guest" &>/dev/null; then
    useradd -m -s /bin/bash -G audio,video,plugdev,netdev guest
fi
echo "guest:guest" | chpasswd

# 3. COMPLETELY OVERWRITE LIGHTDM CONFIGS, NO MERCY!
rm -rf /etc/lightdm/*
rm -rf /etc/lightdm/lightdm.conf.d
mkdir -p /etc/lightdm

cat > /etc/lightdm/lightdm.conf << 'LIGHTDM_EOF'
[LightDM]
greeter-user=lightdm
minimum-display-number=0
start-default-seat=true

[Seat:*]
type=local
pam-service=lightdm
pam-autologin-service=lightdm-autologin
pam-greeter-service=lightdm-greeter
# NO AUTLOGIN AT ALL!
autologin-user=
autologin-user-timeout=0
autologin-session=
autologin-guest=false
greeter-session=lightdm-gtk-greeter
user-session=openbox
# SHOW ALL USERS
greeter-hide-users=false
greeter-show-manual-login=false
allow-guest=false
LIGHTDM_EOF

cat > /etc/lightdm/lightdm-gtk-greeter.conf << 'GREETER_EOF'
[greeter]
theme-name=Adwaita-dark
icon-theme-name=Papirus-Dark
background=/usr/share/lvetter/wallpaper.png
background-color=#1a0a2e
font-name=Inter 11
xft-antialias=true
xft-dpi=96
xft-hintstyle=slight
xft-rgba=rgb
clock-format=%H:%M   %A, %d %B
show-indicators=~clock;~host;~spacer;~session;~power
hide-user-image=false
default-user-image=/usr/share/lvetter/user-icon.png
# FORCE USER LIST, NO MANUAL USERNAME!
show-manual-login=false
hide-users=false
position=center
active-monitor=0
screensaver-timeout=60
GREETER_EOF

# 4. ENSURE OUR BACKGROUND/ICONS HAVE CORRECT PERMISSIONS
chmod -R 755 /usr/share/lvetter/ 2>/dev/null || true
chmod -R 644 /usr/share/lvetter/* 2>/dev/null || true
chown -R root:root /usr/share/lvetter/ 2>/dev/null || true
chmod 755 /etc/lightdm/
chmod 644 /etc/lightdm/*

# 5. ENSURE ACCOUNTS SERVICE EXISTS AND HAS CORRECT PERMISSIONS
if [ -f /var/lib/AccountsService/users/lvetter ]; then
    chmod 644 /var/lib/AccountsService/users/lvetter
fi
if [ -f /var/lib/AccountsService/users/guest ]; then
    chmod 644 /var/lib/AccountsService/users/guest
fi

# 6. SET CORRECT OWNERSHIP FOR USER HOMES
chown -R lvetter:lvetter /home/lvetter/ 2>/dev/null || true
chown -R guest:guest /home/guest/ 2>/dev/null || true

echo "LVETTER FIX: ALL FIXES APPLIED SUCCESSFULLY!"
exit 0
