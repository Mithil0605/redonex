# ⬡ Redonex Browser v2.0

Privacy-first isolated browser for Kali Linux.
Built with Python + PyQt6 + Tor.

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

---

## Deployment Guide

### Option 1 — Share as ZIP (simplest)
```bash
cd /home/rootuser
zip -r redonex.zip redonex/
```
Upload to GitHub or share directly. Users run:
```bash
unzip redonex.zip && cd redonex && sudo bash launch.sh
```

### Option 2 — GitHub Releases (recommended)
```bash
cd /home/rootuser/redonex
git init
git add .
git commit -m "Redonex v2.0"
git remote add origin https://github.com/YOURUSERNAME/redonex.git
git push -u origin main
```
Then on GitHub: Releases → New Release → upload zip. Users download from your releases page.

### Option 3 — PyInstaller single binary
```bash
pip3 install pyinstaller --break-system-packages
pyinstaller --onefile --name redonex browser.py
# Output: dist/redonex
```
Users just run `./redonex` — no Python needed.

### Option 4 — .deb package
```bash
mkdir -p redonex-pkg/DEBIAN redonex-pkg/usr/local/lib/redonex
cp browser.py launch.sh redonex-pkg/usr/local/lib/redonex/
cat > redonex-pkg/DEBIAN/control << EOF
Package: redonex
Version: 2.0
Architecture: amd64
Maintainer: You <you@email.com>
Depends: python3, python3-pyqt6, python3-pyqt6.qtwebengine, tor, macchanger
Description: Privacy-first isolated browser
EOF
dpkg-deb --build redonex-pkg redonex_2.0_amd64.deb
```
Users install with: `sudo dpkg -i redonex_2.0_amd64.deb`

## Where to distribute
- **GitHub Releases** — free, trusted, version control built in
- **itch.io** — easy download page for tools/apps
- **Your own site** — free hosting on Vercel/Netlify with a landing page
