#!/usr/bin/env bash

# Lvetter OS - Skrypt aktualizacji OTA z GitHuba
# Pobiera najnowsze zmiany z repozytorium GitHub i kopiuje je do systemu.

set -e

echo "=========================================================="
echo "    Lvetter OS OTA Updater (Over-The-Air)"
echo "=========================================================="
echo "Pobieranie najnowszych skryptów i łatek systemowych..."

# URL do pliku zip z głównej gałęzi (main)
REPO_URL="https://github.com/kontaktvoidcraft-blip/Lvetter-OTA-updates/archive/refs/heads/main.zip"
TMP_DIR="/tmp/lvetter-ota"
ZIP_FILE="$TMP_DIR/update.zip"

# Czyszczenie katalogu tymczasowego
rm -rf "$TMP_DIR"
mkdir -p "$TMP_DIR"

# Pobieranie
echo "-> Pobieranie z: $REPO_URL"
wget -q -O "$ZIP_FILE" "$REPO_URL" || {
    echo "BŁĄD: Nie można pobrać paczki aktualizacyjnej. Sprawdź połączenie z internetem."
    exit 1
}

# Rozpakowywanie
echo "-> Rozpakowywanie łatek..."
unzip -q "$ZIP_FILE" -d "$TMP_DIR"

# Przenoszenie plików do systemu
# Zakładamy, że repozytorium ma strukturę katalogów od roota (np. usr/local/bin/...)
# lub po prostu wrzuca pliki bezpośrednio na dany dysk.
EXTRACTED_DIR="$TMP_DIR/Lvetter-OTA-updates-main"

if [ -d "$EXTRACTED_DIR" ]; then
    echo "-> Instalowanie nowych plików w systemie..."
    # Skopiuj wszystko z zachowaniem uprawnień do korzenia systemu
    cp -a "$EXTRACTED_DIR"/* / 2>/dev/null || true
    
    # Synchronizuj szablony (skel) dla już istniejącego użytkownika 'lvetter', 
    # aby poprawki interfejsu (np. rofi, tint2) weszły w życie od razu!
    if [ -d "$EXTRACTED_DIR/etc/skel" ] && id "lvetter" &>/dev/null; then
        echo "-> Synchronizowanie ustawień wizualnych dla użytkownika Lvetter..."
        cp -a "$EXTRACTED_DIR/etc/skel/." /home/lvetter/ 2>/dev/null || true
        chown -R lvetter:lvetter /home/lvetter/
    fi

    echo "-> Pliki Lvetter OS zaktualizowane pomyślnie!"
else
    echo "BŁĄD: Zła struktura pliku ZIP z GitHuba."
fi

# Czyszczenie
rm -rf "$TMP_DIR"

echo "=========================================================="
echo "-> Wykonywanie standardowej aktualizacji jądra i paczek (apt)..."
apt-get update -y
apt-get upgrade -y

echo "=========================================================="
echo "GOTOWE! Aktualizacja Lvetter OS zakończona pomyślnie."
echo "Przeładowywanie interfejsu..."
# Przeładuj Openbox i pasek zadań (wykonywane z uprawnieniami usera)
su - lvetter -c "openbox --reconfigure" || true
su - lvetter -c "pkill tint2; tint2 -c ~/.config/tint2/tint2rc &" || true

echo "Zaktualizowano."
