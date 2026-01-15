#!/bin/bash
# Linux App Uninstaller - Setup Script
# Install dependencies and prepare the application

set -e

echo "========================================"
echo "🗑️ Linux App Uninstaller - Setup"
echo "========================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root or with sudo
if [ "$EUID" -ne 0 ]; then
    echo -e "${YELLOW}Note: Beberapa operasi mungkin memerlukan sudo${NC}"
fi

# Function to check if package is installed
is_installed() {
    dpkg -l "$1" 2>/dev/null | grep -q "^ii"
}

echo "📦 Memeriksa dependensi sistem..."
echo ""

# Check and install python3-tk
if is_installed python3-tk; then
    echo -e "${GREEN}✓ python3-tk sudah terinstall${NC}"
else
    echo -e "${YELLOW} Menginstall python3-tk...${NC}"
    sudo apt-get update
    sudo apt-get install -y python3-tk
    echo -e "${GREEN}✓ python3-tk berhasil diinstall${NC}"
fi

# Install bleachbit (optional, for advanced cleaning)
if is_installed bleachbit; then
    echo -e "${GREEN}✓ bleachbit sudah terinstall${NC}"
else
    echo -e "${YELLOW} bleachbit tersedia untuk pembersihan lanjutan (opsional)${NC}"
    read -p "Apakah Anda ingin menginstall bleachbit? (y/n): " install_bleachbit
    if [ "$install_bleachbit" = "y" ] || [ "$install_bleachbit" = "Y" ]; then
        sudo apt-get install -y bleachbit
        echo -e "${GREEN}✓ bleachbit berhasil diinstall${NC}"
    fi
fi

echo ""
echo "📁 Menyiapkan file aplikasi..."

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Make Python scripts executable
chmod +x uninstaller_gui.py
chmod +x package_manager.py
chmod +x file_cleaner.py

echo -e "${GREEN}✓ File dibuat executable${NC}"

# Create desktop entry (optional)
echo ""
echo "📝 Membuat desktop entry..."
read -p "Apakah Anda ingin membuat shortcut di desktop? (y/n): " create_desktop

if [ "$create_desktop" = "y" ] || [ "$create_desktop" = "Y" ]; then
    DESKTOP_FILE="$HOME/Desktop/AppUninstaller.desktop"
    
    cat > "$DESKTOP_FILE" << 'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=Linux App Uninstaller
Name[id]=Penghapus Aplikasi Linux
Comment=Hapus aplikasi dan bersihkan sisa file di Linux
Comment[id]=Hapus aplikasi dan bersihkan sisa file di Linux
Exec=sudo python3 /home/AYUNDA/Documents/hapus aplikasi/uninstaller_gui.py
Icon=system-software-install
Terminal=false
Categories=System;PackageManager;
Keywords=uninstall;remove;delete;package;clean;
EOF
    
    chmod +x "$DESKTOP_FILE"
    echo -e "${GREEN}✓ Desktop entry dibuat di: $DESKTOP_FILE${NC}"
fi

echo ""
echo "========================================"
echo -e "${GREEN}🎉 Setup Selesai!${NC}"
echo "========================================"
echo ""
echo "Untuk menjalankan aplikasi:"
echo "  python3 uninstaller_gui.py"
echo ""
echo "⚠️  PENTING: Aplikasi memerlukan akses sudo/root"
echo "   untuk menghapus paket sistem."
echo ""
echo "📖 Lihat README.md untuk informasi lebih lanjut."
echo ""

