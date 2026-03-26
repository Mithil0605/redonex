#!/usr/bin/env python3
"""
Redonex Browser v2.0 - Privacy-first isolated browser
PyQt6 + QtWebEngine + Tor | Kali Linux
"""

import sys, os, subprocess, shutil, tempfile, threading, time, json, random, math
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QTabWidget, QStatusBar, QLabel, QComboBox,
    QToolBar, QDialog, QTextEdit, QScrollArea, QGridLayout, QCheckBox,
    QMessageBox, QFileDialog, QProgressBar, QListWidget, QListWidgetItem,
    QInputDialog, QMenu, QFrame, QSplitter
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (
    QWebEngineProfile, QWebEnginePage, QWebEngineSettings,
    QWebEngineDownloadRequest
)
from PyQt6.QtCore import Qt, QUrl, QSize, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QAction, QKeySequence

from faker import Faker
import requests

MAX_TABS = 15

# ─────────────────────────────────────────────
#  FONTS  (15 options)
# ─────────────────────────────────────────────
FONTS = [
    "Courier New", "DejaVu Sans Mono", "Liberation Mono",
    "Noto Sans", "Ubuntu", "Cantarell", "FreeMono",
    "Nimbus Mono PS", "Monospace", "Terminus",
    "Hack", "Fira Code", "Source Code Pro",
    "JetBrains Mono", "Inconsolata"
]

# ─────────────────────────────────────────────
#  SEARCH ENGINES
# ─────────────────────────────────────────────
SEARCH_ENGINES = {
    "DuckDuckGo":   "https://duckduckgo.com/?q={}",
    "Google":       "https://www.google.com/search?q={}",
    "Torch (.onion)":"http://xmh57jrknzkhv6y3ls3ubitzfqnkrwxhopf5ayieeo2through7vlpa3ad.onion/4a1f6b371c/search.cgi?q={}",
    "Ahmia":        "https://ahmia.fi/search/?q={}",
    "Startpage":    "https://www.startpage.com/search?q={}",
    "Brave Search": "https://search.brave.com/search?q={}",
    "Ecosia":       "https://www.ecosia.org/search?q={}",
}

# ─────────────────────────────────────────────
#  THEMES  (5 dark + 3 light)
# ─────────────────────────────────────────────
THEMES = {
    "Phantom Dark": {
        "mode":"dark","bg":"#0a0a0f","surface":"#12121a","border":"#1e1e2e",
        "accent":"#7c3aed","accent2":"#a78bfa","text":"#e2e8f0","text_dim":"#64748b",
        "tab_active":"#1e1e2e","tab_hover":"#161622",
        "danger":"#ef4444","success":"#22c55e","warning":"#f59e0b",
    },
    "Red Matrix": {
        "mode":"dark","bg":"#080808","surface":"#100a0a","border":"#2a0a0a",
        "accent":"#dc2626","accent2":"#f87171","text":"#fef2f2","text_dim":"#7f1d1d",
        "tab_active":"#1a0808","tab_hover":"#140606",
        "danger":"#ef4444","success":"#22c55e","warning":"#f59e0b",
    },
    "Hacker Green": {
        "mode":"dark","bg":"#050f05","surface":"#0a1a0a","border":"#0d2b0d",
        "accent":"#16a34a","accent2":"#4ade80","text":"#dcfce7","text_dim":"#166534",
        "tab_active":"#0a1f0a","tab_hover":"#081508",
        "danger":"#ef4444","success":"#22c55e","warning":"#f59e0b",
    },
    "Midnight Blue": {
        "mode":"dark","bg":"#020617","surface":"#0f172a","border":"#1e3a5f",
        "accent":"#3b82f6","accent2":"#93c5fd","text":"#e0f2fe","text_dim":"#475569",
        "tab_active":"#0f172a","tab_hover":"#0a1628",
        "danger":"#ef4444","success":"#22c55e","warning":"#f59e0b",
    },
    "Cyberpunk": {
        "mode":"dark","bg":"#0d0015","surface":"#160020","border":"#3d0060",
        "accent":"#ff00ff","accent2":"#00ffff","text":"#f0e0ff","text_dim":"#805090",
        "tab_active":"#200030","tab_hover":"#1a0025",
        "danger":"#ef4444","success":"#22c55e","warning":"#f59e0b",
    },
    "Arctic White": {
        "mode":"light","bg":"#f8fafc","surface":"#ffffff","border":"#e2e8f0",
        "accent":"#0ea5e9","accent2":"#38bdf8","text":"#0f172a","text_dim":"#94a3b8",
        "tab_active":"#e0f2fe","tab_hover":"#f0f9ff",
        "danger":"#ef4444","success":"#16a34a","warning":"#d97706",
    },
    "Clean Light": {
        "mode":"light","bg":"#fafafa","surface":"#ffffff","border":"#d1d5db",
        "accent":"#6366f1","accent2":"#818cf8","text":"#111827","text_dim":"#6b7280",
        "tab_active":"#ede9fe","tab_hover":"#f5f3ff",
        "danger":"#dc2626","success":"#16a34a","warning":"#d97706",
    },
    "Warm Paper": {
        "mode":"light","bg":"#fdf6e3","surface":"#fffdf5","border":"#e8d5a3",
        "accent":"#b45309","accent2":"#d97706","text":"#3b2a1a","text_dim":"#92836a",
        "tab_active":"#fef3c7","tab_hover":"#fffbeb",
        "danger":"#dc2626","success":"#16a34a","warning":"#d97706",
    },
}

def build_stylesheet(t: dict, font: str = "Courier New") -> str:
    return f"""
    * {{ font-family: '{font}', monospace; }}
    QMainWindow, QWidget {{ background: {t['bg']}; color: {t['text']}; }}
    QMenuBar {{ background: {t['surface']}; color: {t['text']}; border-bottom: 1px solid {t['border']}; padding: 2px; }}
    QMenuBar::item:selected {{ background: {t['border']}; border-radius: 4px; }}
    QMenu {{ background: {t['surface']}; color: {t['text']}; border: 1px solid {t['border']}; }}
    QMenu::item:selected {{ background: {t['accent']}; color: white; }}
    QToolBar {{ background: {t['surface']}; border-bottom: 1px solid {t['border']}; padding: 4px 8px; spacing: 3px; }}
    QLineEdit#addressBar {{
        background: {t['bg']}; color: {t['text']};
        border: 1px solid {t['border']}; border-radius: 20px;
        padding: 5px 16px; font-size: 13px;
        selection-background-color: {t['accent']};
    }}
    QLineEdit#addressBar:focus {{ border: 1px solid {t['accent']}; }}
    QPushButton {{
        background: transparent; color: {t['text_dim']};
        border: none; border-radius: 6px; padding: 5px 9px; font-size: 13px;
    }}
    QPushButton:hover {{ background: {t['border']}; color: {t['text']}; }}
    QPushButton#accentBtn {{
        background: {t['accent']}; color: white;
        border-radius: 8px; padding: 5px 12px; font-weight: bold; font-size: 12px;
    }}
    QPushButton#accentBtn:hover {{ background: {t['accent2']}; color: #000; }}
    QPushButton#dangerBtn {{
        background: {t['danger']}; color: white;
        border-radius: 6px; padding: 5px 10px; font-size: 12px;
    }}
    QTabWidget::pane {{ border: none; background: {t['bg']}; }}
    QTabBar::tab {{
        background: {t['surface']}; color: {t['text_dim']};
        border: 1px solid {t['border']}; border-bottom: none;
        padding: 5px 12px; margin-right: 2px;
        border-radius: 6px 6px 0 0; font-size: 11px;
        min-width: 60px; max-width: 150px;
    }}
    QTabBar::tab:selected {{ background: {t['tab_active']}; color: {t['text']}; border-color: {t['accent']}; }}
    QTabBar::tab:hover:!selected {{ background: {t['tab_hover']}; color: {t['text']}; }}
    QStatusBar {{ background: {t['surface']}; color: {t['text_dim']}; border-top: 1px solid {t['border']}; font-size: 11px; }}
    QComboBox {{
        background: {t['surface']}; color: {t['text']};
        border: 1px solid {t['border']}; border-radius: 6px;
        padding: 3px 8px; font-size: 11px;
    }}
    QComboBox QAbstractItemView {{
        background: {t['surface']}; color: {t['text']};
        border: 1px solid {t['border']};
        selection-background-color: {t['accent']};
    }}
    QDialog {{ background: {t['bg']}; color: {t['text']}; }}
    QTextEdit {{
        background: {t['surface']}; color: {t['text']};
        border: 1px solid {t['border']}; border-radius: 6px; font-size: 12px;
    }}
    QListWidget {{
        background: {t['surface']}; color: {t['text']};
        border: 1px solid {t['border']}; border-radius: 6px;
    }}
    QListWidget::item {{ padding: 6px; }}
    QListWidget::item:hover {{ background: {t['border']}; }}
    QListWidget::item:selected {{ background: {t['accent']}; color: white; }}
    QProgressBar {{
        background: {t['border']}; border-radius: 4px; height: 8px; text-align: center; font-size: 10px;
    }}
    QProgressBar::chunk {{ background: {t['accent']}; border-radius: 4px; }}
    QScrollBar:vertical {{ background: {t['bg']}; width: 8px; border-radius: 4px; }}
    QScrollBar::handle:vertical {{ background: {t['border']}; border-radius: 4px; min-height: 20px; }}
    QLabel#identityLabel {{ color: {t['accent2']}; font-size: 11px; padding: 2px 8px; }}
    QLabel#torStatus {{ font-size: 11px; padding: 2px 8px; border-radius: 4px; }}
    """

# ─────────────────────────────────────────────
#  IDENTITY MANAGER
# ─────────────────────────────────────────────
class IdentityManager:
    def __init__(self):
        self.fake = Faker()
        self.current = self._generate()

    def _generate(self):
        gender = random.choice(["Male", "Female", "Non-binary"])
        age    = random.randint(18, 65)
        name   = self.fake.name_female() if gender == "Female" else (
                 self.fake.name_male()   if gender == "Male"   else self.fake.name())
        return {
            "name": name, "email": self.fake.free_email(),
            "phone": self.fake.phone_number(), "country": self.fake.country(),
            "age": age, "gender": gender, "ua": self.fake.user_agent(),
        }

    def rotate(self):
        self.current = self._generate()
        return self.current

    def get(self):
        return self.current

# ─────────────────────────────────────────────
#  TOR CONTROLLER
# ─────────────────────────────────────────────
class TorController:
    def __init__(self):
        self.process = None
        self.running = False

    def start(self):
        try:
            r = subprocess.run(["pgrep", "-x", "tor"], capture_output=True)
            if r.returncode != 0:
                self.process = subprocess.Popen(
                    ["tor"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(4)
            self.running = True
            return True
        except Exception as e:
            print(f"[Tor] {e}"); return False

    def stop(self):
        if self.process:
            self.process.terminate(); self.running = False

    def is_running(self):
        try:
            return subprocess.run(["pgrep", "-x", "tor"], capture_output=True).returncode == 0
        except:
            return False

# ─────────────────────────────────────────────
#  MAC CHANGER
# ─────────────────────────────────────────────
class MacChanger:
    def __init__(self, interface="wlan0"):
        self.interface = interface

    def randomize(self):
        try:
            subprocess.run(["ip","link","set",self.interface,"down"], capture_output=True)
            subprocess.run(["macchanger","-r",self.interface], capture_output=True)
            subprocess.run(["ip","link","set",self.interface,"up"], capture_output=True)
            return True
        except Exception as e:
            print(f"[MAC] {e}"); return False

# ─────────────────────────────────────────────
#  SAFETY CHECKER
# ─────────────────────────────────────────────
class SafetyChecker:
    PHISHING = [
        "login-verify","account-secure","paypal-","bank-verify",
        "signin-","update-account","verify-now","confirm-identity","secure-login"
    ]
    DANGEROUS_EXT = [".exe",".bat",".sh",".ps1",".vbs",".jar",".msi",".cmd"]
    SAFE_EXT = [".pdf",".jpg",".jpeg",".png",".gif",".mp4",".mp3",
                ".zip",".txt",".csv",".docx",".xlsx",".webm"]

    def check_url(self, url: str) -> dict:
        result = {"safe": True, "warnings": []}
        ul = url.lower()
        for kw in self.PHISHING:
            if kw in ul:
                result["safe"] = False
                result["warnings"].append(f"Suspicious pattern: '{kw}'")
        if ul.startswith("http://") and ".onion" not in ul:
            result["warnings"].append("Unencrypted HTTP connection")
        return result

    def check_file(self, path: str) -> dict:
        result = {"safe": True, "warnings": [], "info": []}
        ext  = Path(path).suffix.lower()
        size = os.path.getsize(path) if os.path.exists(path) else 0
        if ext in self.DANGEROUS_EXT:
            result["safe"] = False
            result["warnings"].append(f"Executable file type '{ext}' — dangerous")
        elif ext in self.SAFE_EXT:
            result["info"].append(f"File type '{ext}' appears safe")
        else:
            result["warnings"].append(f"Unknown type '{ext}' — proceed with caution")
        if size > 200 * 1024 * 1024:
            result["warnings"].append(f"Large file: {size//(1024*1024)} MB")
        try:
            with open(path, "rb") as f:
                data = f.read(8192)
            if data:
                freq = [0]*256
                for b in data: freq[b] += 1
                entropy = -sum((c/len(data))*math.log2(c/len(data)) for c in freq if c > 0)
                if entropy > 7.5:
                    result["warnings"].append("High entropy — may be packed/encrypted")
        except:
            pass
        return result

# ─────────────────────────────────────────────
#  BOOKMARK MANAGER
# ─────────────────────────────────────────────
class BookmarkManager:
    def __init__(self):
        self.bookmarks: list[dict] = []

    def add(self, title: str, url: str):
        if not any(b["url"] == url for b in self.bookmarks):
            self.bookmarks.append({"title": title, "url": url})

    def remove(self, url: str):
        self.bookmarks = [b for b in self.bookmarks if b["url"] != url]

    def all(self): return self.bookmarks

# ─────────────────────────────────────────────
#  BROWSER TAB
# ─────────────────────────────────────────────
class BrowserTab(QWebEngineView):
    def __init__(self, profile: QWebEngineProfile, identity: dict):
        super().__init__()
        self._page = QWebEnginePage(profile, self)
        self.setPage(self._page)
        s = self.settings()
        s.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        s.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, False)
        s.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)
        s.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, False)
        s.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
        s.setAttribute(QWebEngineSettings.WebAttribute.ScrollAnimatorEnabled, True)
        self.setHtml(self._home_html(identity))

    def _home_html(self, identity: dict) -> str:
        return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
        <style>
        * {{ margin:0; padding:0; box-sizing:border-box; }}
        body {{
            background:#0a0a0f; color:#a78bfa;
            font-family:'Courier New',monospace;
            display:flex; flex-direction:column;
            align-items:center; justify-content:center;
            min-height:100vh; gap:14px;
        }}
        h1 {{ font-size:3em; letter-spacing:0.3em; color:#7c3aed; text-shadow:0 0 30px #7c3aed55; }}
        .sub {{ color:#475569; font-size:0.8em; letter-spacing:0.2em; }}
        .card {{
            background:#12121a; border:1px solid #1e1e2e;
            border-radius:12px; padding:20px 36px; margin-top:8px;
            font-size:0.82em; line-height:2.2; min-width:360px;
        }}
        .row {{ display:flex; justify-content:space-between; gap:32px; }}
        .lbl {{ color:#64748b; }}
        .val {{ color:#22c55e; }}
        .badge {{
            background:#7c3aed22; color:#a78bfa;
            border:1px solid #7c3aed44; border-radius:20px;
            padding:3px 14px; font-size:0.72em; margin-top:4px;
        }}
        </style></head><body>
        <h1>⬡ REDONEX</h1>
        <div class="sub">ISOLATED · ANONYMOUS · EPHEMERAL</div>
        <div class="card">
          <div class="row"><span class="lbl">Name</span><span class="val">{identity['name']}</span></div>
          <div class="row"><span class="lbl">Email</span><span class="val">{identity['email']}</span></div>
          <div class="row"><span class="lbl">Phone</span><span class="val">{identity['phone']}</span></div>
          <div class="row"><span class="lbl">Age / Gender</span><span class="val">{identity['age']} / {identity['gender']}</span></div>
          <div class="row"><span class="lbl">Country</span><span class="val">{identity['country']}</span></div>
        </div>
        <span class="badge">⬤ Routing via Tor &nbsp;·&nbsp; Session wiped on exit</span>
        </body></html>"""

# ─────────────────────────────────────────────
#  BOOKMARKS DIALOG
# ─────────────────────────────────────────────
class BookmarksDialog(QDialog):
    open_url = pyqtSignal(str)

    def __init__(self, bm: BookmarkManager, theme: dict, parent=None):
        super().__init__(parent)
        self.bm = bm
        self.setWindowTitle("Bookmarks")
        self.setMinimumSize(480, 380)
        layout = QVBoxLayout(self); layout.setContentsMargins(16,16,16,16); layout.setSpacing(10)

        lbl = QLabel("⭐ Bookmarks")
        lbl.setStyleSheet(f"font-size:14px;font-weight:bold;color:{theme['accent2']};")
        layout.addWidget(lbl)

        self.lst = QListWidget()
        self._refresh()
        layout.addWidget(self.lst)

        btns = QHBoxLayout()
        ob = QPushButton("Open");   ob.setObjectName("accentBtn"); ob.clicked.connect(self._open)
        db = QPushButton("Delete"); db.setObjectName("dangerBtn"); db.clicked.connect(self._delete)
        cb = QPushButton("Close");  cb.clicked.connect(self.accept)
        btns.addWidget(ob); btns.addWidget(db); btns.addStretch(); btns.addWidget(cb)
        layout.addLayout(btns)

    def _refresh(self):
        self.lst.clear()
        for b in self.bm.all():
            item = QListWidgetItem(f"⭐  {b['title']}\n    {b['url']}")
            item.setData(Qt.ItemDataRole.UserRole, b["url"])
            self.lst.addItem(item)

    def _open(self):
        item = self.lst.currentItem()
        if item:
            self.open_url.emit(item.data(Qt.ItemDataRole.UserRole))
            self.accept()

    def _delete(self):
        item = self.lst.currentItem()
        if item:
            self.bm.remove(item.data(Qt.ItemDataRole.UserRole))
            self._refresh()

# ─────────────────────────────────────────────
#  IDENTITY DIALOG
# ─────────────────────────────────────────────
class IdentityDialog(QDialog):
    def __init__(self, identity: dict, theme: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Session Identity")
        self.setMinimumWidth(400)
        layout = QVBoxLayout(self); layout.setContentsMargins(20,20,20,20); layout.setSpacing(10)
        lbl = QLabel("⬡ Temporary Identity")
        lbl.setStyleSheet(f"font-size:15px;font-weight:bold;color:{theme['accent2']};")
        layout.addWidget(lbl)
        for k, v in [("Name",identity["name"]),("Email",identity["email"]),
                     ("Phone",identity["phone"]),("Age",str(identity["age"])),
                     ("Gender",identity["gender"]),("Country",identity["country"])]:
            row = QHBoxLayout()
            l = QLabel(f"{k}:"); l.setStyleSheet(f"color:{theme['text_dim']};min-width:70px;")
            v2 = QLabel(v); v2.setStyleSheet(f"color:{theme['text']};")
            row.addWidget(l); row.addWidget(v2); row.addStretch()
            layout.addLayout(row)
        note = QLabel("Generated fresh each session. Nothing persists after exit.")
        note.setStyleSheet(f"color:{theme['text_dim']};font-size:11px;margin-top:8px;")
        note.setWordWrap(True)
        layout.addWidget(note)
        btn = QPushButton("Close"); btn.setObjectName("accentBtn"); btn.clicked.connect(self.accept)
        layout.addWidget(btn)

# ─────────────────────────────────────────────
#  DOWNLOAD DIALOG
# ─────────────────────────────────────────────
class DownloadDialog(QDialog):
    def __init__(self, download: QWebEngineDownloadRequest, checker: SafetyChecker,
                 theme: dict, parent=None):
        super().__init__(parent)
        self.download = download
        self.checker  = checker
        self.setWindowTitle("Download Request")
        self.setMinimumWidth(500)
        layout = QVBoxLayout(self); layout.setContentsMargins(20,20,20,20); layout.setSpacing(10)

        lbl = QLabel("⬇ Download Request")
        lbl.setStyleSheet(f"font-size:14px;font-weight:bold;color:{theme['accent2']};")
        layout.addWidget(lbl)

        filename = download.suggestedFileName()
        url      = download.url().toString()
        layout.addWidget(QLabel(f"File: {filename}"))
        layout.addWidget(QLabel(f"From: {url[:70]}"))

        scan = checker.check_url(url)
        sl = QLabel()
        if scan["safe"] and not scan["warnings"]:
            sl.setText("✅ URL scan: Clean"); sl.setStyleSheet(f"color:{theme['success']};")
        else:
            sl.setText("⚠ " + " | ".join(scan["warnings"])); sl.setStyleSheet(f"color:{theme['warning']};")
        layout.addWidget(sl)

        loc = QHBoxLayout()
        self.save_path = QLineEdit(str(Path.home() / "Downloads" / filename))
        bb = QPushButton("Browse"); bb.clicked.connect(self._browse)
        loc.addWidget(self.save_path); loc.addWidget(bb)
        layout.addLayout(loc)

        self.progress = QProgressBar(); self.progress.setValue(0)
        layout.addWidget(self.progress)

        btns = QHBoxLayout()
        self.dl_btn = QPushButton("Download"); self.dl_btn.setObjectName("accentBtn")
        cb = QPushButton("Cancel"); cb.setObjectName("dangerBtn")
        self.dl_btn.clicked.connect(self._start)
        cb.clicked.connect(self._cancel)
        btns.addWidget(self.dl_btn); btns.addWidget(cb)
        layout.addLayout(btns)

        download.downloadProgress.connect(self._on_progress)
        download.isFinishedChanged.connect(self._on_finished)

    def _browse(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save File", self.save_path.text())
        if path: self.save_path.setText(path)

    def _start(self):
        self.dl_btn.setEnabled(False)
        p = Path(self.save_path.text())
        self.download.setDownloadFileName(p.name)
        self.download.setDownloadDirectory(str(p.parent))
        self.download.accept()

    def _cancel(self):
        self.download.cancel(); self.reject()

    def _on_progress(self, received, total):
        if total > 0: self.progress.setValue(int(received * 100 / total))

    def _on_finished(self):
        if self.download.isFinished():
            path = str(Path(self.download.downloadDirectory()) / self.download.downloadFileName())
            scan = self.checker.check_file(path)
            if not scan["safe"]:
                msg = QMessageBox(self)
                msg.setWindowTitle("⚠ File Scan Warning")
                msg.setText("Downloaded file scan:\n\n" + "\n".join(scan["warnings"]))
                msg.exec()
            self.progress.setValue(100)
            self.accept()

# ─────────────────────────────────────────────
#  DEV TOOLS DIALOG
# ─────────────────────────────────────────────
class DevToolsDialog(QDialog):
    def __init__(self, tab: BrowserTab, theme: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Developer Tools")
        self.setMinimumSize(900, 600)
        layout = QVBoxLayout(self); layout.setContentsMargins(8,8,8,8)
        lbl = QLabel("🛠 Developer Tools")
        lbl.setStyleSheet(f"font-size:13px;font-weight:bold;color:{theme['accent2']};padding:4px;")
        layout.addWidget(lbl)
        self.dev_view = QWebEngineView()
        tab.page().setDevToolsPage(self.dev_view.page())
        layout.addWidget(self.dev_view)
        cb = QPushButton("Close"); cb.setObjectName("accentBtn"); cb.clicked.connect(self.accept)
        layout.addWidget(cb)

# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────
class RedonexBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Redonex")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 800)

        self.identity_mgr        = IdentityManager()
        self.tor                 = TorController()
        self.mac_changer         = MacChanger("wlan0")
        self.safety              = SafetyChecker()
        self.bookmarks           = BookmarkManager()
        self.current_font        = FONTS[0]
        self.current_theme_name  = "Phantom Dark"
        self.theme               = THEMES[self.current_theme_name]

        # Ephemeral profile
        self.temp_dir = tempfile.mkdtemp(prefix="redonex_")
        self.profile  = QWebEngineProfile("redonex_session", self)
        self.profile.setCachePath(self.temp_dir)
        self.profile.setPersistentStoragePath(self.temp_dir)
        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        self.profile.downloadRequested.connect(self._on_download_requested)

        self._build_ui()
        self._build_menu()
        self._apply_theme()
        self._startup_sequence()

    # ── UI ───────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        ml = QVBoxLayout(central); ml.setContentsMargins(0,0,0,0); ml.setSpacing(0)

        tb = QToolBar(); tb.setMovable(False); tb.setIconSize(QSize(16,16))
        self.addToolBar(tb)

        # Nav buttons
        self.btn_back    = QPushButton("←"); self.btn_back.setFixedSize(32,32)
        self.btn_forward = QPushButton("→"); self.btn_forward.setFixedSize(32,32)
        self.btn_refresh = QPushButton("↻"); self.btn_refresh.setFixedSize(32,32)
        self.btn_home    = QPushButton("⌂"); self.btn_home.setFixedSize(32,32)
        for b in [self.btn_back,self.btn_forward,self.btn_refresh,self.btn_home]:
            tb.addWidget(b)
        tb.addSeparator()

        # Search engine
        self.search_engine_combo = QComboBox()
        self.search_engine_combo.addItems(list(SEARCH_ENGINES.keys()))
        self.search_engine_combo.setFixedWidth(115)
        tb.addWidget(self.search_engine_combo)

        # Address bar
        self.address_bar = QLineEdit()
        self.address_bar.setObjectName("addressBar")
        self.address_bar.setPlaceholderText("URL or search...")
        self.address_bar.returnPressed.connect(self._navigate)
        tb.addWidget(self.address_bar)
        tb.addSeparator()

        # Tor status
        self.tor_label = QLabel("⬤ Tor"); self.tor_label.setObjectName("torStatus")
        tb.addWidget(self.tor_label)

        # Identity
        btn_id = QPushButton("👤"); btn_id.setFixedSize(32,32)
        btn_id.setToolTip("View Identity"); btn_id.clicked.connect(self._show_identity)
        tb.addWidget(btn_id)

        self.btn_new_id = QPushButton("🔄"); self.btn_new_id.setFixedSize(32,32)
        self.btn_new_id.setObjectName("accentBtn")
        self.btn_new_id.setToolTip("Rotate Identity"); self.btn_new_id.clicked.connect(self._rotate_identity)
        tb.addWidget(self.btn_new_id)

        # Bookmarks
        btn_bm = QPushButton("⭐"); btn_bm.setFixedSize(32,32)
        btn_bm.setToolTip("Bookmarks"); btn_bm.clicked.connect(self._show_bookmarks)
        tb.addWidget(btn_bm)

        btn_add_bm = QPushButton("➕"); btn_add_bm.setFixedSize(32,32)
        btn_add_bm.setToolTip("Add Bookmark"); btn_add_bm.clicked.connect(self._add_bookmark)
        tb.addWidget(btn_add_bm)
        tb.addSeparator()

        # Theme
        self.theme_selector = QComboBox()
        self.theme_selector.addItems(list(THEMES.keys()))
        self.theme_selector.setFixedWidth(120)
        self.theme_selector.currentTextChanged.connect(self._change_theme)
        tb.addWidget(self.theme_selector)

        # Font
        self.font_selector = QComboBox()
        self.font_selector.addItems(FONTS)
        self.font_selector.setFixedWidth(140)
        self.font_selector.currentTextChanged.connect(self._change_font)
        tb.addWidget(self.font_selector)

        # Fullscreen
        btn_fs = QPushButton("⛶"); btn_fs.setFixedSize(32,32)
        btn_fs.setToolTip("Toggle Fullscreen (F11)"); btn_fs.clicked.connect(self._toggle_fullscreen)
        tb.addWidget(btn_fs)

        # Dev tools
        btn_dev = QPushButton("🛠"); btn_dev.setFixedSize(32,32)
        btn_dev.setToolTip("Developer Tools (F12)"); btn_dev.clicked.connect(self._open_devtools)
        tb.addWidget(btn_dev)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setDocumentMode(True)
        self.tabs.tabCloseRequested.connect(self._close_tab)
        self.tabs.currentChanged.connect(self._on_tab_change)
        ml.addWidget(self.tabs)

        new_tab_btn = QPushButton("+"); new_tab_btn.setFixedSize(28,22)
        new_tab_btn.clicked.connect(self._new_tab)
        self.tabs.setCornerWidget(new_tab_btn, Qt.Corner.TopRightCorner)

        # Status bar
        self.status = QStatusBar(); self.setStatusBar(self.status)
        identity = self.identity_mgr.get()
        self.id_status = QLabel(
            f"⬡ {identity['name']}  ·  {identity['email']}  ·  {identity['age']} {identity['gender']}")
        self.id_status.setObjectName("identityLabel")
        self.status.addPermanentWidget(self.id_status)

        # Connect nav
        self.btn_back.clicked.connect(lambda: self._current_tab() and self._current_tab().back())
        self.btn_forward.clicked.connect(lambda: self._current_tab() and self._current_tab().forward())
        self.btn_refresh.clicked.connect(lambda: self._current_tab() and self._current_tab().reload())
        self.btn_home.clicked.connect(self._go_home)

        self._new_tab()

    def _build_menu(self):
        mb = self.menuBar()

        # File
        fm = mb.addMenu("File")
        fm.addAction("New Tab",    self._new_tab,  QKeySequence("Ctrl+T"))
        fm.addAction("Close Tab",  lambda: self._close_tab(self.tabs.currentIndex()), QKeySequence("Ctrl+W"))
        fm.addSeparator()
        fm.addAction("Quit", self.close, QKeySequence("Ctrl+Q"))

        # View
        vm = mb.addMenu("View")
        vm.addAction("Toggle Fullscreen", self._toggle_fullscreen, QKeySequence("F11"))
        vm.addSeparator()
        vm.addAction("Zoom In",    lambda: self._current_tab().setZoomFactor(min(self._current_tab().zoomFactor()+0.1, 3.0)), QKeySequence("Ctrl++"))
        vm.addAction("Zoom Out",   lambda: self._current_tab().setZoomFactor(max(self._current_tab().zoomFactor()-0.1, 0.3)), QKeySequence("Ctrl+-"))
        vm.addAction("Reset Zoom", lambda: self._current_tab().setZoomFactor(1.0), QKeySequence("Ctrl+0"))

        # Tools
        tm = mb.addMenu("Tools")
        tm.addAction("Developer Tools",  self._open_devtools, QKeySequence("F12"))
        tm.addAction("Bookmarks",        self._show_bookmarks, QKeySequence("Ctrl+B"))
        tm.addAction("View Identity",    self._show_identity)
        tm.addAction("Rotate Identity",  self._rotate_identity, QKeySequence("Ctrl+Shift+I"))

        # Help
        hm = mb.addMenu("Help")
        hm.addAction("About Redonex", self._show_about)

    # ── STARTUP ──────────────────────────────
    def _startup_sequence(self):
        self.status.showMessage("Initializing Redonex...")

        def run():
            self.mac_changer.randomize()
            ok = self.tor.start()
            QTimer.singleShot(0, lambda: self._post_startup(ok))

        threading.Thread(target=run, daemon=True).start()

    def _post_startup(self, tor_ok: bool):
        col = self.theme["success"] if tor_ok else self.theme["danger"]
        txt = "⬤ Tor: ON" if tor_ok else "⬤ Tor: OFF"
        self.tor_label.setText(txt)
        self.tor_label.setStyleSheet(f"color:{col};font-size:11px;padding:2px 8px;")
        msg = "Redonex ready — anonymous session active" if tor_ok else "⚠ Tor unavailable"
        self.status.showMessage(msg, 5000)

    # ── TABS ─────────────────────────────────
    def _new_tab(self, url: str = None):
        if self.tabs.count() >= MAX_TABS:
            QMessageBox.warning(self, "Tab Limit", f"Maximum {MAX_TABS} tabs allowed."); return None
        identity = self.identity_mgr.get()
        tab = BrowserTab(self.profile, identity)
        tab.titleChanged.connect(lambda t, tab=tab: self._update_tab_title(tab, t))
        tab.urlChanged.connect(self._on_url_change)
        tab.loadStarted.connect(lambda: self.status.showMessage("Loading..."))
        tab.loadFinished.connect(self._on_load_finished)
        idx = self.tabs.addTab(tab, "New Tab")
        self.tabs.setCurrentIndex(idx)
        if url: tab.setUrl(QUrl(url))
        return tab

    def _close_tab(self, idx: int):
        if self.tabs.count() > 1:
            w = self.tabs.widget(idx); self.tabs.removeTab(idx)
            if w: w.deleteLater()
        else:
            self._go_home()

    def _current_tab(self) -> BrowserTab:
        return self.tabs.currentWidget()

    def _on_tab_change(self, idx):
        tab = self.tabs.widget(idx)
        if tab: self.address_bar.setText(tab.url().toString())

    def _update_tab_title(self, tab: BrowserTab, title: str):
        idx = self.tabs.indexOf(tab)
        if idx >= 0:
            self.tabs.setTabText(idx, (title[:16]+"…") if len(title)>16 else (title or "New Tab"))

    # ── NAVIGATION ───────────────────────────
    def _navigate(self):
        raw = self.address_bar.text().strip()
        if not raw: return

        check = self.safety.check_url(raw)
        if not check["safe"]:
            msg = QMessageBox(self)
            msg.setWindowTitle("⚠ Safety Warning")
            msg.setText("Suspicious URL:\n\n" + "\n".join(check["warnings"]))
            msg.setStandardButtons(QMessageBox.StandardButton.Abort | QMessageBox.StandardButton.Ignore)
            if msg.exec() == QMessageBox.StandardButton.Abort: return

        if raw.endswith(".onion"):
            url = f"http://{raw}" if not raw.startswith("http") else raw
        elif raw.startswith("http://") or raw.startswith("https://"):
            url = raw
        elif "." in raw and " " not in raw:
            url = f"https://{raw}"
        else:
            engine = SEARCH_ENGINES.get(self.search_engine_combo.currentText(),
                                        SEARCH_ENGINES["DuckDuckGo"])
            url = engine.format(requests.utils.quote(raw))

        tab = self._current_tab()
        if tab: tab.setUrl(QUrl(url))

    def _go_home(self):
        tab = self._current_tab()
        if tab:
            tab.setHtml(tab._home_html(self.identity_mgr.get()))
            self.address_bar.clear()

    def _on_url_change(self, url: QUrl):
        tab = self._current_tab()
        if tab and tab.url() == url:
            self.address_bar.setText(url.toString())

    def _on_load_finished(self, ok: bool):
        self.status.showMessage("" if ok else "Page load failed", 0 if ok else 2000)

    # ── BOOKMARKS ────────────────────────────
    def _add_bookmark(self):
        tab = self._current_tab()
        if not tab: return
        self.bookmarks.add(tab.title() or tab.url().toString(), tab.url().toString())
        self.status.showMessage(f"⭐ Bookmarked", 2000)

    def _show_bookmarks(self):
        dlg = BookmarksDialog(self.bookmarks, self.theme, self)
        dlg.open_url.connect(lambda url: self._new_tab(url))
        dlg.exec()

    # ── IDENTITY ─────────────────────────────
    def _show_identity(self):
        IdentityDialog(self.identity_mgr.get(), self.theme, self).exec()

    def _rotate_identity(self):
        identity = self.identity_mgr.rotate()
        self.id_status.setText(
            f"⬡ {identity['name']}  ·  {identity['email']}  ·  {identity['age']} {identity['gender']}")
        self.status.showMessage("New identity generated", 3000)

    # ── THEME / FONT ─────────────────────────
    def _change_theme(self, name: str):
        self.current_theme_name = name
        self.theme = THEMES[name]
        self._apply_theme()

    def _change_font(self, font: str):
        self.current_font = font
        self._apply_theme()

    def _apply_theme(self):
        self.setStyleSheet(build_stylesheet(self.theme, self.current_font))
        col = self.theme["success"] if self.tor.is_running() else self.theme["danger"]
        self.tor_label.setStyleSheet(f"color:{col};font-size:11px;padding:2px 8px;")

    # ── FULLSCREEN ───────────────────────────
    def _toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    # ── DEV TOOLS ────────────────────────────
    def _open_devtools(self):
        tab = self._current_tab()
        if tab: DevToolsDialog(tab, self.theme, self).exec()

    # ── DOWNLOADS ────────────────────────────
    def _on_download_requested(self, download: QWebEngineDownloadRequest):
        DownloadDialog(download, self.safety, self.theme, self).exec()

    # ── ABOUT ────────────────────────────────
    def _show_about(self):
        QMessageBox.information(self, "About Redonex",
            "⬡ Redonex Browser v2.0\n\n"
            "Privacy-first isolated browser — Kali Linux\n"
            "Python · PyQt6 · Tor\n\n"
            "• Tor routing (.onion + .com)\n"
            "• Ephemeral session — zero persistence\n"
            "• MAC randomization on launch\n"
            "• Fake identity: name, email, age, gender\n"
            "• URL + file safety scanner\n"
            "• Download scanner with prompt\n"
            "• 8 themes · 15 fonts · up to 15 tabs\n"
            "• Bookmarks (session only)\n"
            "• Web developer tools (F12)\n"
            "• Fullscreen support (F11)\n"
            "• 7 search engines incl. Tor-native")

    # ── WIPE ON EXIT ─────────────────────────
    def closeEvent(self, event):
        self.status.showMessage("Wiping session...")
        try:
            self.profile.clearAllVisitedLinks()
            self.profile.clearHttpCache()
            self.profile.cookieStore().deleteAllCookies()
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir, ignore_errors=True)
            self.tor.stop()
            print("[Redonex] ✓ Session wiped. No data remains.")
        except Exception as e:
            print(f"[Wipe] {e}")
        event.accept()

# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    os.environ.setdefault(
        "QTWEBENGINE_CHROMIUM_FLAGS",
        "--no-sandbox --disable-gpu "
        "--proxy-server=socks5://127.0.0.1:9050 "
        "--disable-features=IsolateOrigins,site-per-process"
    )
    app = QApplication(sys.argv)
    app.setApplicationName("Redonex")
    window = RedonexBrowser()
    window.show()
    sys.exit(app.exec())
