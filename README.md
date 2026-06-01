# ⬡ Redonex Browser v2.0

Privacy-first isolated browser for Kali Linux.
Built with Python + PyQt6 + Tor.
This project is licensed under the Apache License 2.0 - see the LICENSE file for details.

## Features
- Tor routing (.onion + .com)
- 7 search engines: DuckDuckGo, Google, Torch, Ahmia, Startpage, Brave, Ecosia
- 8 themes: 5 dark + 3 light
- 15 fonts
- Up to 15 tabs
- Fake identity: name, email, phone, age, gender (fresh each session)
- MAC randomization on launch
- URL + file safety scanner
- Download prompt with file scan
- Bookmarks (session only)
- Web developer tools (F12)
- Fullscreen (F11) + normal mode
- Zero data saved on exit

## Run
```bash
sudo bash launch.sh
```

## Keyboard Shortcuts
| Action | Shortcut |
|--------|----------|
| New Tab | Ctrl+T |
| Close Tab | Ctrl+W |
| Zoom In | Ctrl++ |
| Zoom Out | Ctrl+- |
| Reset Zoom | Ctrl+0 |
| Bookmarks | Ctrl+B |
| Developer Tools | F12 |
| Fullscreen | F11 |
| Rotate Identity | Ctrl+Shift+I |
| Quit | Ctrl+Q |



Installation
🔹 Option 1: Git Clone (Recommended)
git clone https://github.com/Mithil0605/redonex.git
cd redonex
chmod +x install.sh
./install.sh
./launch.sh
🔹 Option 2: APT (.deb)
wget https://github.com/Mithil0605/redonex/releases/latest/download/redonex_pkg.deb
sudo dpkg -i redonex_pkg.deb
redonex
Requirements
sudo apt update && sudo apt install -y tor macchanger python3-pip python3-pyqt6 python3-pyqt6.qtwebengine && pip3 install stem faker requests pyqt6 pyqt6-qt6 --break-system-packages && sudo service tor start && tor --version && macchanger --version

