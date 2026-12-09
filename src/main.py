import os
import sys
import re
import html
import json
import traceback
import tempfile
import webbrowser
import subprocess
import datetime
from pathlib import Path
from typing import Any

if sys.platform == "linux":
    os.environ["QT_QUICK_BACKEND"] = "software"
    os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"

from PySide6.QtCore import (
    Qt, QTimer, QUrl, QDir, QRegularExpression, QSize, QMarginsF,
    QCoreApplication, QEventLoop, QRectF
)
from PySide6.QtGui import (
    QFont, QTextCursor, QTextDocument, QShortcut, QKeySequence,
    QColor, QSyntaxHighlighter, QTextCharFormat, QIcon, QPixmap,
    QCursor, QAction, QGuiApplication, QDesktopServices, QFontDatabase,
    QPainter, QPageLayout, QPageSize, QTextBlockUserData,
    QPen, QFontMetrics
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QPlainTextEdit,
    QHBoxLayout, QTabBar, QStackedWidget, QToolButton, QSizePolicy,
    QLabel, QGridLayout, QSplitter, QFileDialog, QDialog,
    QLineEdit, QPushButton, QMessageBox, QTabWidget, QTableWidget,
    QTableWidgetItem, QMenu, QCheckBox, QFrame, QScrollArea,
    QFormLayout, QSpinBox, QComboBox, QTextBrowser
)

from logger import (
    debug,
    success,
    info,
    warning,
    error,
    title,
    website
)

def resource_path(relative_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def user_data_path(*relative_path: str) -> str:
    if sys.platform == "win32":
        base_path = Path(
            os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming"
        )
    elif sys.platform == "darwin":
        base_path = Path.home() / "Library" / "Application Support"
    else:
        xdg_path = os.environ.get("XDG_CONFIG_HOME")
        if xdg_path and Path(xdg_path).is_absolute() and xdg_path != "/":
            base_path = Path(xdg_path)
        else:
            base_path = Path.home() / ".config"

    app_path = base_path / "annaScript Studio"
    app_path.mkdir(parents=True, exist_ok=True)
    target_path = app_path.joinpath(*relative_path)

    if relative_path:
        target_path.parent.mkdir(parents=True, exist_ok=True)

    return str(target_path)

# Constants
CURRENT_VERSION = "v1.3.2"
CURRENT_ANNASCRIPT_VERSION = "v1.2.3"

# change these if you've forked the repo
REPO_OWNER = "hasderhi"
REPO_NAME = "annascript-studio"

# needed to prevent the preview from opening web links internally
WEB_DOMAIN_REGEX = re.compile(
    r'(?:^|/|//)([a-z0-9]+([\-.][a-z0-9]+)*\.[a-z]{2,})(?::[0-9]+)?(?:/.*)?$', 
    re.IGNORECASE
)

# allowed extensions, everything else will not be opened by the preview.
# this is only a draft, will revisit it when the asset logic is implemented.
LOCAL_ASSET_EXTENSIONS = {
    '.html', '.htm', '.xhtml', '.xml', '.json', '.js', '.css',
    '.txt', '.md', '.pdf', '.csv', '.tsv',
    '.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp', '.bmp', '.ico', '.tiff',
    '.mp3', '.wav', '.ogg', '.m4a', '.flac', '.aac',
    '.mp4', '.webm', '.ogv', '.mov', '.avi', '.mkv'
}

SPELLCHECK_LANGUAGES = {
    "English": "en",
    "Deutsch": "de",
    "Español": "es",
    "Français": "fr",
    "Italiano": "it",
}

USER_DICTIONARY_PATH = user_data_path("dicts/user.txt")

ICON_MAPPING = {
    "Compile Now": "play.png",
    "Update Preview": "refresh.png",

    "Save": "save.png",
    "Save as": "file-symlink.png",
    "Open": "folder-open.png",
    "New": "file-plus.png",
    
    "Undo": "undo-2.png",
    "Redo": "redo-2.png",
    "Find": "search.png",
    "Find / Replace": "replace.png",
    
    "Cut": "scissors.png",
    "Copy": "copy.png",
    "Paste": "clipboard.png",
    "Select All": "mouse-pointer-click.png",
    
    "Bold": "bold.png",
    "Italic": "italic.png",
    "Underline": "underline.png",
    "Super": "superscript.png",
    "Sub": "subscript.png",
    "Center": "align-center.png",
    "Bold and Italic": "type.png",
    "Marker": "flag.png",
    "Highlight": "highlighter.png",
    "Comment": "message-square.png",
    "Code": "code.png",
    "Code Block": "code.png",

    "Title": "type.png",
    "Heading": "heading.png",
    "Box": "box.png",
    "Box Warning": "alert-triangle.png",
    "Box Danger": "alert-octagon.png",
    "Box Info": "info.png",
    "Note": "sticky-note.png",
    "Table": "table.png",
    "Pie Chart": "pie-chart.png",
    "Bar Chart": "bar-chart.png",
    "Root": "radical.png",
    "Fraction": "divide.png",
    "Definition": "book-open.png",
    "Coordinates": "move-3d.png",

    "Access Dictionaries": "book-marked.png",
    "Open Dictionary Source": "globe.png",
    
    "Export File": "file-down.png",
    "Export File as PDF": "file-text.png",
    "Print": "printer.png",
    "Copy HTML": "file-code.png",

    "Cleanup temporary directories": "trash-2.png",
    "Open application directory": "folder-archive.png",
    "Open temporary directory": "folder-clock.png",
    "Open themes directory": "palette.png",
    "Settings": "settings.png",
    "Show welcome page": "smile.png",

    "Report a Bug": "bug.png",
    "GitHub": "folder-git-2.png",
    "About this Application": "circle-question-mark.png",
    "License": "scale.png",
    "Reference && Manual": "book-marked.png",
    "Developer Website": "globe.png",
    "Developer GitHub": "git-branch.png",
    "Latest Release": "gift.png"
}

DEFAULT_PATH = f"{QDir.homePath()}/Documents"

GUIDE_CSS = """
    body { color: #D4D4D4; font-size: 13px; }
    h1 { color: #FFFFFF; font-size: 20px; }
    h2 { color: #FFFFFF; font-size: 16px; margin-top: 18px; }
    a { color: #b83b3b; }
    code { background-color: #2D2D2D; color: #E0E0E0; font-family: Consolas, monospace; }
    pre { background-color: #1E1E1E; color: #E0E0E0; font-family: Consolas, monospace; }
    th { background-color: #2D2D2D; color: #FFFFFF; }
"""

SETTINGS = {
    "General": {
        # "author-name": (None, "Default author name", "text", None, ""),
        # "default-theme": (None, "Default theme", "dropdown", ["Accessible", "Cyberpunk", "Default", "Essay", "Essay-Pro", "Essay-Print", 
        #                                                       "Forest", "Notes", "Pastel", "Retro", "Solarized"], "Default"),
        # "start-with-darkmode-as-default": (None, "Start documents in dark mode", "checkbox", None, False),
    },
    "Spell Check": {
        "enable-spellcheck": (None, "Enable spell checking", "checkbox", None, False),
        "spellcheck-language": (None, "Language", "dropdown", ["English", "Deutsch", "Español", "Français", "Italiano"], "English"),
    },
    "Rendering": {
        "disable-realtime": (None, "Disable real-time preview", "checkbox", None, False),
    },
    "View": {
        "font-size": (None, "Editor font size", "spinbox", [1, 200], 12),
    },
    "Advanced": {
        "update-check": (None, "Check for updates", "checkbox", None, True),
    #     "safe-mode": (None, "Enable safe mode", "checkbox", None, False)
    }
}

title(CURRENT_VERSION)
website()

# helpers
def _p(html):
    return f"<p>{html}</p>"

def _code(src):
    return "<pre>" + html.escape(src.strip("\n"), quote=False) + "</pre>"

def _table(rows, header=None):
    out = '<table cellspacing="0" cellpadding="5" width="100%">'
    if header:
        out += "<tr>" + "".join(f'<th align="left">{h}</th>' for h in header) + "</tr>"
    for first, *rest in rows:
        out += f"<tr><td><code>{first}</code></td>"
        out += "".join(f"<td>{c}</td>" for c in rest) + "</tr>"
    return out + "</table>"

def execute_path() -> str:
    if hasattr(sys, "_MEIPASS"):
        path = sys._MEIPASS
    else:
        path = os.path.abspath(".")
    return os.path.join(path)

def open_file_or_dir(path):
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.run(["open", path])
    else:
        subprocess.run(["xdg-open", path])

def get_latest_version(repo_owner, repo_name):
    headers = {
        "User-Agent": "annaScript-Studio-Updater"
    }
    try:
        if not do_not_check_for_updates:
            url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/releases/latest"
            response = requests.get(url, timeout=(3.05, 5), headers=headers)
            response.raise_for_status()
            return response.json()["tag_name"]
        else:
            debug("Checking for updates is disabled, skipping...")
            return None
    except:
        warning("Could not determine latest release, skipping...")
        return None

def get_white_icon(icon_path):
    # easier than recoloring all icons
    pixmap = QPixmap(icon_path)
    if pixmap.isNull():
        return QIcon()

    painter = QPainter(pixmap)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), QColor("#FFFFFF"))
    painter.end()
    
    return QIcon(pixmap)

class SplashScreen(QWidget):
    SIZE = 400
    RADIUS = 28
    ICON_SIZE = 96
    LOGO_SIZE = 100
    ATTRIBUTION_COLOR = QColor("#a0a0a0")

    BG_COLOR = QColor("#2b2b2b")
    BORDER_COLOR = QColor("#3c3c3c")
    TITLE_COLOR = QColor("#ffffff")
    STATUS_COLOR = QColor("#a0a0a0")

    def __init__(self, icon_path: str, app_name: str, logo_path: str):
        super().__init__(
            None,
            Qt.WindowType.SplashScreen
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(self.SIZE, self.SIZE)

        self._app_name = app_name
        self._status = ""

        screen = QGuiApplication.primaryScreen()
        dpr = screen.devicePixelRatio()

        pixmap = QPixmap(icon_path)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                int(self.ICON_SIZE * dpr), int(self.ICON_SIZE * dpr),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            pixmap.setDevicePixelRatio(dpr)
        self._icon = pixmap

        self._logo = QPixmap(logo_path)
        if not self._logo.isNull():
            self._logo = self._logo.scaled(
                self.LOGO_SIZE,
                self.LOGO_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

        self._title_font = QFont()
        self._title_font.setPointSize(20)
        self._title_font.setBold(True)

        self._attribution_font = QFont()
        self._attribution_font.setPointSize(8)

        self._status_font = QFont()
        self._status_font.setPointSize(9)

        self.move(screen.availableGeometry().center() - self.rect().center())

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        p.setPen(QPen(self.BORDER_COLOR, 1))
        p.setBrush(self.BG_COLOR)
        p.drawRoundedRect(
            QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5),
            self.RADIUS, self.RADIUS,
        )

        if not self._icon.isNull():
            dpr = self._icon.devicePixelRatio()
            w = self._icon.width() / dpr
            h = self._icon.height() / dpr
            x = int((self.width() - w) / 2)
            y = int(64 + (self.ICON_SIZE - h) / 2)
            p.drawPixmap(x, y, self._icon)

        p.setFont(self._title_font)
        p.setPen(self.TITLE_COLOR)
        p.drawText(
            QRectF(0, 182, self.width(), 36),
            Qt.AlignmentFlag.AlignCenter, self._app_name,
        )

        attribution_text = "An application by"

        p.setFont(self._attribution_font)
        p.setPen(self.ATTRIBUTION_COLOR)

        text_height = 20
        logo_height = self._logo.height() if not self._logo.isNull() else 0
        spacing = 8 if logo_height else 0
        content_height = text_height + spacing + logo_height
        top = 218
        bottom = self.height() - 84

        start_y = top + ((bottom - top - content_height) / 2)

        p.drawText(
            QRectF(0, start_y, self.width(), text_height),
            Qt.AlignmentFlag.AlignCenter,
            attribution_text,
        )

        if not self._logo.isNull():
            x = int((self.width() - self._logo.width()) / 2)
            y = int(start_y + text_height + spacing)
            p.drawPixmap(x, y, self._logo)

        p.setFont(self._status_font)
        p.setPen(self.STATUS_COLOR)
        text = QFontMetrics(self._status_font).elidedText(
            self._status, Qt.TextElideMode.ElideRight, self.width() - 48
        )
        p.drawText(
            QRectF(24, self.height() - 64, self.width() - 48, 20),
            Qt.AlignmentFlag.AlignCenter, text,
        )

    def show(self):
        super().show()
        self.raise_()
        QCoreApplication.processEvents(QEventLoop.ProcessEventsFlag.ExcludeUserInputEvents)

    def set_status(self, text: str):
        self._status = text
        self.repaint()
        QCoreApplication.processEvents(QEventLoop.ProcessEventsFlag.ExcludeUserInputEvents)

_splash = None

def splash_status(text: str):
    if _splash is not None and _splash.isVisible():
        _splash.set_status(text)

def splash_hide():
    if _splash is not None:
        _splash.hide()

def splash_show():
    if _splash is not None:
        _splash.show()

def splash_close():
    global _splash
    if _splash is not None:
        _splash.close()
        _splash.deleteLater()
        _splash = None

QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
app = QApplication.instance() or QApplication(sys.argv)
app.setWindowIcon(QIcon(resource_path("res/annascriptstudio.png")))
_splash = SplashScreen(resource_path("res/annascriptstudio.png"), f"annaScript Studio {CURRENT_VERSION}", resource_path("res/apbl.png"))
_splash.show()

# the heavy stuff
splash_status("Loading libraries...")
import requests
from packaging.version import Version
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from symspellpy import SymSpell, Verbosity

splash_status("Loading compiler...")
from compiler_api import (
    render_to_tempfile,
    cleanup_instance_directory,
    cleanup_force,
    export_standalone_html,
    build_standalone_html,
    BASE_DIR,
    THEMES_SRC
)

class SettingsManager:
    def __init__(self, defaults: dict):
        self.defaults = defaults
        self.defaults_flat = self._flatten_defaults(defaults)

        self.settings = {}
        self.load_warning = None

        self.settings = self.load_settings()

    @staticmethod
    def _flatten_defaults(config: dict) -> dict:
        result = {}

        for category in config.values():
            for key, info in category.items():
                result[key] = info[4]

        return result

    @staticmethod
    def _get_path() -> Path:
        return Path(user_data_path(
            "settings/settings.json"
        ))

    def validate_settings(self, data: dict) -> dict:
        """
        sigh... to what extent a programmer must go just to protect the user from themselves...
        """
        if not isinstance(data, dict):
            raise ValueError("Settings file must contain a JSON object.")

        validated = self.defaults_flat.copy()

        for category in self.defaults.values():
            for key, info in category.items():
                connector, label, widget_type, options, default = info
                # missing settings retain their defaults
                if key not in data:
                    continue
                value = data[key]
                if widget_type == "spinbox":
                    if type(value) is not int:
                        raise ValueError(
                            f"'{key}' must be an integer, "
                            f"got {type(value).__name__}."
                        )
                    if options and len(options) == 2:
                        minimum, maximum = options
                        if not minimum <= value <= maximum:
                            raise ValueError(
                                f"'{key}' must be between "
                                f"{minimum} and {maximum}, got {value}."
                            )
                elif widget_type == "checkbox":
                    if type(value) is not bool:
                        raise ValueError(
                            f"'{key}' must be a boolean, "
                            f"got {type(value).__name__}."
                        )
                elif widget_type == "dropdown":
                    if not isinstance(value, str):
                        raise ValueError(
                            f"'{key}' must be a string."
                        )
                    if value not in options:
                        raise ValueError(
                            f"'{key}' contains an unsupported option: "
                            f"{value!r}."
                        )
                elif widget_type == "text":
                    if not isinstance(value, str):
                        raise ValueError(
                            f"'{key}' must be a string."
                        )
                else:
                    raise ValueError(
                        f"Unknown widget type '{widget_type}' "
                        f"for setting '{key}'."
                    )
                validated[key] = value
        return validated

    def load_settings(self) -> dict[str, Any]:
        settings_path = self._get_path()
        if not settings_path.is_file():
            warning("No settings file found. Using default settings.")
            return self.defaults_flat.copy()
        try:
            info(f"Loading settings from {settings_path}")

            with settings_path.open("r", encoding="utf-8") as file:
                stored = json.load(file)

            validated = self.validate_settings(stored)
            success("Settings successfully loaded and validated.")
            return validated
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            self.load_warning = (
                f"The settings file could not be loaded because "
                f"it contains invalid or corrupted data.\n\n"
                f"Details: {exc}\n\n"
                f"annaScript Studio will use the default settings "
                f"instead. Your existing settings file has not "
                f"been modified."
            )
            error(f"Settings validation failed: {exc}. Falling back to defaults.")
            return self.defaults_flat.copy()

    def show_load_warning(self, parent=None):
        if not self.load_warning:
            return
        QMessageBox.warning(
            parent,
            "Invalid settings file",
            self.load_warning
        )
        self.load_warning = None

    def save_settings(self, settings: dict[str, Any]) -> bool:
        settings_path = self._get_path()
        temporary_path = settings_path.with_suffix(".json.tmp")
        try:
            # never save invalid settings either
            validated = self.validate_settings(settings)

            settings_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )
            with temporary_path.open("w", encoding="utf-8") as file:
                json.dump(
                    validated,
                    file,
                    indent=4,
                    ensure_ascii=False
                )
                file.write("\n")
            temporary_path.replace(settings_path)
            self.settings = validated
            success(f"Settings saved to {settings_path}")
            return True

        except (OSError, TypeError, ValueError) as exc:
            error(f"Failed to save settings: {exc}")
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError as cleanup_exc:
                warning(
                    f"Failed to remove temporary file: {cleanup_exc}"
                )
            return False

    def get(self, key: str, fallback=None):
        return self.settings.get(key, fallback)

    def update(self, values: dict[str, Any]):
        self.settings.update(values)

    def reset(self) -> dict[str, Any]:
        self.settings = self.defaults_flat.copy()
        return self.settings.copy()

splash_status("Loading settings...")
settings_manager = SettingsManager(SETTINGS)
settings = settings_manager.settings

# everything loaded at startup must happen here:
do_not_check_for_updates = (settings_manager.get("update-check") == False)
enable_realtime = (settings_manager.get("disable-realtime") == False)

splash_status("Starting up...")

if sys.platform == "linux":
    warning("Linux detected, expect graphic driver warnings (if the UI works, you can ignore them)")
info(f"Default path set to {DEFAULT_PATH}")
info(f"Executing from: {execute_path()}")

if getattr(sys, "frozen", False):
    # Executable = do nothing
    pass
else:
    # Normal Python
    if not execute_path().endswith("src"): # Not good
        splash_close()
        warning("Not running from src, aborting...")
        error("The Python application can only run from the src directory! Type 'cd src' and try again!")
        info("Process exited.")
        sys.exit(1)

update_available = False

splash_status("Checking for updates...")
LATEST_VERSION = get_latest_version(REPO_OWNER, REPO_NAME)

if LATEST_VERSION:
    if Version(LATEST_VERSION) > Version(CURRENT_VERSION):
        info(f"Update available: {CURRENT_VERSION} -> {LATEST_VERSION}")
        update_available = True
    else:
        success(f"{CURRENT_VERSION} is the newest version")
        update_available = False

if os.path.isfile(resource_path("res/annascript.png")) == False and os.path.isfile(resource_path("res/annascriptstudio.png")) == False:
    warning("Could not load icons, check if you are in src directory")

class SettingsDialog(QDialog):
    def __init__(
        self,
        categories_config,
        callback_target=None,
        parent=None
    ):
        super().__init__(parent)

        self.setWindowTitle("Settings")
        self.resize(500, 400)

        self.callback_target = callback_target
        self.categories_config = categories_config
        self.widgets = {}

        self.working_settings = (
            settings_manager.settings.copy()
        )

        self.setStyleSheet("""
            QDialog, QWidget {
                background-color: #2B2B2B;
                color: #E0E0E0;
            }

            QTabWidget::panel {
                border: 1px solid #3E3E3E;
                background-color: #2B2B2B;
                top: -1px;
            }

            QTabBar::tab {
                background-color: #1E1E1E;
                color: #A0A0A0;
                padding: 8px 16px;
                border: 1px solid #3E3E3E;
                border-bottom-color: transparent;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 2px;
            }

            QTabBar::tab:selected {
                background-color: #2B2B2B;
                color: #FFFFFF;
                border-bottom-color: #2B2B2B;
            }

            QTabBar::tab:hover {
                background-color: #333333;
            }

            QLabel {
                font-size: 13px;
                color: #E0E0E0;
            }

            QLineEdit, QSpinBox, QComboBox {
                background-color: #1E1E1E;
                color: #FFFFFF;
                padding: 5px;
                border: 1px solid #444444;
                border-radius: 4px;
            }

            QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
                border: 1px solid #8f0000;
            }

            QCheckBox {
                color: #E0E0E0;
                font-size: 12px;
                spacing: 6px;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 1px solid #555555;
                border-radius: 3px;
                background-color: #1E1E1E;
            }

            QCheckBox::indicator:checked {
                background-color: #b83b3b;
                border-color: #8f0000;
            }

            QPushButton {
                background-color: #3C3C3C;
                color: white;
                padding: 6px 14px;
                border: 1px solid #555555;
                border-radius: 4px;
                font-size: 12px;
            }

            QPushButton:hover {
                background-color: #4E4E4E;
                border-color: #666666;
            }

            QPushButton:pressed {
                background-color: #b83b3b;
                border-color: #8f0000;
            }
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(12, 12, 12, 12)

        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)

        for category_name, settings_dict in categories_config.items():
            tab_page = QWidget()
            tab_layout = QFormLayout(tab_page)

            tab_layout.setLabelAlignment(
                Qt.AlignmentFlag.AlignRight
            )

            tab_layout.setFormAlignment(
                Qt.AlignmentFlag.AlignLeft |
                Qt.AlignmentFlag.AlignTop
            )

            self._build_fields(settings_dict, tab_layout)
            self.tab_widget.addTab(tab_page, category_name)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)

        self.main_layout.addWidget(separator)

        btn_layout = QHBoxLayout()

        self.reset_btn = QPushButton("Reset to defaults")
        self.cancel_btn = QPushButton("Cancel")
        self.save_btn = QPushButton("Save")

        self.reset_btn.clicked.connect(self.reset_settings)
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.handle_save)

        btn_layout.addWidget(self.reset_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addWidget(self.save_btn)

        self.main_layout.addLayout(btn_layout)

    def _build_fields(self, settings_dict, layout):
        for element_id, info in settings_dict.items():
            connector, label_name, widget_type, options, default_value = info

            value = self.working_settings.get(
                element_id,
                default_value
            )
            if widget_type == "spinbox":
                widget = QSpinBox()

                if options and len(options) == 2:
                    widget.setRange(options[0], options[1])

                widget.setValue(value)

                if connector:
                    widget.valueChanged.connect(connector)
            elif widget_type == "checkbox":
                widget = QCheckBox()
                widget.setChecked(value)

                if connector:
                    widget.toggled.connect(connector)
            elif widget_type == "dropdown":
                widget = QComboBox()

                if isinstance(options, list):
                    widget.addItems(options)

                widget.setCurrentText(str(value))

                if connector:
                    widget.currentTextChanged.connect(connector)
            elif widget_type == "text":
                widget = QLineEdit()
                widget.setText(str(value))

                if connector:
                    widget.textChanged.connect(connector)
            else:
                continue

            self.widgets[element_id] = widget
            layout.addRow(QLabel(label_name), widget)

    def get_values(self):
        results = {}
        for element_id, widget in self.widgets.items():
            if isinstance(widget, QSpinBox):
                results[element_id] = widget.value()
            elif isinstance(widget, QCheckBox):
                results[element_id] = widget.isChecked()
            elif isinstance(widget, QComboBox):
                results[element_id] = widget.currentText()
            elif isinstance(widget, QLineEdit):
                results[element_id] = widget.text()
        return results

    def reset_settings(self):
        answer = QMessageBox.question(
            self,
            "Reset settings",
            "Are you sure you want to restore all settings "
            "to their default values?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        defaults = settings_manager.defaults_flat

        for element_id, widget in self.widgets.items():
            value = defaults[element_id]
            if isinstance(widget, QSpinBox):
                widget.setValue(value)
            elif isinstance(widget, QCheckBox):
                widget.setChecked(value)
            elif isinstance(widget, QComboBox):
                widget.setCurrentText(str(value))
            elif isinstance(widget, QLineEdit):
                widget.setText(str(value))

        self.working_settings = defaults.copy()
        info("Settings restored to defaults (not yet saved).")

    def handle_save(self):
        settings_data = self.get_values()
        if not settings_manager.save_settings(settings_data):
            QMessageBox.critical(
                self,
                "Settings error",
                "Settings could not be saved. "
                "Your previous settings have been retained."
            )
            return
        self.working_settings = settings_data.copy()
        if self.callback_target and hasattr(
            self.callback_target,
            "apply_settings"
        ):
            self.callback_target.apply_settings(settings_data)
        self.accept()

# Editor
# font_size = settings_manager.get("font-size")
# theme = settings_manager.get("default-theme")

# Rendering engine - yes, that's not great ik.
# enable_realtime = settings_manager.get("disable-realtime")

# Spell checker
# spellcheck_enabled = settings_manager.get("enable-spellcheck")
# language = settings_manager.get("spellcheck-language")

class FindReplaceDialog(QDialog):
    def __init__(self, editor, replace_mode=False, parent=None):
        super().__init__(parent)

        self.editor = editor
        self.replace_mode = replace_mode
        self._updating = False

        self.setWindowTitle(
            "Find and Replace" if replace_mode else "Find"
        )
        self.setWindowFlags(
            self.windowFlags()
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setMinimumWidth(440)

        self.init_stylesheet()
        self.init_ui()
        self.init_shortcuts()

        selection = editor.textCursor().selectedText()
        if selection and "\n" not in selection:
            self.find_edit.setText(selection)

        self.find_edit.setFocus()
        self.find_edit.selectAll()
        self.update_status()

    def init_stylesheet(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #252526;
                color: #CCCCCC;
            }

            QLabel {
                color: #CCCCCC;
                font-size: 12px;
            }

            QLineEdit {
                background-color: #1E1E1E;
                color: #F0F0F0;
                padding: 6px;
                border: 1px solid #454545;
                border-radius: 3px;
                selection-background-color: #264F78;
            }

            QLineEdit:focus {
                border: 1px solid #8f0000;
            }

            QPushButton {
                background-color: #333333;
                color: #DDDDDD;
                padding: 6px 10px;
                border: 1px solid #454545;
                border-radius: 3px;
            }

            QPushButton:hover {
                background-color: #414141;
            }

            QPushButton:checked {
                background-color: #5A2525;
                border: 1px solid #B83B3B;
                color: white;
            }

            QPushButton:disabled {
                color: #777777;
                background-color: #292929;
            }

            QCheckBox {
                color: #CCCCCC;
                spacing: 6px;
            }

            QFrame#separator {
                border: none;
                border-top: 1px solid #3E3E3E;
            }
        """)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        find_row = QHBoxLayout()
        find_row.setSpacing(5)

        self.find_edit = QLineEdit()
        self.find_edit.setPlaceholderText("Find")
        self.find_edit.setClearButtonEnabled(True)
        self.find_edit.setToolTip(
            "Search text. Press Enter for the next match."
        )

        self.case_btn = QPushButton("Aa")
        self.case_btn.setCheckable(True)
        self.case_btn.setToolTip("Match Case")

        self.whole_btn = QPushButton("ab")
        self.whole_btn.setCheckable(True)
        self.whole_btn.setToolTip("Match Whole Word")

        self.regex_btn = QPushButton(".*")
        self.regex_btn.setCheckable(True)
        self.regex_btn.setToolTip("Use Regular Expression")

        self.previous_btn = QPushButton("↑")
        self.previous_btn.setToolTip("Previous Match (Shift+Enter)")

        self.next_btn = QPushButton("↓")
        self.next_btn.setToolTip("Next Match (Enter)")

        find_row.addWidget(self.find_edit, 1)
        find_row.addWidget(self.case_btn)
        find_row.addWidget(self.whole_btn)
        find_row.addWidget(self.regex_btn)
        find_row.addWidget(self.previous_btn)
        find_row.addWidget(self.next_btn)

        layout.addLayout(find_row)

        self.replace_row = QWidget()
        replace_layout = QHBoxLayout(self.replace_row)
        replace_layout.setContentsMargins(0, 0, 0, 0)
        replace_layout.setSpacing(5)

        self.replace_edit = QLineEdit()
        self.replace_edit.setPlaceholderText("Replace")
        self.replace_edit.setClearButtonEnabled(True)

        self.replace_btn = QPushButton("Replace")
        self.replace_all_btn = QPushButton("Replace All")

        replace_layout.addWidget(self.replace_edit, 1)
        replace_layout.addWidget(self.replace_btn)
        replace_layout.addWidget(self.replace_all_btn)

        layout.addWidget(self.replace_row)
        self.replace_row.setVisible(self.replace_mode)

        separator = QFrame()
        separator.setObjectName("separator")
        layout.addWidget(separator)

        self.status_label = QLabel("Enter text to search.")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)

        close_layout = QHBoxLayout()
        close_layout.addStretch()
        close_layout.addWidget(self.close_btn)
        layout.addLayout(close_layout)

        # Connections
        self.find_edit.textChanged.connect(self.update_status)
        self.case_btn.toggled.connect(self.update_status)
        self.whole_btn.toggled.connect(self.update_status)
        self.regex_btn.toggled.connect(self.update_status)

        self.find_edit.returnPressed.connect(self.find_next)
        self.next_btn.clicked.connect(self.find_next)
        self.previous_btn.clicked.connect(self.find_prev)

        if self.replace_mode:
            self.replace_btn.clicked.connect(self.replace_one)
            self.replace_all_btn.clicked.connect(self.replace_all)
            self.replace_edit.returnPressed.connect(self.replace_one)

    def init_shortcuts(self):
        self._shortcuts = []

        shortcuts = [
            ("Escape", self.close),
            ("Return", self.find_next),
            ("Enter", self.find_next),
            ("Shift+Return", self.find_prev),
            ("Shift+Enter", self.find_prev),
        ]

        for sequence, callback in shortcuts:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.setContext(
                Qt.ShortcutContext.WidgetWithChildrenShortcut
            )
            shortcut.activated.connect(callback)
            self._shortcuts.append(shortcut)

    def get_find_flags(self):
        flags = QTextDocument.FindFlag(0)

        if self.case_btn.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively

        if self.whole_btn.isChecked():
            flags |= QTextDocument.FindFlag.FindWholeWords

        return flags

    def get_pattern(self):
        text = self.find_edit.text()

        if not text:
            return None, None

        if self.regex_btn.isChecked():
            regex_flags = (
                QRegularExpression.PatternOption.NoPatternOption
            )
            if not self.case_btn.isChecked():
                regex_flags |= (
                    QRegularExpression.PatternOption.CaseInsensitiveOption
                )

            pattern = QRegularExpression(text, regex_flags)

            if not pattern.isValid():
                return None, pattern.errorString()

            return pattern, None
        return text, None

    def update_status(self, *_):
        if self._updating:
            return

        pattern, error = self.get_pattern()

        if error:
            self.status_label.setText(
                f"Invalid regular expression: {error}"
            )
            self.status_label.setStyleSheet("color: #F48771;")
            return
        if pattern is None:
            self.status_label.setText("Enter text to search.")
            self.status_label.setStyleSheet("color: #AAAAAA;")
            return

        matches = self.collect_matches(pattern)

        self.status_label.setStyleSheet("color: #AAAAAA;")

        if not matches:
            self.status_label.setText("No results found.")
        else:
            self.status_label.setText(
                f"{len(matches)} match(es) in document."
            )

    def collect_matches(self, pattern):
        document = self.editor.document()
        flags = self.get_find_flags()
        matches = []

        cursor = QTextCursor(document)
        cursor.movePosition(QTextCursor.MoveOperation.Start)

        while True:
            match = document.find(pattern, cursor, flags)

            if match.isNull():
                break

            start = match.selectionStart()
            end = match.selectionEnd()

            if end <= start:
                break

            matches.append((start, end))

            cursor = QTextCursor(document)
            cursor.setPosition(end)

        return matches

    def find_next(self):
        pattern, error = self.get_pattern()

        if error:
            self.update_status()
            return False

        if pattern is None:
            return False

        flags = self.get_find_flags()
        document = self.editor.document()
        cursor = self.editor.textCursor()

        if cursor.hasSelection():
            cursor.setPosition(cursor.selectionEnd())

        match = document.find(pattern, cursor, flags)

        if match.isNull():
            cursor = QTextCursor(document)
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            match = document.find(pattern, cursor, flags)

        if match.isNull():
            self.status_label.setText("No results found.")
            return False

        self.editor.setTextCursor(match)
        self.status_label.setText("Match selected.")
        return True

    def find_prev(self):
        pattern, error = self.get_pattern()

        if error:
            self.update_status()
            return False

        if pattern is None:
            return False

        flags = (
            self.get_find_flags()
            | QTextDocument.FindFlag.FindBackward
        )

        document = self.editor.document()
        cursor = self.editor.textCursor()

        if cursor.hasSelection():
            cursor.setPosition(cursor.selectionStart())

        match = document.find(pattern, cursor, flags)

        if match.isNull():
            cursor = QTextCursor(document)
            cursor.movePosition(QTextCursor.MoveOperation.End)
            match = document.find(pattern, cursor, flags)

        if match.isNull():
            self.status_label.setText("No results found.")
            return False

        self.editor.setTextCursor(match)
        self.status_label.setText("Match selected.")
        return True

    def replace_one(self):
        if not self.replace_mode:
            return

        pattern, error = self.get_pattern()

        if error:
            self.update_status()
            return

        if pattern is None:
            return

        current = self.editor.textCursor()

        is_match = False

        if current.hasSelection():
            selected = current.selectedText()

            if self.regex_btn.isChecked():
                match = pattern.match(selected)

                is_match = (
                    match.hasMatch()
                    and match.capturedStart() == 0
                    and match.capturedLength() == len(selected)
                )
            else:
                is_match = (
                    selected == self.find_edit.text()
                    if self.case_btn.isChecked()
                    else selected.casefold()
                    == self.find_edit.text().casefold()
                )

                if is_match and self.whole_btn.isChecked():
                    is_match = (
                        re.fullmatch(
                            r"\w+",
                            selected,
                            flags=re.UNICODE
                        ) is not None
                        and selected == self.find_edit.text()
                    )

        if not is_match:
            if not self.find_next():
                return

            current = self.editor.textCursor()

        replacement = self.replace_edit.text()

        if self.regex_btn.isChecked():
            match = pattern.match(current.selectedText())

            if match.hasMatch():
                replacement = self.expand_replacement(
                    replacement,
                    match
                )

        current.insertText(replacement)
        self.editor.setTextCursor(current)

        self.update_status()
        self.find_next()

    @staticmethod
    def expand_replacement(replacement, match):
        result = []
        i = 0

        while i < len(replacement):
            if replacement[i] == "\\" and i + 1 < len(replacement):
                if replacement[i + 1] == "$":
                    result.append("$")
                    i += 2
                    continue

            if replacement[i] == "$":
                if (
                    i + 1 < len(replacement)
                    and replacement[i + 1].isdigit()
                ):
                    j = i + 1

                    while j < len(replacement) and replacement[j].isdigit():
                        j += 1

                    group = int(replacement[i + 1:j])

                    if group < match.lastCapturedIndex() + 1:
                        result.append(match.captured(group))
                        i = j
                        continue

                elif (
                    i + 1 < len(replacement)
                    and replacement[i + 1] == "{"
                ):
                    end = replacement.find("}", i + 2)

                    if end != -1:
                        name = replacement[i + 2:end]
                        result.append(match.captured(name))
                        i = end + 1
                        continue

            result.append(replacement[i])
            i += 1

        return "".join(result)

    def replace_all(self):
        if not self.replace_mode:
            return

        pattern, error = self.get_pattern()

        if error:
            QMessageBox.warning(
                self,
                "Invalid Regular Expression",
                error
            )
            return

        if pattern is None:
            return

        document = self.editor.document()
        flags = self.get_find_flags()

        matches = []
        text = document.toPlainText()

        if self.regex_btn.isChecked():
            iterator = pattern.globalMatch(text)

            while iterator.hasNext():
                match = iterator.next()

                if match.capturedLength() == 0:
                    QMessageBox.warning(
                        self,
                        "Unsupported Regular Expression",
                        "Replace All cannot process expressions "
                        "that produce empty matches."
                    )
                    return

                matches.append((
                    match.capturedStart(),
                    match.capturedEnd(),
                    match
                ))

            if self.whole_btn.isChecked():
                matches = [
                    item for item in matches
                    if self.is_whole_word(text, item[0], item[1])
                ]

        else:
            matches = [
                (start, end, None)
                for start, end in self.collect_matches(pattern)
            ]

        if not matches:
            self.status_label.setText("No results to replace.")
            return

        replacement = self.replace_edit.text()
        count = 0

        cursor = QTextCursor(document)
        cursor.beginEditBlock()

        try:
            for start, end, regex_match in reversed(matches):
                cursor.setPosition(start)
                cursor.setPosition(
                    end,
                    QTextCursor.MoveMode.KeepAnchor
                )

                value = replacement

                if regex_match is not None:
                    value = self.expand_replacement(
                        replacement,
                        regex_match
                    )

                cursor.insertText(value)
                count += 1

        finally:
            cursor.endEditBlock()

        self.editor.setTextCursor(cursor)
        self.update_status()

        self.status_label.setText(
            f"Replaced {count} occurrence(s)."
        )

    @staticmethod
    def is_whole_word(text, start, end):
        def is_word_char(char):
            return char == "_" or char.isalnum()

        before_ok = (
            start == 0
            or not is_word_char(text[start - 1])
        )

        after_ok = (
            end >= len(text)
            or not is_word_char(text[end])
        )

        return before_ok and after_ok

class RibbonGroup(QWidget):
    def __init__(self, title, buttons, parent=None):
        super().__init__(parent)
        self.buttons = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 4)
        layout.setSpacing(4)

        grid = QGridLayout()
        grid.setContentsMargins(2, 2, 2, 2)
        grid.setHorizontalSpacing(4)
        grid.setVerticalSpacing(4)

        for row, row_buttons in enumerate(buttons):
            for col, text in enumerate(row_buttons):
                if text:
                    btn = QToolButton()
                    btn.setText(text)
                    
                    icon_name = ICON_MAPPING.get(text)
                    if icon_name:
                        icon_path = resource_path(f"res/icons/{icon_name}")
                        white_icon = get_white_icon(icon_path)
                        btn.setIcon(white_icon)
                        btn.setIconSize(QSize(14, 14))
                        btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
                    else:
                        btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)

                    btn.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
                    btn.setMinimumWidth(90)
                    btn.setMinimumHeight(26)

                    grid.addWidget(btn, row, col)
                    self.buttons[text] = btn

        layout.addLayout(grid)

        label = QLabel(title)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setObjectName("GroupTitle")
        layout.addWidget(label)

        self.init_stylesheet()

    def init_stylesheet(self):
        self.setStyleSheet("""
            RibbonGroup {
                background-color: #252526;
                border: 1px solid #3E3E3E;
                border-radius: 6px;
            }
            QToolButton {
                background-color: #2D2D30; 
                color: #E0E0E0;
                font-size: 11px;
                border: 1px solid #404040;
                border-radius: 4px;
                padding: 4px 8px;

                qproperty-toolButtonStyle: ToolButtonTextBesideIcon; 
                spacing: 6px; 
            }
            QToolButton:hover {
                background-color: #3E3E42;
                border-color: #555555;
                color: #FFFFFF;
            }
            QToolButton:pressed {
                background-color: #b83b3b;
                border-color: #8f0000;
                color: #FFFFFF;
            }
            QLabel#GroupTitle {
                font-size: 10px;
                font-weight: bold;
                color: #858585;
                background: transparent;
                text-transform: uppercase;
                margin-top: 4px;
            }
        """)

class RibbonMenu(QWidget):
    def __init__(self, compile_ops, file_ops, edit_ops, clipboard_ops, font_ops, insert_ops, review_ops, export_ops, debug_ops, help_ops, parent=None):
        super().__init__(parent)

        self.compile_ops = compile_ops
        self.file_ops = file_ops
        self.edit_ops = edit_ops
        self.clipboard_ops = clipboard_ops
        self.font_ops = font_ops
        self.insert_ops = insert_ops
        self.review_ops = review_ops
        self.export_ops = export_ops
        self.debug_ops = debug_ops
        self.help_ops = help_ops

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.tab_bar = QTabBar()
        for tab_name in ["Home", "Insert", "Review", "Export", "Advanced", "Help"]:
            self.tab_bar.addTab(tab_name)
        self.tab_bar.setExpanding(False)
        self.tab_bar.setDrawBase(False)
        layout.addWidget(self.tab_bar)

        self.stack = QStackedWidget()
        layout.addWidget(self.stack)

        self.home_tab = self.make_home_tab()
        self.insert_tab = self.make_insert_tab()
        self.review_tab = self.make_review_tab()
        self.export_tab = self.make_export_tab()
        self.advanced_tab = self.make_advanced_tab()
        self.help_tab = self.make_help_tab()

        self.stack.addWidget(self.home_tab)
        self.stack.addWidget(self.insert_tab)
        self.stack.addWidget(self.review_tab)
        self.stack.addWidget(self.export_tab)
        self.stack.addWidget(self.advanced_tab)
        self.stack.addWidget(self.help_tab)

        self.tab_bar.currentChanged.connect(self.stack.setCurrentIndex)
        self.init_global_stylesheet()

    def init_global_stylesheet(self):
        self.setStyleSheet("""
            QTabBar {
                background-color: #1E1E1E;
                qproperty-drawBase: 0;
            }
            QTabBar::tab {
                padding: 6px 20px;
                background-color: #1E1E1E;
                color: #969696;
                font-size: 12px;
                font-weight: 500;
                border: none;
                border-bottom: 2px solid transparent;
            }
            QTabBar::tab:hover {
                color: #E0E0E0;
                background-color: #2D2D2D;
            }
            QTabBar::tab:selected {
                color: #FFFFFF;
                background-color: #2B2B2B;
                border-bottom: 2px solid #8f0000;
            }
            QWidget#RibbonContent {
                background-color: #272626;
                border-top: 1px solid #2D2D2D;
            }
        """)

    def make_home_tab(self):
        tab = QWidget()
        tab.setObjectName("RibbonContent")

        layout = QHBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(10)

        compile_group = RibbonGroup("Compile", [
            ["Compile Now"],
            ["Update Preview"]
        ])

        file_group = RibbonGroup("File", [
            ["Save", "Save as"],
            ["Open", "New"]
        ])
        edit_group = RibbonGroup("Edit", [
            ["Undo", "Find"],
            ["Redo", "Find / Replace"]
        ])
        clipboard_group = RibbonGroup("Clipboard", [
            ["Cut", "Copy"],
            ["Paste", "Select All"]
        ])
        font_group = RibbonGroup("Font", [
            ["Bold", "Italic", "Underline", "Super", "Center", "Code"],
            ["Bold and Italic", "Marker", "Highlight", "Sub", "Comment", "Code Block"],
        ])

        compile_group.buttons["Compile Now"].clicked.connect(self.compile_ops["compile"])
        compile_group.buttons["Update Preview"].clicked.connect(self.compile_ops["update_preview"])

        file_group.buttons["Save"].clicked.connect(self.file_ops["save"])
        file_group.buttons["Save as"].clicked.connect(self.file_ops["save_as"])
        file_group.buttons["Open"].clicked.connect(self.file_ops["open"])
        file_group.buttons["New"].clicked.connect(self.file_ops["new"])

        edit_group.buttons["Undo"].clicked.connect(self.edit_ops["undo"])
        edit_group.buttons["Redo"].clicked.connect(self.edit_ops["redo"])
        edit_group.buttons["Find"].clicked.connect(self.edit_ops["open_find_dialog"])
        edit_group.buttons["Find / Replace"].clicked.connect(self.edit_ops["open_find_replace_dialog"])

        clipboard_group.buttons["Cut"].clicked.connect(self.clipboard_ops["cut"])
        clipboard_group.buttons["Copy"].clicked.connect(self.clipboard_ops["copy"])
        clipboard_group.buttons["Paste"].clicked.connect(self.clipboard_ops["paste"])
        clipboard_group.buttons["Select All"].clicked.connect(self.clipboard_ops["select_all"])

        font_group.buttons["Bold"].clicked.connect(self.font_ops["bold"])
        font_group.buttons["Bold and Italic"].clicked.connect(self.font_ops["bold_italic"])
        font_group.buttons["Italic"].clicked.connect(self.font_ops["italic"])
        font_group.buttons["Marker"].clicked.connect(self.font_ops["marker"])
        font_group.buttons["Comment"].clicked.connect(self.font_ops["comment"])
        font_group.buttons["Sub"].clicked.connect(self.font_ops["sub"])
        font_group.buttons["Super"].clicked.connect(self.font_ops["super"])
        font_group.buttons["Highlight"].clicked.connect(self.font_ops["highlight"])
        font_group.buttons["Underline"].clicked.connect(self.font_ops["underline"])
        font_group.buttons["Center"].clicked.connect(self.font_ops["center"])
        font_group.buttons["Code"].clicked.connect(self.font_ops["code"])
        font_group.buttons["Code Block"].clicked.connect(self.font_ops["code_block"])

        layout.addWidget(compile_group)
        layout.addWidget(file_group)
        layout.addWidget(edit_group)
        layout.addWidget(clipboard_group)
        layout.addWidget(font_group)
        layout.addStretch()
        return tab

    def make_insert_tab(self):
        tab = QWidget()
        tab.setObjectName("RibbonContent")

        layout = QHBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(10)

        insert_group = RibbonGroup("Insert", [
            ["Title", "Box", "Box Warning", "Note", "Table", "Pie Chart", "Root"],
            ["Heading", "Box Danger", "Box Info", "Definition", "Coordinates", "Bar Chart", "Fraction"],
        ])

        insert_group.buttons["Title"].clicked.connect(self.insert_ops["title"])
        insert_group.buttons["Heading"].clicked.connect(self.insert_ops["heading"])
        insert_group.buttons["Box"].clicked.connect(self.insert_ops["box"])
        insert_group.buttons["Box Danger"].clicked.connect(self.insert_ops["box_danger"])
        insert_group.buttons["Box Warning"].clicked.connect(self.insert_ops["box_warning"])
        insert_group.buttons["Box Info"].clicked.connect(self.insert_ops["box_info"])
        insert_group.buttons["Note"].clicked.connect(self.insert_ops["note"])
        insert_group.buttons["Definition"].clicked.connect(self.insert_ops["def"])
        insert_group.buttons["Table"].clicked.connect(self.insert_ops["table"])
        insert_group.buttons["Coordinates"].clicked.connect(self.insert_ops["coordinates"])
        insert_group.buttons["Pie Chart"].clicked.connect(self.insert_ops["pie_chart"])
        insert_group.buttons["Bar Chart"].clicked.connect(self.insert_ops["bar_chart"])
        insert_group.buttons["Root"].clicked.connect(self.insert_ops["sqrt"])
        insert_group.buttons["Fraction"].clicked.connect(self.insert_ops["frac"])

        layout.addWidget(insert_group)
        layout.addStretch()
        return tab

    def make_review_tab(self):
        tab = QWidget()
        tab.setObjectName("RibbonContent")
        layout = QHBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(10)

        review_group = RibbonGroup("Review", [
            ["Access Dictionaries"],
            ["Open Dictionary Source"]
        ])

        layout.addWidget(review_group)
        layout.addStretch()

        def open_url(url):
            webbrowser.open(url)

        review_group.buttons["Access Dictionaries"].clicked.connect(self.review_ops["open_dicts"])
        review_group.buttons["Open Dictionary Source"].clicked.connect(lambda: open_url("https://github.com/wolfgarbe/SymSpell/tree/master/SymSpell.FrequencyDictionary"))
        return tab

    def make_export_tab(self):
        tab = QWidget()
        tab.setObjectName("RibbonContent")

        layout = QHBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(10)

        export_group = RibbonGroup("Export", [
            ["Export File", "Print"],
            ["Export File as PDF", "Copy HTML"]
        ])

        export_group.buttons["Export File"].clicked.connect(self.export_ops["export"])
        export_group.buttons["Export File as PDF"].clicked.connect(self.export_ops["export_pdf"])
        export_group.buttons["Print"].clicked.connect(self.export_ops["print"])
        export_group.buttons["Copy HTML"].clicked.connect(self.export_ops["copy_html"])

        layout.addWidget(export_group)
        layout.addStretch()
        return tab
    
    def make_advanced_tab(self):
        tab = QWidget()
        tab.setObjectName("RibbonContent")

        layout = QHBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(10)

        advanced_group = RibbonGroup("Advanced", [
            ["Cleanup temporary directories", "Open application directory", "Settings"],
            ["Open temporary directory", "Open themes directory", "Show welcome page"]
        ])

        advanced_group.buttons["Cleanup temporary directories"].clicked.connect(self.debug_ops["cleanup_tempdir"])
        advanced_group.buttons["Open temporary directory"].clicked.connect(self.debug_ops["open_tempdir"])
        advanced_group.buttons["Open application directory"].clicked.connect(self.debug_ops["open_basedir"])
        advanced_group.buttons["Open themes directory"].clicked.connect(self.debug_ops["open_themesdir"])
        advanced_group.buttons["Settings"].clicked.connect(self.debug_ops["open_settings"])
        advanced_group.buttons["Show welcome page"].clicked.connect(self.debug_ops["trigger_welcome"])

        layout.addWidget(advanced_group)
        layout.addStretch()
        return tab

    def make_help_tab(self):
        tab = QWidget()
        tab.setObjectName("RibbonContent")
        layout = QHBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(10)

        help_group = RibbonGroup("Help", [
            ["Report a Bug"],
            ["GitHub"]
        ])
        about_group = RibbonGroup("About", [
            ["About this Application", "License", "Reference && Manual"],
            ["Developer Website", "Developer GitHub", "Latest Release"]
        ])

        layout.addWidget(help_group)
        layout.addWidget(about_group)
        layout.addStretch()

        def open_url(url):
            webbrowser.open(url)

        help_group.buttons["Report a Bug"].clicked.connect(lambda: open_url("https://tk-dev-software.com/support/"))
        help_group.buttons["GitHub"].clicked.connect(lambda: open_url(f"https://github.com/{REPO_OWNER}/{REPO_NAME}"))

        about_group.buttons["About this Application"].clicked.connect(self.help_ops["show_about"])
        about_group.buttons["License"].clicked.connect(self.help_ops["show_license"])
        about_group.buttons["Reference && Manual"].clicked.connect(self.help_ops["show_symbol_ref"])
        about_group.buttons["Developer Website"].clicked.connect(lambda: open_url("https://tk-dev-software.com"))
        about_group.buttons["Developer GitHub"].clicked.connect(lambda: open_url(f"https://github.com/{REPO_OWNER}/"))
        about_group.buttons["Latest Release"].clicked.connect(lambda: open_url(f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/latest"))
        return tab
    
class SpellBlockData(QTextBlockUserData):
    def __init__(self, errors):
        super().__init__()
        self.errors = errors

class SpellChecker:
    # German, you suck (for spell checking). 
    # Best wishes, an Austrian programmer.

    # donaudampfschifffahrtsgesellschaft
    COMPOUND_LANGUAGES = {"de"}
    LINKING_ELEMENTS = ("", "s", "es", "n", "en", "e", "er", "ens")
    MIN_PART = 3
    MAX_PARTS = 4

    WORD_PATTERN = re.compile(r"(?<!\w)[^\W\d_]+(?:['’][^\W\d_]+)*(?!\w)")
    SKIP_PATTERN = re.compile(
        r"^@[A-Za-z0-9_]+\s*:.*$"
        r"|//.*$"
        r"|`[^`]*`"
        r"|(?<=\])\([^)]*\)"
        r"|(?<!\w)\\[A-Za-z]+(?:\{[^}]*\})*"
        r"|\w+://\S+",
        re.MULTILINE
    )

    def __init__(self):
        self.enabled = False
        self.code = None
        self.sym = None
        self.words = {}
        self.session_ignored = set()
        self.user_words = set()
        self.user_path = resource_path(USER_DICTIONARY_PATH)
        self._user_mtime = -1

    @staticmethod
    def _normalize(word):
        return word.replace("’", "'").lower()

    @staticmethod
    def _match_case(original, term):
        if len(original) > 1 and original.isupper():
            return term.upper()
        if original[:1].isupper():
            return term[:1].upper() + term[1:]
        return term

    def configure(self, enabled, language):
        code = SPELLCHECK_LANGUAGES.get(language, "en")
        if enabled and (self.sym is None or code != self.code):
            self._load(code)
        self.enabled = bool(enabled) and self.sym is not None
        self.refresh_user_words(force=True)

    def _load(self, code):
        info(f"Loading spell check dictionary: {code.upper()}")
        splash_status(f"Loading spell check dictionary ({code.upper()})...")
        path = resource_path(f"res/dicts/{code}.txt")
        sym = SymSpell(max_dictionary_edit_distance=2, prefix_length=7)
        try:
            loaded = sym.load_dictionary(
                path, term_index=0, count_index=1,
                separator=" ", encoding="utf-8"
            )
        except (OSError, ValueError) as exc:
            error(f"Spell check dictionary '{path}' failed to load: {exc}")
            loaded = False

        if not loaded:
            warning(f"Spell checking unavailable: no usable dictionary at {path}")
            self.sym = None
            self.code = None
            self.words = {}
            return

        self.sym = sym
        self.code = code
        self.words = sym.words
        success(f"Spell check dictionary loaded: {code.upper()}")

    def refresh_user_words(self, force=False):
        try:
            mtime = os.stat(self.user_path).st_mtime_ns
        except OSError:
            mtime = None

        if not force and mtime == self._user_mtime:
            return

        self._user_mtime = mtime
        if mtime is None:
            self.user_words = set()
            return

        try:
            with open(self.user_path, "r", encoding="utf-8") as file:
                self.user_words = {
                    self._normalize(line.strip())
                    for line in file if line.strip()
                }
        except OSError as exc:
            warning(f"Could not read user dictionary: {exc}")

    def _is_compound(self, word):
        if self.code not in self.COMPOUND_LANGUAGES:
            return False
        if len(word) < 2 * self.MIN_PART:
            return False
        return self._split(word, 0, self.MAX_PARTS)

    def _split(self, word, start, parts_left):
        rest = word[start:]
        if start > 0 and len(rest) >= self.MIN_PART and self._known(rest):
            return True
        if parts_left <= 1:
            return False

        for end in range(start + self.MIN_PART, len(word) - self.MIN_PART + 1):
            chunk = word[start:end]
            for link in self.LINKING_ELEMENTS:
                if link and not chunk.endswith(link):
                    continue
                stem = chunk[:len(chunk) - len(link)]
                if (
                    len(stem) >= self.MIN_PART
                    and self._known(stem)
                    and self._split(word, end, parts_left - 1)
                ):
                    return True
        return False

    def is_known(self, word):
        normalized = self._normalize(word)
        if self._known(normalized):
            return True
        if "'" in normalized:
            return all(
                len(part) <= 2 or self._known(part)
                for part in normalized.split("'")
            )
        return self._is_compound(normalized)

    def _known(self, word):
        return (
            word in self.words
            or word in self.user_words
            or word in self.session_ignored
        )

    def find_errors(self, text):
        if not self.enabled or self.sym is None:
            return []

        skipped = [m.span() for m in self.SKIP_PATTERN.finditer(text)]
        errors = []

        for match in self.WORD_PATTERN.finditer(text):
            start, end = match.span()
            word = match.group()

            if len(word) < 2 or word.isupper():
                continue
            if any(a < end and start < b for a, b in skipped):
                continue
            if self.is_known(word):
                continue

            errors.append((start, end))

        return errors

    def suggestions(self, word, limit=6):
        if self.sym is None:
            return []

        items = self.sym.lookup(
            self._normalize(word),
            Verbosity.CLOSEST,
            max_edit_distance=2,
            include_unknown=False
        )

        result = []
        for item in items:
            term = self._match_case(word, item.term)
            if term not in result:
                result.append(term)
            if len(result) >= limit:
                break
        return result

    def ignore_all(self, word):
        self.session_ignored.add(self._normalize(word))

    def add_to_dictionary(self, word):
        normalized = self._normalize(word)
        self.refresh_user_words()
        if normalized in self.user_words:
            return True

        self.user_words.add(normalized)
        temporary_path = self.user_path + ".tmp"

        try:
            os.makedirs(os.path.dirname(self.user_path), exist_ok=True)
            with open(temporary_path, "w", encoding="utf-8") as file:
                file.write("\n".join(sorted(self.user_words)) + "\n")
            os.replace(temporary_path, self.user_path)
            self._user_mtime = os.stat(self.user_path).st_mtime_ns
            return True
        except OSError as exc:
            error(f"Could not save user dictionary: {exc}")
            self.user_words.discard(normalized)
            return False

spell_checker = SpellChecker()
spell_checker.configure(
    settings_manager.get("enable-spellcheck"),
    settings_manager.get("spellcheck-language")
)

class AScriptHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)

        self.colors = {
            "param_key":     QColor("#7AA2F7"),
            "param_value":   QColor("#93C5FD"),

            "comment":       QColor("#6A9955"),

            "heading":       QColor("#569CD6"),

            "italic":        QColor("#DCDCAA"),
            "bold":          QColor("#D7BA7D"),
            "bolditalic":    QColor("#CE9178"),
            
            "underline":     QColor("#4EC9B0"),

            "code":          QColor("#C586C0"),

            "supersub":      QColor("#D19A66"),

            "link_text":     QColor("#CE9178"),
            "link_url":      QColor("#9CDCFE"),

            "highlight":     QColor("#D1F1A3"),

            "list_lvl1":     QColor("#B48EAD"),
            "list_lvl2":     QColor("#D16474"),

            "macro_marker":  QColor("#FF79C6"),
            "macro_inside":  QColor("#BD93F9"),
            
            "inline_symbol": QColor("#4FC1FF"),

            "table_header":  QColor("#85E89D"),
            "table_value":   QColor("#B5CEA8"),
        }

        def fmt(color):
            f = QTextCharFormat()
            f.setForeground(color)
            return f

        self.formats = {k: fmt(v) for k, v in self.colors.items()}
        self.param_pattern = re.compile(r"^(@[A-Za-z0-9_]+)(\s*:\s*)(.*)$")
        self.param_key_format   = self.formats["param_key"]
        self.param_value_format = self.formats["param_value"]

        self.rules = []

        self.rules.append((re.compile(r"//.*$"), self.formats["comment"]))

        self.rules.append((re.compile(r"^#{1,4} .*"), self.formats["heading"]))

        self.rules.append((re.compile(r"\*\*\*[^*]+?\*\*\*"), self.formats["bolditalic"]))

        self.rules.append((re.compile(r"\*\*[^*]+?\*\*"), self.formats["bold"]))

        self.rules.append((re.compile(r"(?<!\*)\*(?!\*)[^*]+?(?<!\*)\*(?!\*)"), self.formats["italic"]))

        self.rules.append((re.compile(r"(?<!\w)_(?!_)[^_]+(?<!_)_(?!\w)"), self.formats["underline"]))

        self.rules.append((re.compile(r"`[^`]+?`"), self.formats["code"]))

        self.rules.append((re.compile(r"\^\^[^\^]+?\^\^"), self.formats["supersub"]))
        self.rules.append((re.compile(r",,[^,]+?,,"), self.formats["supersub"]))

        self.rules.append((re.compile(r"\[[^\]]+?\]"), self.formats["link_text"]))
        self.rules.append((re.compile(r"\([^)]+?\)"), self.formats["link_url"]))

        self.rules.append((re.compile(r"(?<!\w)\\[A-Za-z]+(?:\{[^}]*\})*"), self.formats["inline_symbol"]))

        self.rules.append((re.compile(r"==[^=]+?=="), self.formats["highlight"]))

        self.rules.append((re.compile(r"^\s*-\s+.+$"), self.formats["list_lvl1"]))
        self.rules.append((re.compile(r"^\s{4}-\s+.+$"), self.formats["list_lvl2"]))
        self.rules.append((re.compile(r"^\s*[0-9]+\.\s+.+$"), self.formats["list_lvl1"]))

        self.rules.append((re.compile(r"^::[A-Za-z0-9_]+"), self.formats["macro_marker"]))
        self.rules.append((re.compile(r"^::$"), self.formats["macro_marker"]))

        self.rules.append((re.compile(r"^\|(\s*[-A-Za-z0-9 ]+\s*\|)+$"), self.formats["table_header"]))
        self.rules.append((re.compile(r"^\|.*\|$"), self.formats["table_value"]))

        self.ignored_once = []
        self.spell_color = QColor("#FF5555")

    def highlightBlock(self, text):
        self._highlight_syntax(text)

        errors = []
        if spell_checker.enabled and self.currentBlockState() not in (1, 2):
            spell_checker.refresh_user_words()
            base = self.currentBlock().position()

            for start, end in spell_checker.find_errors(text):
                if self._is_ignored_once(base + start, base + end):
                    continue

                errors.append((start, end))
                for i in range(start, end):
                    char_format = self.format(i)
                    char_format.setUnderlineStyle(
                        QTextCharFormat.UnderlineStyle.DotLine
                    )
                    char_format.setUnderlineColor(self.spell_color)
                    self.setFormat(i, 1, char_format)

        self.setCurrentBlockUserData(SpellBlockData(errors))

    def _is_ignored_once(self, start, end):
        self.ignored_once = [c for c in self.ignored_once if c.hasSelection()]
        return any(
            c.selectionStart() == start and c.selectionEnd() == end
            for c in self.ignored_once
        )

    def _highlight_syntax(self, text):
        prev_state = self.previousBlockState()
        in_macro = (prev_state == 1)
        in_code = (prev_state == 2)

        if text.strip().startswith("```"):
            self.setFormat(0, len(text), self.formats["code"])
            if in_code:
                self.setCurrentBlockState(0)
            else:
                self.setCurrentBlockState(2)
            return

        if in_code:
            self.setFormat(0, len(text), self.formats["code"])
            self.setCurrentBlockState(2)
            return

        if text.startswith("::") and not text.startswith(":::"):
            if text.strip() == "::":
                self.setFormat(0, len(text), self.formats["macro_marker"])
                self.setCurrentBlockState(0)
                return
            else:
                self.setFormat(0, len(text), self.formats["macro_marker"])
                self.setCurrentBlockState(1)
                return

        if in_macro:
            self.setFormat(0, len(text), self.formats["macro_inside"])
            if text.strip() == "::":
                self.setCurrentBlockState(0)
            else:
                self.setCurrentBlockState(1)
            return

        self.setCurrentBlockState(0)

        m = self.param_pattern.match(text)
        if m:
            key, colon, value = m.groups()
            self.setFormat(0, len(key), self.param_key_format)
            start = len(key) + len(colon)
            self.setFormat(start, len(value), self.param_value_format)
            return

        for pattern, fmt in self.rules:
            for match in pattern.finditer(text):
                start, end = match.span()
                self.setFormat(start, end - start, fmt)

class AScriptEditor(QPlainTextEdit):
    TAB = " " * 4

    def __init__(self):
        super().__init__()

        font_path = resource_path("fonts/JetBrainsMono.ttf")
        font_id = QFontDatabase.addApplicationFont(font_path)

        if font_id != -1:
            font_families = QFontDatabase.applicationFontFamilies(font_id)
            font_family = font_families[0] if font_families else "JetBrains Mono"
        else:
            font_family = "JetBrains Mono"

        self.font_family = font_family

        self.update_font_size(
            settings_manager.get("font-size", 14)
        )

        self.setStyleSheet("""
            QPlainTextEdit {
                background: #1e1e1e;
                color: #ffffff;
                border: none;
                padding: 6px;
            }
        """)

    highlighter = None

    def _spelling_error_at(self, point):
        if not spell_checker.enabled:
            return None

        cursor = self.cursorForPosition(point)
        block = cursor.block()
        data = block.userData()
        if not isinstance(data, SpellBlockData):
            return None

        column = cursor.positionInBlock()
        for start, end in data.errors:
            if start <= column <= end:
                return block, start, end
        return None

    def _span_cursor(self, start, end):
        cursor = QTextCursor(self.document())
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        return cursor

    def _replace_range(self, start, end, text):
        self._span_cursor(start, end).insertText(text)

    def _ignore_once(self, block, start, end):
        cursor = self._span_cursor(
            block.position() + start, block.position() + end
        )
        cursor.setKeepPositionOnInsert(True)
        self.highlighter.ignored_once.append(cursor)
        self.highlighter.rehighlightBlock(block)

    def _ignore_all(self, word):
        spell_checker.ignore_all(word)
        self.highlighter.rehighlight()

    def _add_to_dictionary(self, word):
        if spell_checker.add_to_dictionary(word):
            self.highlighter.rehighlight()

    def contextMenuEvent(self, event):
        hit = self._spelling_error_at(event.pos())
        if hit is None:
            super().contextMenuEvent(event)
            return

        block, start, end = hit
        base = block.position()
        word = block.text()[start:end]

        menu = self.createStandardContextMenu()
        anchor = menu.actions()[0]

        suggestions = spell_checker.suggestions(word)
        if suggestions:
            for suggestion in suggestions:
                action = QAction(suggestion, menu)
                font = action.font()
                font.setBold(True)
                action.setFont(font)
                action.triggered.connect(
                    lambda _=False, s=suggestion: self._replace_range(
                        base + start, base + end, s
                    )
                )
                menu.insertAction(anchor, action)
        else:
            action = QAction("No suggestions", menu)
            action.setEnabled(False)
            menu.insertAction(anchor, action)

        menu.insertSeparator(anchor)

        ignore = QAction("Ignore", menu)
        ignore.triggered.connect(
            lambda _=False: self._ignore_once(block, start, end)
        )
        menu.insertAction(anchor, ignore)

        ignore_all = QAction("Ignore All", menu)
        ignore_all.triggered.connect(lambda _=False: self._ignore_all(word))
        menu.insertAction(anchor, ignore_all)

        add = QAction("Add to dictionary", menu)
        add.triggered.connect(lambda _=False: self._add_to_dictionary(word))
        menu.insertAction(anchor, add)

        menu.insertSeparator(anchor)

        menu.exec(event.globalPos())
        menu.deleteLater()

    def update_font_size(self, size: int):
        editor_font = QFont(self.font_family, size)

        editor_font.setStyleStrategy(
            QFont.StyleStrategy.PreferQuality
        )

        editor_font.setHintingPreference(
            QFont.HintingPreference.PreferNoHinting
        )

        self.setFont(editor_font)

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()

        if key == Qt.Key_Tab and not modifiers:
            self.indent_selection()
            return

        if key == Qt.Key_Backtab:
            self.unindent_selection()
            return
        
        if key == Qt.Key_Down:
            self.move_to_end()

        super().keyPressEvent(event)

    def indent_selection(self):
        cursor = self.textCursor()
        doc = self.document()

        self.blockSignals(True)
        cursor.beginEditBlock()

        if cursor.hasSelection():
            start = doc.findBlock(cursor.selectionStart())
            end   = doc.findBlock(cursor.selectionEnd())

            block = start
            while True:
                pos = block.position()

                c = QTextCursor(block)
                c.insertText(self.TAB)

                if block == end:
                    break
                block = block.next()

        else:
            cursor.insertText(self.TAB)

        cursor.endEditBlock()
        self.blockSignals(False)
        self.textChanged.emit()

    def unindent_selection(self):
        cursor = self.textCursor()
        doc = self.document()

        self.blockSignals(True)
        cursor.beginEditBlock()

        if cursor.hasSelection():
            start = doc.findBlock(cursor.selectionStart())
            end   = doc.findBlock(cursor.selectionEnd())

            block = start
            while True:
                text = block.text()

                if text.startswith(self.TAB):
                    c = QTextCursor(block)
                    c.setPosition(block.position())
                    for _ in range(len(self.TAB)):
                        c.deleteChar()

                if block == end:
                    break
                block = block.next()

        else:
            block = doc.findBlock(cursor.position())
            text = block.text()
            if text.startswith(self.TAB):
                c = QTextCursor(block)
                c.setPosition(block.position())
                for _ in range(len(self.TAB)):
                    c.deleteChar()

        cursor.endEditBlock()
        self.blockSignals(False)
        self.textChanged.emit()

    def move_to_end(self):
        # something I don't get why it isn't implemented in QPlainTextEdit 
        # in the first place. Almost every other text edit widget has it.
        cursor = self.textCursor()
        block = cursor.block()
        next_block = block.next()

        if next_block.isValid():
            return

        cursor.movePosition(cursor.MoveOperation.EndOfBlock)
        self.setTextCursor(cursor)

class CustomWebEnginePage(QWebEnginePage):
    # the amount of code needed just to (reliably) prevent QtWebEngine from opening non-local 
    # links is absolutely hilarious. well, i guess chromium just likes to open web pages.
    def acceptNavigationRequest(self, url: QUrl, _type, isMainFrame):
        url_str = url.toString()
        path_lower = url.path().lower()
        
        if _type == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
            if path_lower.endswith(('.ascr', '.ascript')):
                # future
                debug(f"annaScript transfer link detected: {url_str}")
                return False

            has_local_ext = any(path_lower.endswith(ext) for ext in LOCAL_ASSET_EXTENSIONS)
            is_localhost = url.host().lower() in ['localhost', '127.0.0.1'] or url.host().lower().endswith('.local')
            
            if has_local_ext or is_localhost:
                return super().acceptNavigationRequest(url, _type, isMainFrame)

            match = WEB_DOMAIN_REGEX.search(url_str)
            if match:
                extracted_domain = match.group(1)
                if not any(extracted_domain.endswith(ext) for ext in LOCAL_ASSET_EXTENSIONS):
                    if url.scheme() in ["http", "https"]:
                        QDesktopServices.openUrl(url)
                    else:
                        QDesktopServices.openUrl(QUrl(f"http://{extracted_domain}"))
                    return False
                    
            # Fallback
            if url.scheme() in ["http", "https"]:
                QDesktopServices.openUrl(url)
                return False

        return super().acceptNavigationRequest(url, _type, isMainFrame)

# if chromium again decides to bail out, I'm prepared
class StderrLogger:
    def __init__(self, original):
        self.original = original

    def write(self, text):
        if not text.strip():
            return

        timestamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]

        self.original.write(
            f"[{timestamp}] Chromium: {text}\n"
        )

    def flush(self):
        self.original.flush()

sys.stderr = StderrLogger(sys.stderr)

class FilterableTable(QTableWidget):
    def __init__(self, rows):
        super().__init__(len(rows), 3)
        self.rows_data = rows

        self.setHorizontalHeaderLabels(["Shortcut", "Symbol", "Description"])
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setAlternatingRowColors(True)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._context_menu)

        self._populate(rows)
        self.resizeColumnsToContents()
        self.horizontalHeader().setStretchLastSection(True)

    def _populate(self, rows):
        self.setRowCount(len(rows))
        for r, (a, b, c) in enumerate(rows):
            self.setItem(r, 0, QTableWidgetItem(a))
            self.setItem(r, 1, QTableWidgetItem(b))
            self.setItem(r, 2, QTableWidgetItem(c))

    def filter(self, text):
        text = text.lower()
        for row in range(self.rowCount()):
            visible = any(
                text in self.item(row, col).text().lower()
                for col in range(3)
            )
            self.setRowHidden(row, not visible)

    def mouseDoubleClickEvent(self, event):
        row = self.currentRow()
        if row >= 0:
            QApplication.clipboard().setText(self.item(row, 1).text())
        super().mouseDoubleClickEvent(event)

    def _context_menu(self, pos):
        row = self.currentRow()
        if row < 0:
            return

        menu = QMenu(self)
        copy_shortcut = QAction("Copy Shortcut", self)
        copy_symbol = QAction("Copy Symbol", self)
        copy_desc = QAction("Copy Description", self)

        copy_shortcut.triggered.connect(
            lambda: QApplication.clipboard().setText(self.item(row, 0).text())
        )
        copy_symbol.triggered.connect(
            lambda: QApplication.clipboard().setText(self.item(row, 1).text())
        )
        copy_desc.triggered.connect(
            lambda: QApplication.clipboard().setText(self.item(row, 2).text())
        )

        menu.addAction(copy_shortcut)
        menu.addAction(copy_symbol)
        menu.addAction(copy_desc)
        menu.exec(self.viewport().mapToGlobal(pos))

class GuideBrowser(QTextBrowser):
    def __init__(self, sections):
        super().__init__()
        self.setOpenLinks(False)
        self.anchorClicked.connect(self._on_anchor)
        self.document().setDefaultStyleSheet(GUIDE_CSS)
        self.setHtml(self._build(sections))

    def _build(self, sections):
        toc = " &nbsp;·&nbsp; ".join(f'<a href="#{a}">{t}</a>' for a, t, _ in sections)
        parts = [f"<h1>annaScript Guide</h1><p>{toc}</p>"]
        for anchor, title, body in sections:
            parts.append(f'<a name="{anchor}"></a><h2>{title}</h2>{body}')
        return "".join(parts)

    def _on_anchor(self, url):
        if url.scheme() == "" and url.hasFragment():
            self.scrollToAnchor(url.fragment())
        else:
            QDesktopServices.openUrl(url)

    def filter(self, text):
        self.moveCursor(QTextCursor.MoveOperation.Start)
        if text:
            self.find(text)

class SymbolReferenceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Reference and User Manual")
        self.resize(760, 560)

        self.setStyleSheet("""
            QDialog {
                background-color: #1E1E1E;
                color: #D4D4D4;
            }
            
            QLineEdit {
                background-color: #2D2D2D;
                color: #FFFFFF;
                border: 1px solid #3E3E3E;
                border-radius: 4px;
                padding: 6px 10px;
                font-size: 13px;
                selection-background-color: #8f0000;
                margin-bottom: 4px;
            }
            QLineEdit:focus {
                border: 1px solid #8f0000;
                background-color: #1E1E1E;
            }

            QTabWidget::pane {
                border: 1px solid #2D2D2D;
                background-color: #252526;
                border-radius: 4px;
                top: -1px;
            }
            
            QTabBar::tab {
                background-color: transparent;
                color: #858585;
                padding: 8px 16px;
                font-size: 12px;
                font-weight: 500;
                border-bottom: 2px solid transparent;
                margin-right: 4px;
            }
            QTabBar::tab:hover {
                color: #CCCCCC;
                background-color: #2D2D2D;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                color: #FFFFFF;
                background-color: #252526;
                border-bottom: 2px solid #8f0000;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }

            QPushButton {
                background-color: #2D2D30;
                color: #E0E0E0;
                border: 1px solid #404040;
                border-radius: 4px;
                padding: 5px 14px;
                font-size: 12px;
                margin-top: 8px;
            }
            QPushButton:hover {
                background-color: #3E3E42;
                border-color: #555555;
                color: #FFFFFF;
            }
            QPushButton:pressed {
                background-color: #b83b3b;
                border-color: #8f0000;
                color: #FFFFFF;
            }
            QTableView {
                background-color: #252526;
                border: none;
                selection-background-color: #8f0000;
                selection-color: #FFFFFF;
            }
            QTextBrowser {
                background-color: #252526;
                color: #D4D4D4;
                border: none;
                padding: 6px;
                selection-background-color: #8f0000;
                selection-color: #FFFFFF;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search shortcut, symbol, or description…")
        self.search.textChanged.connect(self._filter_all)
        layout.addWidget(self.search)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.tables = []
        self._add_guide_tab("Guide", self.guide_sections())
        self._add_tab("General Symbols", self.general_symbols())
        self._add_tab("Page Structure", self.page_structure())
        self._add_tab("Math && Logic", self.math_symbols()) # nvm, it was a implementation error on my side, Qt uses ampersands as shortcut directives...
        self._add_tab("Greek (lowercase)", self.greek_lower())
        self._add_tab("Greek (uppercase)", self.greek_upper())

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def _add_tab(self, name, data):
        table = FilterableTable(data)
        self.tables.append(table)
        self.tabs.addTab(table, name)

    def _filter_all(self, text):
        for table in self.tables:
            table.filter(text)

    def _add_guide_tab(self, name, sections):
        guide = GuideBrowser(sections)
        self.tables.append(guide)
        self.tabs.addTab(guide, name)

    def guide_sections(self):
        return [
            ("intro", "Introduction",
                _p("<i>annaScript</i> is a simple markup language that compiles to HTML. "
                   "Its syntax is similar to <i>markdown</i>, extended with CSS-based features, "
                   "sub/superscript, charts and an easily extendible macro system. "
                   "The preview updates in realtime while you type.")
                + _p("This guide covers the syntax. Special symbols and shortcuts "
                     "are listed in the other tabs.")),

            ("meta", "Meta Tags",
                _p("Meta tags define properties of the document. They belong at the "
                   "beginning of the document, but are optional.")
                + _code("""
@title: My Document
@author: Annabeth Kisling
@category: Notes
@keywords: this, is, just, an, example
@include_date: true
@style: default
@darkmode: true
@pagenum: bottom-right-arabic-fractional
""")
                + _table([
                    ("title", "Title of the HTML output. Also the suggested file name when saving."),
                    ("author", "Author of the document. Creates a meta entry in the HTML."),
                    ("category", "General category. Does not affect the contents, useful for organizing."),
                    ("keywords", "Keywords for the document. Like <code>category</code>, for organizing."),
                    ("include_date", "If <code>true</code>, the date/time of compilation is inserted."),
                    ("style", "Selects the theme (default: <code>default</code>)."),
                    ("darkmode", "If <code>true</code>, the dark version of the theme is used."),
                    ("pagenum", "Inserts page numbers (see below)."),
                ], header=["Tag", "Description"])
                + _p("<b>Page numbers:</b> the position, alignment, numeral type and "
                     "style are combined in one value:")
                + _code("@pagenum: top/bottom-left/right-arabic/roman_lower/roman_upper-numeric/labeled/fractional")
                + _p("For example, uppercase roman numbering in the top left corner:")
                + _code("@pagenum: top-left-roman_upper-numeric")),

            ("headings", "Headings",
                _p("Headings work like in <i>markdown</i> and are equivalent to "
                   "<code>&lt;h1&gt;</code> to <code>&lt;h6&gt;</code> in HTML.")
                + _code("""
# H1 heading
## H2 heading
### H3 heading
#### H4 heading
""")),

            ("paragraphs", "Paragraphs",
                _p("Paragraphs are separated by at least one blank line.")
                + _code("""
This is paragraph one.
It continues here.

This is paragraph two.
""")),

            ("formatting", "Formatting",
                _p("Text is formatted by wrapping it in certain characters. Supported are "
                   "<b>bold</b>, <i>italic</i>, underlined and highlighted text, "
                   "<code>code</code> and sub/superscript.")
                + _code("""
*italic*

**bold**

***both***

==highlight==

`code (single line)`

^^super^^

,,sub,,

_underline_
""")),

            ("links", "Links",
                _p("Links use the same syntax as in <i>markdown</i>.")
                + _code("[Visit My Website](http://tk-dev-software.com)")),

            ("codeblocks", "Code Blocks",
                _p("Code blocks are similar to <i>markdown</i>. Keyword highlighting is "
                   "supported for Python, C, C++, C#, JavaScript and Java. Other languages "
                   "get basic syntax highlighting. For keyword highlighting, specify the "
                   "language after the opening backticks.")
                + _code('''
```python
name = input("What's your name? ")
print(f"Hello, {name}!")
```
''')
                + _p("<b>Note:</b> when printing or exporting to PDF, make sure your code "
                     "does not exceed the available page width. Code that extends beyond "
                     "the page may be truncated or hidden.")),

            ("lists", "Lists",
                _p("Ordered and unordered lists are supported, including sub items.")
                + _code("""
- Item A
- Item B
    - Subitem
    - Subitem

1. First
2. Second
""")),

            ("todo", "ToDo Lists",
                _p("ToDo lists use the usual syntax of most markup languages.")
                + _code("""
[x] checked
[] unchecked
[ x ] checked
[   ] unchecked
""")),

            ("markers", "Markers",
                _p("Markers are colored text inserts with either a checkmark (✓) or a "
                   "cross (✕). If the specified color is not supported by your theme, "
                   "its default accent color is used.")
                + _code("""
[!green] This is green.
[!yellow] This is yellow.
[!red] This is red.
[!blue] This is blue.
[!example] Unsupported colors use the theme's default accent color.
[!fail] This is red with a cross.
""")),

            ("tables", "Tables",
                _p("Tables are written with the separator <code>|</code>. If there are "
                   "dashes below the first row, it becomes the table header.")
                + _code("""
| Name  | Age | Grade |
|-------|-----|-------|
| Alice | 17  | A     |
| Bob   | 16  | B     |
""")),

            ("macros", "Macros",
                _p("Macros are the easiest way to add special elements to a document. "
                   "All macros follow the same syntax:")
                + _code("""
::type optional-attributes
content inside macro...
::
""")
                + _p("Built-in macros:")
                + _code("""
::box type=danger title="Attention!"
Danger awaits...
::

::box type=warning title="Warning!"
Be warned!
::

::box type=info title="Information"
Be informed!
::

::def
(a+b)^^2^^ = a^^2^^ + 2ab + b^^2^^
::

::note
Remember this!
::

::box
Hello, I'm just a box!
::

::center
Centered text
::
""")
                + _p("Macros are equivalent to CSS classes. To add your own, add a class "
                     "to your theme's CSS file and use its name as the macro type.")),

            ("tocs", "Table of Contents (TOCs)",
                _p("<i>annaScript</i> can automatically generate TOCs from the headings inside a document. Their syntax is as following:") 
                + _code("""
::toc depth=3 title="Outline"

::
""")
                + _p("Both the <code>depth</code> and <code>title</code> parameters are optional. The TOC macro can be inserted wherever desired.")
            ),

            ("charts", "Charts",
                _p("Charts are macros as well. Two types are supported: <b>pie</b> charts "
                   "(with legend) and <b>bar</b> charts (without legend). Set the type "
                   "with <code>type=</code> and optionally a <code>title</code>.")
                + _p("Inside the macro, write a table with two columns: the label, and the "
                     "data as an integer or a float (separated by a dot).")
                + _p("<b>All entries of a pie chart must add up to 100</b>, otherwise the "
                     "chart does not reflect accurate data.")
                + _code("""
::chart type=pie title="My awesome pie chart"
|Label 1|20.5|
|Label 2|19.5|
|Label 3|60.0|
::

::chart type=bar title="My awesome bar chart"
|2023|20000|
|2024|25000|
|2025|27000|
::
""")
                + _p("If something is wrong, one of these messages is shown instead:")
                + _table([
                    ("Error creating chart, check table data!", "The data is faulty."),
                    ("Unsupported chart type", "The chart type is missing or not recognized."),
                    ("No data provided.", "There is no recognizable data in the macro."),
                ])),

                ("coordinates", "Coordinate Systems",
                    _p("Coordinate systems in <i>annaScript</i> support displaying points, vectors, "
                    "geometric objects and mathematical functions. The declaration follows this structure:")
                    + _code("""
::coordinates scale=scale title="My coordinate system"
|name|type|expression|
::
                """)
                    + _p("""If you do not want to include a label for an object, enter "none" in the first cell.""")
                    + _p("The <code>scale</code> and <code>title</code> parameters are optional. "
                        "<code>scale</code> determines the visible coordinate range and defaults to "
                        "<code>20</code>. The same scale is used for both axes. Values equal to or "
                        "greater than <code>2000</code> are not supported. "
                        "<code>title</code> specifies an optional title displayed above the coordinate system.")
                    + _p("Each object is declared on a separate line. Its name, type and expression "
                        "are enclosed in <code>|</code> characters and separated in that order.")
                    + _p("<b>Supported object types:</b>")
                    + _table([
                        ("point", "<code>x,y</code>", "Displays a point at the specified coordinates."),
                        ("vector", "<code>x,y</code>", "Displays a vector originating at <code>(0,0)</code>."),
                        ("segment", "<code>x1,y1;x2,y2</code>", "Displays a line segment between two points."),
                        ("line", "<code>x1,y1;x2,y2</code>", "Displays an infinite line through two points."),
                        ("ray", "<code>x1,y1;x2,y2</code>", "Displays a ray starting at the first point and passing through the second."),
                        ("circle", "<code>cx,cy,r</code>", "Displays a circle with centre <code>(cx,cy)</code> and radius <code>r</code>."),
                        ("ellipse", "<code>cx,cy,rx,ry</code>", "Displays an ellipse with centre <code>(cx,cy)</code> and radii <code>rx</code> and <code>ry</code>."),
                        ("polygon", "<code>x1,y1;x2,y2;...</code>", "Displays a polygon using the specified vertices."),
                        ("angle", "<code>x1,y1;x2,y2;x3,y3</code>", "Displays an angle defined by three points."),
                        ("function", "Mathematical expression", "Plots a mathematical function."),
                        ("area", "Mathematical expression(s)", "Plots the area between a function and either the x-axis or another function.")
                    ], header=["Type", "Expression format", "Description"])
                    + _p("Coordinates are written as comma-separated pairs (<code>x,y</code>). "
                        "When an object requires multiple points, separate the points using semicolons "
                        "(<code>;</code>). For an angle, the first point defines one arm, the second "
                        "point is the vertex, and the third point defines the other arm.")
                    + _p("<b>Functions:</b> functions can be plotted by specifying an expression using "
                        "<code>x</code> as the variable:")
                    + _code("""
::coordinates
|f|function|x**2|
::
                """)
                    + _p("By default, the function is plotted across the visible coordinate range. "
                        "You can optionally specify a custom domain using "
                        "<code>domain=start:end</code> as a fourth field:")
                    + _code("""
::coordinates
|f|function|x**2|domain=-5:5|
::
                """)
                    + _p("The specified domain determines the interval over which the function is evaluated. "
                        "Multiple functions can be included in the same coordinate system. "
                        "They are automatically assigned different colours.")
                    + _p("<b>Example:</b> the following example demonstrates the available object types:")
                    + _code("""
::coordinates scale=10 title="Example coordinate system"
|A|point|2,3|
|B|point|-2,1|
|v|vector|3,2|
|AB|segment|2,3;-2,1|
|l|line|1,2;-2,-1|
|r|ray|-3,0;2,2|
|c|circle|0,0,3|
|e|ellipse|0,0,4,2|
|P|polygon|-3,-2;0,3;3,-2|
|α|angle|1,0;0,0;0,1|
|f|function|x**2|
|g|function|2*x+1|domain=-5:5|
|h|function|0.02x**3|
|I|area|0.01x**3;0.02x**3|domain=0:100|
|none|area|-0.3x**2+4|domain=-3.7:3.7|
::
                """)
                    + _p("<b>Errors and limitations:</b>")
                    + _table([
                        ("Error rendering coordinate system, disallowed character(s) in expression!",
                        "Disallowed characters were used in an expression."),
                        ("Error rendering coordinate system, check syntax/expressions!",
                        "Any other syntax or expression error."),
                    ])
                    + _p("Additional limitations:")
                    + _code("""
- Lines, rays and segments use the first two points provided.
- Angles use the first three points provided.
- Polygons require at least three points.
- A line or ray cannot be drawn using two identical points.""")),

            ("themes", "Themes",
                _p("All themes are defined through CSS files. Select a theme and the light "
                   "or dark variant with meta tags:")
                + _code("""
@style: myTheme
@darkmode: true
""")
                + _p("To create your own theme, add a folder with the theme name to the "
                     "<code>/themes</code> folder and create the files <code>light.css</code> "
                     "and <code>dark.css</code> inside. The easiest way to start is to copy "
                     "and modify one of the built-in themes.")),
        ]

    # this is going to be a real pain to update.
    # going to replace this in the next update.

    # update 19/04/2026 - I, in fact, did not replace it.

    # update 13/07/2026 - It's coming soon, I promise...

    # update 15/07/2026 - Not yet...

    # update 11/09/2026 - I'm sure I will replace it soon...

    # update 28/09/2026 - It's getting repetitive...

    # Update 27/10/2026 - You won't believe this...

    # Update 05/11/2026 - Hahahahahahahahahahahahahahahaha

    def math_symbols(self):
        return [
            ("<->", "↔", "Logical equivalence / bidirectional arrow"),
            ("->", "→", "Right arrow"),
            ("=>", "⇒", "Implication"),
            ("<=>", "⇔", "Logical equivalence"),
            ("<=", "≤", "Less than or equal"),
            (">=", "≥", "Greater than or equal"),
            ("!=", "≠", "Not equal"),
            ("~ / ~~", "≈", "Approximately equal"),
            ("+-", "±", "Plus-minus"),
            ("-+", "∓", "Minus-plus"),
            ("<x>", "×", "Multiplication (with cross)"),
            ("<*>", "•", "Multiplication (with dot)"),
            (r"\div", "÷", "Division"),

            (r"\frac{x}{y}", "x / y", "Fraction"),
            (r"\bar{x}", "x", "Bar over x"),
            (r"\sqrt{x}", "√x", "Square Root"),
            (r"\binom{x}{y}", "x  y", "x over y"),
            (r"\lim_{x \to y}", "lim x → y", "Limit"),
            (r"\vec{a}", "a→", "Vector"),

            (r"\cong", "≅", "Congruent"),
            (r"\equiv", "≡", "Equivalent / identical"),
            (r"\impliedby", "⇐", "Implied by"),

            (r"\infty", "∞", "Infinity"),
            (r"\propto", "∝", "Proportional to"),

            (r"\forall", "∀", "For all"),
            (r"\exists", "∃", "There exists"),
            (r"\neg", "¬", "Logical NOT"),
            (r"\land", "∧", "Logical AND"),
            (r"\lor", "∨", "Logical OR"),

            (r"\in", "∈", "Element of"),
            (r"\notin", "∉", "Not element of"),
            (r"\ni", "∋", "Contains as a member"),
            (r"\cup", "∪", "Union"),
            (r"\cap", "∩", "Intersection"),
            (r"\emptyset", "∅", "Empty set"),
            (r"\setminus", "∖", "Set Minus"),

            (r"\sum", "∑", "Sum"),
            (r"\prod", "∏", "Product"),
            (r"\int", "∫", "Integral"),
            (r"\partial", "∂", "Partial derivative"),
            (r"\nabla", "∇", "Nabla / gradient"),
            (r"\aleph", "ℵ", "Aleph"),

            (r"\N", "ℕ", "Natural numbers"),
            (r"\Z", "ℤ", "Integers"),
            (r"\Q", "ℚ", "Rational numbers"),
            (r"\R", "ℝ", "Real numbers"),
            (r"\C", "ℂ", "Complex numbers"),
            (r"\P", "ℙ", "Probability space"),
            (r"\N0", "ℕ₀", "Natural numbers incl. zero"),
            (r"\R+", "ℝ⁺", "Positive real numbers"),
            (r"\Z-", "ℤ⁻", "Negative integers"),

            (r"\subset", "⊂", "Subset"),
            (r"\supset", "⊃", "Superset"),
            (r"\subseteq", "⊆", "Subset or equal"),
            (r"\supseteq", "⊇", "Superset or equal"),

            (r"\therefore", "∴", "Therefore"),
            (r"\because", "∵", "Because"),
            (r"\degree", "°", "Degree"),

            (r"\angle", "∠", "Angle"),
            (r"\perp", "⊥", "Perpendicular"),
            (r"\parallel", "∥", "Parallel"),
            (r"\tri", "△", "Triangle"),

            (r"\equilibrium", "⇌", "Chemical equilibrium"),
            (r"\benzene", "⌬", "Benzene ring"),
            (r"\std", "⦵", "Standard state"),
            (r"\nuclear", "☢", "Radioactive / nuclear"),
            (r"\hbar", "ℏ", "Planck constant"),
            (r"\ell", "ℓ", "Script l"),
        ]

    def greek_lower(self):
        return [
            (r"\alpha", "α", "Greek letter alpha"),
            (r"\beta", "β", "Greek letter beta"),
            (r"\gamma", "γ", "Greek letter gamma"),
            (r"\delta", "δ", "Greek letter delta"),
            (r"\epsilon", "ε", "Greek letter epsilon"),
            (r"\zeta", "ζ", "Greek letter zeta"),
            (r"\eta", "η", "Greek letter eta"),
            (r"\theta", "θ", "Greek letter theta"),
            (r"\iota", "ι", "Greek letter iota"),
            (r"\kappa", "κ", "Greek letter kappa"),
            (r"\lambda", "λ", "Greek letter lambda"),
            (r"\mu", "μ", "Greek letter mu"),
            (r"\nu", "ν", "Greek letter nu"),
            (r"\xi", "ξ", "Greek letter xi"),
            (r"\omicron", "ο", "Greek letter omicron"),
            (r"\pi", "π", "Greek letter pi"),
            (r"\rho", "ρ", "Greek letter rho"),
            (r"\sigma", "σ", "Greek letter sigma"),
            (r"\tau", "τ", "Greek letter tau"),
            (r"\upsilon", "υ", "Greek letter upsilon"),
            (r"\phi", "φ", "Greek letter phi"),
            (r"\chi", "χ", "Greek letter chi"),
            (r"\psi", "ψ", "Greek letter psi"),
            (r"\omega", "ω", "Greek letter omega")
        ]

    def greek_upper(self):
        return [
            (r"\Alpha", "Α", "Greek capital alpha"),
            (r"\Beta", "Β", "Greek capital beta"),
            (r"\Gamma", "Γ", "Greek capital gamma"),
            (r"\Delta", "Δ", "Greek capital delta"),
            (r"\Epsilon", "Ε", "Greek capital epsilon"),
            (r"\Zeta", "Ζ", "Greek capital zeta"),
            (r"\Eta", "Η", "Greek capital eta"),
            (r"\Theta", "Θ", "Greek capital theta"),
            (r"\Iota", "Ι", "Greek capital iota"),
            (r"\Kappa", "Κ", "Greek capital kappa"),
            (r"\Lambda", "Λ", "Greek capital lambda"),
            (r"\Mu", "Μ", "Greek capital mu"),
            (r"\Nu", "Ν", "Greek capital nu"),
            (r"\Xi", "Ξ", "Greek capital xi"),
            (r"\Omicron", "Ο", "Greek capital omicron"),
            (r"\Pi", "Π", "Greek capital pi"),
            (r"\Rho", "Ρ", "Greek capital rho"),
            (r"\Sigma", "Σ", "Greek capital sigma"),
            (r"\Tau", "Τ", "Greek capital tau"),
            (r"\Upsilon", "Υ", "Greek capital upsilon"),
            (r"\Phi", "Φ", "Greek capital phi"),
            (r"\Chi", "Χ", "Greek capital chi"),
            (r"\Psi", "Ψ", "Greek capital psi"),
            (r"\Omega", "Ω", "Greek capital omega")
        ]

    def general_symbols(self):
        return [
            (r"\copy", "©", "Copyright"),
            (r"\reg", "®", "Registered trademark"),
            (r"\tm", "™", "Trademark"),
            (r"\sm", "℠", "Service mark"),
            (r"\pcopy", "℗", "Phonogram copyright"),
            (r"\cmd", "⌘", "Command key"),
            (r"\opt", "⌥", "Option key"),
            (r"\shift", "⇧", "Shift key"),
            (r"\enter", "⏎", "Enter key"),
            (r"\back", "⌫", "Backspace"),
            (r"\blank", "␣", "Space"),
            (r"\settings", "⚙", "Settings"),
            (r"\para", "¶", "Paragraph mark"),
            (r"\dag", "†", "Dagger"),
            (r"\ddag", "‡", "Double dagger"),
            (r"\edit", "✎", "Edit"),
            (r"\ditto", "〃", "Ditto mark"),
            (r"\wat", "‽", "Interrobang"),
            (r"\sep", "⁂", "Asterism"),
            (r"\leaf", "❦", "Floral heart"),
            (r"\ok", "✓", "Success"),
            (r"\fail", "✗", "Failure"),
            (r"\warn", "⚠", "Warning"),
            (r"\mail", "✉", "Mail"),
            (r"\star", "★", "Star"),
            (r"\menu", "☰", "Menu"),
            (r"\power", "⏻", "Power"),
            (r"\doc", "🗎", "Document"),
            (r"\folder", "🗀", "Folder"),
            (r"\up", "↑", "Arrow Up"),
            (r"\down", "↓", "Arrow Down"),
            (r"\left", "←", "Arrow Left"),
            (r"\right", "→", "Arrow Right"),
            (r"\swap", "⇄", "Arrow Swap"),
            ("--", "–", "En dash"),
            ("---", "—", "Em dash"),
        ]

    def page_structure(self):
        return [
            (r"\br", "⏎", "Line Break"),
            (r"\hr", "——", "Horizontal rule (Separator)"),
            (r"\pg", "⏎ 🗎", "Page Break")
        ]

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("annaScript Studio")
        self.resize(1450, 900)
        self.setMinimumSize(900, 300)

        self.current_file = None
        self.last_preview_path = None
        self.document_modified = False

        splitter = QSplitter(Qt.Horizontal)

        self.editor = AScriptEditor()
        self.highlighter = AScriptHighlighter(self.editor.document())
        self.editor.highlighter = self.highlighter

        self.preview = QWebEngineView()
        self.preview.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.page = CustomWebEnginePage(self.preview)
        self.preview.setPage(self.page)

        settings_manager.show_load_warning(self) # in case someone had fun with settings.json

        splitter.addWidget(self.editor)
        splitter.addWidget(self.preview)
        splitter.setSizes([750, 650])

        self.update_timer = QTimer()
        self.update_timer.setInterval(150)
        self.update_timer.setSingleShot(True)
        self.editor.textChanged.connect(lambda: self.update_timer.start())
        self.update_timer.timeout.connect(self.compile_and_update_preview)

        self.editor.textChanged.connect(self.on_text_changed)

        compile_ops = {
            "compile": self.compile_and_update_preview_manually,
            "update_preview": self.update_preview,
        }

        file_ops = {
            "save": self.save_file,
            "save_as": self.save_file_as,
            "open": self.open_file,
            "new": self.new_file
        }
        edit_ops = {
            "undo": self.undo,
            "redo": self.redo,
            "open_find_dialog": self.open_find_dialog,
            "open_find_replace_dialog": self.open_find_replace_dialog,
        }
        clipboard_ops = {
            "cut": self.cut,
            "copy": self.copy,
            "paste": self.paste,
            "select_all": self.select_all
        }
        font_ops = {
            "underline": lambda: self.apply_formatting("underline"),
            "bold": lambda: self.apply_formatting("bold"),
            "italic": lambda: self.apply_formatting("italic"),
            "bold_italic": lambda: self.apply_formatting("bold_italic"),
            "highlight": lambda: self.apply_formatting("highlight"),
            "sub": lambda: self.apply_formatting("sub"),
            "super": lambda: self.apply_formatting("super"),
            "marker": lambda: self.apply_formatting("marker"),
            "center": lambda: self.apply_formatting("center"),
            "comment": lambda: self.apply_formatting("comment"),
            "code": lambda: self.apply_formatting("code"),
            "code_block": lambda: self.apply_formatting("code_block")
        }
        insert_ops = {
            "title": lambda: self.apply_formatting("title"),
            "heading": lambda: self.apply_formatting("heading"),
            "box": lambda: self.apply_formatting("box"),
            "box_danger": lambda: self.apply_formatting("box_danger"),
            "box_warning": lambda: self.apply_formatting("box_warning"),
            "box_info": lambda: self.apply_formatting("box_info"),
            "note": lambda: self.apply_formatting("note"),
            "def": lambda: self.apply_formatting("def"),
            "table": lambda: self.apply_formatting("table"),
            "coordinates": lambda: self.apply_formatting("coordinates"),
            "pie_chart": lambda: self.apply_formatting("pie_chart"),
            "bar_chart": lambda: self.apply_formatting("bar_chart"),
            "sqrt": lambda: self.apply_formatting("sqrt"),
            "frac": lambda: self.apply_formatting("frac"),
        }
        review_ops = {
            "open_dicts": self.open_dictdir,
        }
        export_ops = {
            "export": self.export_file,
            "export_pdf": self.export_file_to_pdf,
            "print": self.print_document,
            "copy_html": self.copy_html,
        }
        debug_ops = {
            "cleanup_tempdir": self.cleanup_tempdir,
            "open_tempdir": self.open_tempdir,
            "open_themesdir": self.open_themesdir,
            "open_basedir": self.open_basedir,
            "open_settings": self.open_settings,
            "trigger_welcome": self.trigger_welcome,
        }
        help_ops = {
            "show_about": self.show_about,
            "show_license": self.show_license,
            "show_symbol_ref": self.show_symbol_ref,
        }

        self.ribbon = RibbonMenu(compile_ops, file_ops, edit_ops, clipboard_ops, font_ops, insert_ops, review_ops, export_ops, debug_ops, help_ops)
        self.setMenuWidget(self.ribbon)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(splitter)
        self.setCentralWidget(container)

        self.setup_shortcuts()
        self.compile_and_update_preview()
        self.update_window_title()
        self.open_file_from_args()

        if update_available:
            self.show_update_dialog(LATEST_VERSION)

        self.trigger_welcome()

    def trigger_welcome(self):
        welcome_html = f"""
        <html>
        <head>
        <style>
            body {{
                background-color: #1E1E1E;
                color: #D4D4D4;
                font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
                font-size: 13px;
                line-height: 1.5;
                padding: 20px;
                margin: 0;
            }}
            .welcome-card {{
                background-color: #252526;
                border-left: 4px solid #8f0000;
                border-top: 1px solid #3E3E3E;
                border-right: 1px solid #3E3E3E;
                border-bottom: 1px solid #3E3E3E;
                border-radius: 4px;
                padding: 20px;
                margin-bottom: 16px;
            }}
            h2 {{
                color: #FFFFFF;
                font-size: 18px;
                font-weight: 600;
                margin-top: 0;
                margin-bottom: 8px;
            }}
            .subtitle {{
                color: #858585;
                font-size: 12px;
                font-style: italic;
                margin-bottom: 16px;
            }}
            p {{
                margin-top: 0;
                margin-bottom: 14px;
                color: #CCCCCC;
            }}
            .link-section {{
                background-color: #1A1A1A;
                border: 1px solid #2D2D2D;
                border-radius: 4px;
                padding: 12px 16px;
                margin-top: 16px;
            }}
            .link-section h3 {{
                color: #8f0000;
                font-size: 12px;
                margin-top: 0;
                margin-bottom: 8px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            ul {{
                margin: 0;
                padding-left: 20px;
                color: #B0B0B0;
            }}
            li {{
                margin-bottom: 6px;
            }}
            a {{
                color: #b83b3b;
                text-decoration: none;
            }}
            a:hover {{
                text-decoration: underline;
            }}
        </style>
        </head>
        <body>

        <div class="welcome-card">
            <h2>Welcome to annaScript Studio {CURRENT_VERSION}!</h2>
            <div class="subtitle">{"Begin typing in the editor" if not settings_manager.get("disable-realtime") else "Press compile"} or open a file to dismiss this screen.</div>
            
            <p>
                Ready to write? Start a new document in the editor or open an existing one with <kbd>CTRL-O</kbd>.
                Hope you enjoy using annaScript!
            </p>

            <div class="link-section">
                <h3>Useful Resources</h3>
                <ul>
                    <li>Visit the project page: <a href="https://tk-dev-software.com/annascript">tk-dev-software.com/annascript</a></li>
                    <li>Read the setup guide: <a href="https://github.com/{REPO_OWNER}/{REPO_NAME}?tab=readme-ov-file">annaScript Studio README</a></li>
                    <li>Follow the developer: <a href="https://github.com/hasderhi">@hasderhi on GitHub</a></li>
                </ul>
            </div>
        </div>

        </body>
        </html>
        """
        self.preview.setHtml(welcome_html)

    def show_update_dialog(self, LATEST_VERSION):
        info("Notifying user...")
        splash_hide()
        try:
            msg_box = QMessageBox(self)

            pixmap = QPixmap(resource_path("res/annascriptstudio.png"))
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    64, 64, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                msg_box.setIconPixmap(scaled_pixmap)
                
            msg_box.setWindowIcon(QIcon(resource_path("res/annascriptstudio.png")))
            msg_box.setWindowTitle("Update Available")
            msg_box.setText(f"A new version ({LATEST_VERSION}) is available!")
            msg_box.setInformativeText("Would you like to go to the download page?")
            
            msg_box.setStyleSheet("""
                QMessageBox {
                    background-color: #1E1E1E;
                }
                QLabel {
                    color: #D4D4D4;
                    font-size: 13px;
                    background: transparent;
                }
                QLabel#qt_msgbox_label {
                    color: #FFFFFF;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton {
                    background-color: #2D2D30;
                    color: #E0E0E0;
                    border: 1px solid #404040;
                    border-radius: 4px;
                    padding: 6px 16px;
                    font-size: 12px;
                    min-width: 75px;
                }
                QPushButton:hover {
                    background-color: #3E3E42;
                    border-color: #555555;
                    color: #FFFFFF;
                }
                QPushButton:default {
                    background-color:#8f0000;
                    border-color:#b83b3b;
                    color: #FFFFFF;
                }
                QPushButton:default:hover {
                    background-color:#b83b3b;
                    border-color:#b83b3b;
                }
                QPushButton:pressed {
                    background-color:#8f0000;
                    border-color:#8f0000;
                }
            """)
            
            download_button = msg_box.addButton("Download", QMessageBox.ButtonRole.AcceptRole)
            dismiss_button = msg_box.addButton("Later", QMessageBox.ButtonRole.RejectRole)
            msg_box.setDefaultButton(download_button)
            msg_box.exec()

            if msg_box.clickedButton() == download_button:
                webbrowser.open(f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/latest")
                info("User chose to download update, opening browser and continuing with startup...")
        finally:
            splash_show()

    def setup_shortcuts(self):
            QShortcut(QKeySequence("Ctrl+Return"), self, activated=self.compile_and_update_preview_manually)
            QShortcut(QKeySequence("Ctrl+N"), self, activated=self.new_file)
            QShortcut(QKeySequence("Ctrl+O"), self, activated=self.open_file)
            QShortcut(QKeySequence("Ctrl+S"), self, activated=self.save_file)
            QShortcut(QKeySequence("Ctrl+Shift+S"), self, activated=self.save_file_as)
            QShortcut(QKeySequence("Ctrl+P"), self, activated=self.print_document)
            QShortcut(QKeySequence("Ctrl+R"), self, activated=self.compile_and_update_preview)

            QShortcut(QKeySequence("Ctrl+U"), self, activated=lambda: self.apply_formatting("underline"))
            QShortcut(QKeySequence("Ctrl+B"), self, activated=lambda: self.apply_formatting("bold"))
            QShortcut(QKeySequence("Ctrl+I"), self, activated=lambda: self.apply_formatting("italic"))
            QShortcut(QKeySequence("Ctrl+Shift+B"), self, activated=lambda: self.apply_formatting("bold_italic"))
            QShortcut(QKeySequence("Ctrl+H"), self, activated=lambda: self.apply_formatting("highlight"))
            QShortcut(QKeySequence("Ctrl+/"), self, activated=lambda: self.apply_formatting("comment"))
            QShortcut(QKeySequence("Ctrl+Shift+C"), self, activated=lambda: self.apply_formatting("code"))
            QShortcut(QKeySequence("Ctrl+Shift+Alt+C"), self, activated=lambda: self.apply_formatting("code_multi"))
            QShortcut(QKeySequence("Ctrl+,"), self, activated=lambda: self.apply_formatting("sub"))
            QShortcut(QKeySequence("Ctrl+."), self, activated=lambda: self.apply_formatting("super"))

            QShortcut(QKeySequence("Ctrl+F"), self, activated=self.open_find_dialog)
            QShortcut(QKeySequence("Ctrl+Shift+F"), self, activated=self.open_find_replace_dialog)

            QShortcut(QKeySequence("Ctrl+E"), self, activated=self.export_file)
            QShortcut(QKeySequence("Ctrl+Shift+E"), self, activated=self.export_file_to_pdf)

            QShortcut(QKeySequence("Ctrl+Space"), self, activated=self.open_settings)

    def insert_text(self, text):
        cursor = self.editor.textCursor()
        cursor.insertText(text)

    def on_text_changed(self):
        self.document_modified = True
        self.update_window_title()

    def get_document_parameter(self, text: str, parameter_name: str) -> str: 
        # magical function that solves all my problems (or almost)
        prefix = f"@{parameter_name}:"
        
        for line in text.splitlines():
            line = line.strip()
            
            if not line or not line.startswith("@"):
                break
                
            if line.startswith(prefix):
                _, value = line.split(":", 1)
                return value.strip()
                            
        raise KeyError(f"Parameter '{parameter_name}' not found in the document header.")

    def update_window_title(self):
        base = "annaScript Studio"

        if not self.current_file:
            if self.document_modified:
                self.setWindowTitle(f"{base} – Untitled File *")
            else:
                self.setWindowTitle(f"{base} – Untitled File")
            return

        name = os.path.basename(self.current_file)

        if self.document_modified:
            self.setWindowTitle(f"{base} – {name} *")
        else:
            self.setWindowTitle(f"{base} – {name}")

    def open_settings(self):
        dialog = SettingsDialog(SETTINGS, callback_target=self, parent=self)
        dialog.exec()

    def apply_settings(self, settings_dict):
        global enable_realtime # not ideal, but will do for now
        settings_manager.save_settings(settings_dict)
        self.editor.update_font_size(
            settings_dict["font-size"]
        )
        spell_checker.configure(
            settings_dict["enable-spellcheck"],
            settings_dict["spellcheck-language"]
        )
        self.highlighter.rehighlight()
        enable_realtime = (settings_manager.get("disable-realtime") == False)
        success("Application settings successfully applied.")

    def maybe_save(self) -> bool:
            if not self.document_modified:
                return True

            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle("Unsaved Changes")
            msg.setText("You have unsaved changes.")
            msg.setInformativeText("Do you want to save them before proceeding?")
            msg.setStandardButtons(
                QMessageBox.Save |
                QMessageBox.Discard |
                QMessageBox.Cancel
            )
            msg.setDefaultButton(QMessageBox.Save)

            result = msg.exec()

            if result == QMessageBox.Save:
                return self.save_file()

            if result == QMessageBox.Discard:
                return True

            return False

    def new_file(self):
        if getattr(sys, "frozen", False):
            # Build > relaunch exe without args
            subprocess.Popen([sys.executable])
        else:
            # Normal Python > relaunch script with interpreter
            subprocess.Popen([sys.executable, sys.argv[0]])

    def save_file(self):
        if not self.current_file:
            return self.save_file_as()

        with open(self.current_file, "w", encoding="utf8") as f:
            f.write(self.editor.toPlainText())

        self.document_modified = False
        self.update_window_title()

    def save_file_as(self):
        editor_text = self.editor.toPlainText()
        try:
            default_filename = os.path.join(DEFAULT_PATH, f"{self.get_document_parameter(editor_text, 'title')}.ascr") 
        except:
            default_filename = os.path.join(DEFAULT_PATH, "untitled.ascr") 
        
        file_filter = "annaScript (*.ascr *.ascript)"
        
        path, selected_filter = QFileDialog.getSaveFileName(
            self, "Save annaScript", default_filename, file_filter
        )
        if not path:
            return
            
        _, ext = os.path.splitext(path)
        if not ext:
            default_ext = file_filter.split('(')[1].split()[0].replace('*', '')
            path += default_ext

        directory, filename = os.path.split(path)
        base_name, file_ext = os.path.splitext(filename)

        base_name = base_name.strip(" .")

        reserved_pattern = r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$"
        if re.match(reserved_pattern, base_name, re.IGNORECASE):
            base_name = f"_{base_name}"
            path = os.path.join(directory, base_name + file_ext)
            
            QMessageBox.warning(
                self, 
                "Reserved Name Adjusted", 
                f"The name you chose may be reserved by the OS. It has been saved as '{base_name}{file_ext}' to prevent file corruption."
            )

        self.current_file = path
        self.save_file()

    def open_file(self):
        if not self.maybe_save():
            return

        path, _ = QFileDialog.getOpenFileName(
            self, "Open annaScript", DEFAULT_PATH, "annaScript (*.ascr *.ascript)"
        )
        if not path:
            return

        self.current_file = path
        with open(path, "r", encoding="utf8") as f:
            self.editor.setPlainText(f.read())

        self.document_modified = False
        self.update_window_title()

    def open_file_from_args(self):
        if len(sys.argv) < 2:
            return

        # Normalize & absolutize path
        path = os.path.abspath(sys.argv[1])

        if not os.path.isfile(path):
            return

        if not self.maybe_save():
            return

        self.current_file = path
        with open(path, "r", encoding="utf-8") as f:
            self.editor.setPlainText(f.read())

        self.document_modified = False
        self.update_window_title()

    def export_file(self):
        text = self.editor.toPlainText()

        if self.current_file:
            default_filename = f"{self.current_file.removesuffix(".ascr")}.html"
        else:
            try:
                default_filename = os.path.join(DEFAULT_PATH, f"{self.get_document_parameter(text, 'title')}.html") 
            except:
                default_filename = os.path.join(DEFAULT_PATH, "untitled.html") 

        outfile, _ = QFileDialog.getSaveFileName(
            self,
            "Export HTML",
            default_filename,
            "HTML Files (*.html)"
        )

        if outfile:
            export_standalone_html(text, outfile)

    def export_file_to_pdf(self):
        text = self.editor.toPlainText()

        if self.current_file:
            default_filename = f"{self.current_file.removesuffix(".ascr")}.pdf"
        else:
            try:
                default_filename = os.path.join(DEFAULT_PATH, f"{self.get_document_parameter(text, 'title')}.pdf") 
            except:
                default_filename = os.path.join(DEFAULT_PATH, "untitled.pdf") 

        pdf_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export PDF",
            default_filename,
            "PDF Files (*.pdf)"
        )

        if not pdf_path:
            return

        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
        tmp.close()

        export_standalone_html(text, tmp.name)

        self.convert_to_pdf(tmp.name, pdf_path)

    def convert_to_pdf(self, html_path: str, pdf_path: str):
        self._pdf_page = QWebEnginePage()
        page = self._pdf_page

        layout = QPageLayout(
            QPageSize(QPageSize.PageSizeId.A4),
            QPageLayout.Orientation.Portrait,
            QMarginsF(20, 20, 20, 20),
            QPageLayout.Unit.Millimeter,
        )

        def on_pdf_finished(file_path, ok):
            if ok:
                success(f"PDF exported successfully -> {file_path}")
            else:
                error("PDF export failed.")
            try:
                os.remove(html_path)
            except OSError:
                pass
            page.deleteLater()
            self._pdf_page = None

        def on_load_finished(ok):
            if not ok:
                error("Failed to load HTML for PDF export.")
                return
            page.pdfPrintingFinished.connect(on_pdf_finished)
            page.printToPdf(pdf_path, layout)

        page.loadFinished.connect(on_load_finished)
        page.load(QUrl.fromLocalFile(os.path.abspath(html_path)))

    def print_document(self):
        try:
            info("Initiating printing dialog...")
            try:
                editor_text = self.editor.toPlainText()
                darkmode_value = self.get_document_parameter(editor_text, "darkmode")
                if str(darkmode_value).strip().lower() in ("1", "true", "yes"):
                    # if this is the case, the user probably doesn't want to continue - printer ink is expensive!
                    warning("Dark mode has been detected! Asking user before proceeding...")
                    msg = QMessageBox(self)
                    msg.setIcon(QMessageBox.Icon.Warning)
                    msg.setWindowTitle("Dark Mode is enabled.")
                    msg.setText("Dark Mode is enabled.")
                    msg.setInformativeText("Do you want to print this document?")
                    msg.setStandardButtons(
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    msg.setDefaultButton(QMessageBox.StandardButton.No)
                    if msg.exec() != QMessageBox.StandardButton.Yes:
                        warning("Aborting...")
                        return
                    warning("Printing anyway...")
            except KeyError:
                pass
            html = build_standalone_html(self.editor.toPlainText())

            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setPageLayout(QPageLayout(
                QPageSize(QPageSize.PageSizeId.A4),
                QPageLayout.Orientation.Portrait,
                QMarginsF(20, 20, 20, 20),
                QPageLayout.Unit.Millimeter,
            ))

            dialog = QPrintDialog(printer, self)
            dialog.setWindowTitle("Print Document")
            if dialog.exec() != QPrintDialog.DialogCode.Accepted:
                return

            view = QWebEngineView()
            self.print_view = view # must persist

            def on_print_finished(ok):
                if ok:
                    success("Document sent to printer.")
                else:
                    error("Printing failed.")
                view.deleteLater()
                if self.print_view is view:
                    self.print_view = None

            def on_load_finished(ok):
                if not ok:
                    error("Failed to render document for printing.")
                    view.deleteLater()
                    self.print_view = None
                    return
                view.printFinished.connect(on_print_finished)
                view.print(printer)

            view.loadFinished.connect(on_load_finished)
            view.setHtml(html)

        except Exception as e:
            error(f"Failed to print document: {e}")

    def copy_html(self):
        html = build_standalone_html(self.editor.toPlainText())
        QGuiApplication.clipboard().setText(html)

    def undo(self):
        self.editor.undo()

    def redo(self):
        self.editor.redo()

    def cut(self):
        self.editor.cut()

    def copy(self):
        self.editor.copy()

    def paste(self):
        self.editor.paste()

    def select_all(self):
        self.editor.selectAll()

    def open_find_dialog(self):
        dlg = FindReplaceDialog(self.editor, replace_mode=False, parent=self)
        dlg.show()

    def open_find_replace_dialog(self):
        dlg = FindReplaceDialog(self.editor, replace_mode=True, parent=self)
        dlg.show()

    def apply_formatting(self, format_type):
        wraps = {
            "underline": ("_", "_"),
            "bold": ("**", "**"),
            "italic": ("*", "*"),
            "bold_italic": ("***", "***"),
            "highlight": ("==", "=="),
            "comment": ("// ", ""),
            "marker": ("[!blue] ", ""),
            "code_multi": ("```\n", "\n```"),
            "sub": (",,", ",,"),
            "super": ("^^", "^^"),
            "center": ("::center\n", "\n::"),
            "code": ("`", "`"),
            "code_block": ("```language\n", "\n```"),

            "title": ("::title\n", "\n::"),
            "heading": ("#", ""),
            "box": ("::box\n", "\n::"),
            "box_danger": ("::box type=danger\n", "\n::"),
            "box_warning": ("::box type=warning\n", "\n::"),
            "box_info": ("::box type=info\n", "\n::"),
            "note": ("::note\n", "\n::"),
            "def": ("::def\n", "\n::"),
            "table": ("| ", " |"),
            "coordinates": ("::coordinates scale=20\n", "\n::"),
            "pie_chart": ("::chart type=pie\n", "\n::"),
            "bar_chart": ("::chart type=bar\n", "\n::"),

            "frac": ("\\frac{", "}{}"),
            "sqrt": ("\\sqrt{", "}"),
        }
        prefix, suffix = wraps.get(format_type, ("", ""))
        self.wrap_selection(prefix, suffix)

    def wrap_selection(self, prefix: str, suffix: str):
        cursor = self.editor.textCursor()
        selected_text = cursor.selectedText()

        cursor.beginEditBlock()

        if selected_text:
            start = cursor.selectionStart()
            end = cursor.selectionEnd()

            cursor.setPosition(start)
            cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
            cursor.removeSelectedText()

            cursor.insertText(prefix + selected_text + suffix)

            cursor.setPosition(
                start + len(prefix) + len(selected_text),
                QTextCursor.MoveMode.MoveAnchor
            )

        else:
            cursor.insertText(prefix + suffix)
            cursor.movePosition(
                QTextCursor.MoveOperation.Left,
                QTextCursor.MoveMode.MoveAnchor,
                len(suffix)
            )

        cursor.endEditBlock()
        self.editor.setTextCursor(cursor)

    def sanitize_traceback(self, exc: Exception) -> str:
        tb = traceback.extract_tb(exc.__traceback__)
        lines = []

        for frame in tb:
            filename = frame.filename.split("\\")[-1].split("/")[-1]
            lines.append(f"{filename}:{frame.lineno} → {frame.name}")

        return (
            "Error chain:\n"
            + "\n".join(lines)
            + f"\n\n{type(exc).__name__}: {exc}"
        )

    def compile_and_update_preview(self):
        if enable_realtime:
            source = self.editor.toPlainText()
            cursor = self.editor.textCursor()

            try:
                out_path = render_to_tempfile(source, cursor)
                self.last_preview_path = out_path
                self.preview.setUrl(QUrl.fromLocalFile(out_path))

            except Exception as e:
                safe_tb = self.sanitize_traceback(e)
                error_html = f"""
                <html>
                <head>
                <style>
                    body {{
                        background-color: #1E1E1E;
                        color: #D4D4D4;
                        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
                        font-size: 13px;
                        line-height: 1.5;
                        padding: 20px;
                        margin: 0;
                    }}

                    .error-card {{
                        background-color: #252526;
                        border-left: 4px solid #b83b3b;
                        border-top: 1px solid #3E3E3E;
                        border-right: 1px solid #3E3E3E;
                        border-bottom: 1px solid #3E3E3E;
                        border-radius: 4px;
                        padding: 16px;
                        margin-bottom: 16px;
                    }}
                    h2 {{
                        color: #8f0000;
                        font-size: 16px;
                        font-weight: 600;
                        margin-top: 0;
                        margin-bottom: 10px;
                    }}
                    p {{
                        margin-top: 0;
                        margin-bottom: 12px;
                        color: #CCCCCC;
                    }}
                    ul {{
                        margin: 0 0 16px 0;
                        padding-left: 20px;
                        color: #B0B0B0;
                    }}
                    li {{
                        margin-bottom: 6px;
                    }}
                    details {{
                        background-color: #1A1A1A;
                        border: 1px solid #2D2D2D;
                        border-radius: 4px;
                        margin-top: 12px;
                    }}
                    summary {{
                        padding: 8px 12px;
                        font-weight: 600;
                        color: #E57373;
                        cursor: pointer;
                        outline: none;
                        user-select: none;
                    }}
                    summary:hover {{
                        color: #EF9A9A;
                        background-color: #222222;
                    }}
                    pre {{
                        background-color: #111111;
                        padding: 12px;
                        margin: 0;
                        border-top: 1px solid #2D2D2D;
                        color: #FF8A80;
                        font-family: 'Consolas', 'Courier New', monospace;
                        font-size: 12px;
                        overflow-x: auto;
                        white-space: pre-wrap; /* Wrap long tracebacks beautifully */
                    }}
                    .footer {{
                        font-size: 11px;
                        color: #858585;
                        margin-top: 16px;
                        border-top: 1px solid #2D2D2D;
                        padding-top: 12px;
                    }}
                </style>
                </head>
                <body>
                <div class="error-card">
                    <h2>Compiler Error</h2>
                    <p>The compiler stopped because it encountered invalid annaScript syntax.</p>
                    
                    <ul>
                        <li>Check for missing brackets, macros, or keywords</li>
                        <li>Make sure all macros are properly closed</li>
                        <li>Verify indentation and nesting</li>
                    </ul>

                    <details>
                        <summary>Show details</summary>
                        <pre>{html.escape(safe_tb)}</pre>
                    </details>
                </div>

                <div class="footer">
                    If the error persists, contact the developer via <b>Help → Report a Bug</b>.
                </div>

                </body>
                </html>
                """
                self.preview.setHtml(error_html)
                if "NoneType" in str(e):
                    error(f"Failed to compile: {e} (Likely caused by invalid macro syntax)")
                else:
                    error(f"Failed to compile: {e}")

    def compile_and_update_preview_manually(self):
        source = self.editor.toPlainText()
        cursor = self.editor.textCursor()

        try:
            out_path = render_to_tempfile(source, cursor)
            self.last_preview_path = out_path
            self.preview.setUrl(QUrl.fromLocalFile(out_path))

        except Exception as e:
            safe_tb = self.sanitize_traceback(e)
            error_html = f"""
            <html>
            <head>
            <style>
                body {{
                    background-color: #1E1E1E;
                    color: #D4D4D4;
                    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
                    font-size: 13px;
                    line-height: 1.5;
                    padding: 20px;
                    margin: 0;
                }}

                .error-card {{
                    background-color: #252526;
                    border-left: 4px solid #b83b3b;
                    border-top: 1px solid #3E3E3E;
                    border-right: 1px solid #3E3E3E;
                    border-bottom: 1px solid #3E3E3E;
                    border-radius: 4px;
                    padding: 16px;
                    margin-bottom: 16px;
                }}
                h2 {{
                    color: #8f0000;
                    font-size: 16px;
                    font-weight: 600;
                    margin-top: 0;
                    margin-bottom: 10px;
                }}
                p {{
                    margin-top: 0;
                    margin-bottom: 12px;
                    color: #CCCCCC;
                }}
                ul {{
                    margin: 0 0 16px 0;
                    padding-left: 20px;
                    color: #B0B0B0;
                }}
                li {{
                    margin-bottom: 6px;
                }}
                details {{
                    background-color: #1A1A1A;
                    border: 1px solid #2D2D2D;
                    border-radius: 4px;
                    margin-top: 12px;
                }}
                summary {{
                    padding: 8px 12px;
                    font-weight: 600;
                    color: #E57373;
                    cursor: pointer;
                    outline: none;
                    user-select: none;
                }}
                summary:hover {{
                    color: #EF9A9A;
                    background-color: #222222;
                }}
                pre {{
                    background-color: #111111;
                    padding: 12px;
                    margin: 0;
                    border-top: 1px solid #2D2D2D;
                    color: #FF8A80;
                    font-family: 'Consolas', 'Courier New', monospace;
                    font-size: 12px;
                    overflow-x: auto;
                    white-space: pre-wrap; /* Wrap long tracebacks beautifully */
                }}
                .footer {{
                    font-size: 11px;
                    color: #858585;
                    margin-top: 16px;
                    border-top: 1px solid #2D2D2D;
                    padding-top: 12px;
                }}
            </style>
            </head>
            <body>
            <div class="error-card">
                <h2>Compiler Error</h2>
                <p>The compiler stopped because it encountered invalid annaScript syntax.</p>
                
                <ul>
                    <li>Check for missing brackets, macros, or keywords</li>
                    <li>Make sure all macros are properly closed</li>
                    <li>Verify indentation and nesting</li>
                </ul>

                <details>
                    <summary>Show details</summary>
                    <pre>{html.escape(safe_tb)}</pre>
                </details>
            </div>

            <div class="footer">
                If the error persists, contact the developer via <b>Help → Report a Bug</b>.
            </div>

            </body>
            </html>
            """
            self.preview.setHtml(error_html)
            if "NoneType" in str(e):
                error(f"Failed to compile: {e} (Likely caused by invalid macro syntax)")
            else:
                error(f"Failed to compile: {e}")

    def update_preview(self):
        self.preview.reload()

    def show_license(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("License")
        dlg.resize(550, 450)

        dlg.setStyleSheet("""
            QDialog {
                background-color: #1E1E1E;
                color: #D4D4D4;
            }
            QScrollArea {
                border: 1px solid #2D2D2D;
                background-color: #1E1E1E;
            }
            QScrollBar:vertical {
                border: none;
                background: #1E1E1E;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #424242;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: #4F4F4F;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
            QLabel {
                color: #CCCCCC;
                font-size: 13px;
                line-height: 1.4;
            }
            h1 {
                color: #FFFFFF;
                font-size: 18px;
                font-weight: 600;
                margin-bottom: 5px;
            }
            h2 {
                color: #8f0000;
                font-size: 14px;
                font-weight: 600;
                margin-top: 15px;
                margin-bottom: 5px;
            }
            hr {
                border: none;
                border-top: 1px solid #333333;
            }
        """)

        main_layout = QVBoxLayout(dlg)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        icon_row = QHBoxLayout()
        icon_row.setSpacing(16)
        
        icons_to_load = [
            ("res/apbl.png", 161, 60),
            ("res/annascriptstudio.png", 60, 60),
            ("res/annascript.png", 60, 60)
        ]

        for filename, width, height in icons_to_load:
            pixmap = QPixmap(resource_path(filename))
            if not pixmap.isNull():
                lbl = QLabel()
                lbl.setPixmap(pixmap.scaled(width, height, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                lbl.setFixedSize(width, height)
                icon_row.addWidget(lbl)
                
        icon_row.addStretch()
        main_layout.addLayout(icon_row)

        scroll = QScrollArea(dlg)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        
        scroll_content = QWidget()
        scroll_content.setObjectName("ScrollContent")
        scroll_content.setStyleSheet("background-color: #1E1E1E;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 10, 0)

        license_text = """
        <h1>License</h1>
        <p>The following part of the license applies to both <i>annaScript Studio</i> (The GUI editor) 
        and <i>annaScript</i> (The markup language):</p>

        <h2>MIT License</h2>
        <p>Copyright (c) 2025-2026 <b>Annabeth Kisling (tk_dev / hasderhi)</b></p>
        
        <p>Permission is hereby granted, free of charge, to any person obtaining a copy 
        of this software and associated documentation files (the "Software"), to deal 
        in the Software without restriction, including without limitation the rights 
        to use, copy, modify, merge, publish, distribute, sublicense, and/or sell 
        copies of the Software, and to permit persons to whom the Software is furnished 
        to do so, subject to the following conditions:</p>

        <p>The above copyright notice and this permission notice shall be included in all 
        copies or substantial portions of the Software.</p>

        <p style="font-family: monospace; color: #A0A0A0; font-size: 11px;">THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR 
        IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, 
        FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE 
        AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, 
        WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN 
        CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.</p>

        <hr>

        <p>The following parts of the license <b>only</b> apply to <i>annaScript Studio</i> (The GUI editor):</p>

        <h2>Note on Third-Party Libraries</h2>
        <p>This application ("annaScript Studio") uses <b>PySide6</b> (Qt for Python) for its GUI framework. 
        PySide6 is licensed under the <b>LGPLv3</b>, which allows dynamic linking in your application.
        The license is included below.</p>

        <p>The editor font used in <i>annaScript Studio</i> is <b>JetBrains Mono</b> by <i>JetBrains s.r.o</i>. 
        This font is licensed under the <b>SIL Open Font License 1.1</b>.</p>

        <hr>

        <h2>PySide6 (Qt for Python) license</h2>

        <h3>GNU LESSER GENERAL PUBLIC LICENSE</h3>
        <p>Version 3, 29 June 2007</p>

        <p>
            Copyright (C) 2007 Free Software Foundation, Inc.
            <a href="https://fsf.org/">https://fsf.org/</a><br>
            Everyone is permitted to copy and distribute verbatim copies
            of this license document, but changing it is not allowed.
        </p>

        <p>
            This version of the GNU Lesser General Public License incorporates
            the terms and conditions of version 3 of the GNU General Public
            License, supplemented by the additional permissions listed below.
        </p>

        <h3>0. Additional Definitions.</h3>

        <p>
            As used herein, "this License" refers to version 3 of the GNU Lesser
            General Public License, and the "GNU GPL" refers to version 3 of the GNU
            General Public License.
        </p>

        <p>
            "The Library" refers to a covered work governed by this License,
            other than an Application or a Combined Work as defined below.
        </p>

        <p>
            An "Application" is any work that makes use of an interface provided
            by the Library, but which is not otherwise based on the Library.
            Defining a subclass of a class defined by the Library is deemed a mode
            of using an interface provided by the Library.
        </p>

        <p>
            A "Combined Work" is a work produced by combining or linking an
            Application with the Library. The particular version of the Library
            with which the Combined Work was made is also called the "Linked
            Version".
        </p>

        <p>
            The "Minimal Corresponding Source" for a Combined Work means the
            Corresponding Source for the Combined Work, excluding any source code
            for portions of the Combined Work that, considered in isolation, are
            based on the Application, and not on the Linked Version.
        </p>

        <p>
            The "Corresponding Application Code" for a Combined Work means the
            object code and/or source code for the Application, including any data
            and utility programs needed for reproducing the Combined Work from the
            Application, but excluding the System Libraries of the Combined Work.
        </p>

        <h3>1. Exception to Section 3 of the GNU GPL.</h3>

        <p>
            You may convey a covered work under sections 3 and 4 of this License
            without being bound by section 3 of the GNU GPL.
        </p>

        <h3>2. Conveying Modified Versions.</h3>

        <p>
            If you modify a copy of the Library, and, in your modifications, a
            facility refers to a function or data to be supplied by an Application
            that uses the facility (other than as an argument passed when the
            facility is invoked), then you may convey a copy of the modified
            version:
        </p>

        <ol type="a">
            <li>
                under this License, provided that you make a good faith effort to
                ensure that, in the event an Application does not supply the
                function or data, the facility still operates, and performs
                whatever part of its purpose remains meaningful; or
            </li>
            <li>
                under the GNU GPL, with none of the additional permissions of
                this License applicable to that copy.
            </li>
        </ol>

        <h3>3. Object Code Incorporating Material from Library Header Files.</h3>

        <p>
            The object code form of an Application may incorporate material from
            a header file that is part of the Library. You may convey such object
            code under terms of your choice, provided that, if the incorporated
            material is not limited to numerical parameters, data structure
            layouts and accessors, or small macros, inline functions and templates
            (ten or fewer lines in length), you do both of the following:
        </p>

        <ol type="a">
            <li>
                Give prominent notice with each copy of the object code that the
                Library is used in it and that the Library and its use are
                covered by this License.
            </li>
            <li>
                Accompany the object code with a copy of the GNU GPL and this license
                document.
            </li>
        </ol>

        <h3>4. Combined Works.</h3>

        <p>
            You may convey a Combined Work under terms of your choice that,
            taken together, effectively do not restrict modification of the
            portions of the Library contained in the Combined Work and reverse
            engineering for debugging such modifications, if you also do each of
            the following:
        </p>

        <ol type="a">
            <li>
                Give prominent notice with each copy of the Combined Work that
                the Library is used in it and that the Library and its use are
                covered by this License.
            </li>
            <li>
                Accompany the Combined Work with a copy of the GNU GPL and this license
                document.
            </li>
            <li>
                For a Combined Work that displays copyright notices during
                execution, include the copyright notice for the Library among
                these notices, as well as a reference directing the user to the
                copies of the GNU GPL and this license document.
            </li>
            <li>
                Do one of the following:
                <ol type="a">
                    <li>
                        Convey the Minimal Corresponding Source under the terms of this
                        License, and the Corresponding Application Code in a form
                        suitable for, and under terms that permit, the user to
                        recombine or relink the Application with a modified version of
                        the Linked Version to produce a modified Combined Work, in the
                        manner specified by section 6 of the GNU GPL for conveying
                        Corresponding Source.
                    </li>
                    <li>
                        Use a suitable shared library mechanism for linking with the
                        Library. A suitable mechanism is one that (a) uses at run time
                        a copy of the Library already present on the user's computer
                        system, and (b) will operate properly with a modified version
                        of the Library that is interface-compatible with the Linked
                        Version.
                    </li>
                </ol>
            </li>
            <li>
                Provide Installation Information, but only if you would otherwise
                be required to provide such information under section 6 of the
                GNU GPL, and only to the extent that such information is
                necessary to install and execute a modified version of the
                Combined Work produced by recombining or relinking the
                Application with a modified version of the Linked Version. (If
                you use option 4d0, the Installation Information must accompany
                the Minimal Corresponding Source and Corresponding Application
                Code. If you use option 4d1, you must provide the Installation
                Information in the manner specified by section 6 of the GNU GPL
                for conveying Corresponding Source.)
            </li>
        </ol>

        <h3>5. Combined Libraries.</h3>

        <p>
            You may place library facilities that are a work based on the
            Library side by side in a single library together with other library
            facilities that are not Applications and are not covered by this
            License, and convey such a combined library under terms of your
            choice, if you do both of the following:
        </p>

        <ol type="a">
            <li>
                Accompany the combined library with a copy of the same work based
                on the Library, uncombined with any other library facilities,
                conveyed under the terms of this License.
            </li>
            <li>
                Give prominent notice with the combined library that part of it
                is a work based on the Library, and explaining where to find the
                accompanying uncombined form of the same work.
            </li>
        </ol>

        <h3>6. Revised Versions of the GNU Lesser General Public License.</h3>

        <p>
            The Free Software Foundation may publish revised and/or new versions
            of the GNU Lesser General Public License from time to time. Such new
            versions will be similar in spirit to the present version, but may
            differ in detail to address new problems or concerns.
        </p>

        <p>
            Each version is given a distinguishing version number. If the
            Library as you received it specifies that a certain numbered version
            of the GNU Lesser General Public License "or any later version"
            applies to it, you have the option of following the terms and
            conditions either of that published version or of any later version
            published by the Free Software Foundation. If the Library as you
            received it does not specify a version number of the GNU Lesser
            General Public License, you may choose any version of the GNU Lesser
            General Public License ever published by the Free Software Foundation.
        </p>

        <p>
            If the Library as you received it specifies that a proxy can decide
            whether future versions of the GNU Lesser General Public License shall
            apply, that proxy's public statement of acceptance of any version is
            permanent authorization for you to choose that version for the
            Library.
        </p>

        <hr>

        <h2>Spell-Check Dictionary Data Attribution</h2>

        <p>This application utilizes word frequency data derived from the 
        <a href="https://storage.googleapis.com/books/ngrams/books/datasetsv3.html">Google Books Ngram Viewer</a> dataset, 
        which is licensed under the <a href="https://creativecommons.org/licenses/by/3.0/">Creative Commons Attribution 3.0 Unported License</a>.</p>
        <p>The original dataset has been filtered and modified to compile the dictionary for this spell-checking tool.</p>

        <hr>

        <h2>SymSpellPy license</h2>

        <p>MIT License</p>

        <p>Copyright (c) 2025 <b>mmb L (Python port https://github.com/mammothb/symspellpy)</b></p>
        
        <p>Copyright (c) 2021 <b>Wolf Garbe (Original C# implementation https://github.com/wolfgarbe/SymSpell)</b></p>

        <p>Permission is hereby granted, free of charge, to any person obtaining a copy
        of this software and associated documentation files (the "Software"), to deal
        in the Software without restriction, including without limitation the rights
        to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
        copies of the Software, and to permit persons to whom the Software is
        furnished to do so, subject to the following conditions:</p>

        <p>The above copyright notice and this permission notice shall be included in all
        copies or substantial portions of the Software.</p>

        <p style="font-family: monospace; color: #A0A0A0; font-size: 11px;">
        THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
        IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
        FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
        AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
        LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
        OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
        SOFTWARE.</p>

        <hr>

        <h2>Lucide Icons License</h2>

        <p>ISC License</p>
        <p>Copyright (c) 2026 Lucide Icons and Contributors</p>
        
        <p>Permission to use, copy, modify, and/or distribute this software for any purpose with or 
        without fee is hereby granted, provided that the above copyright notice and this permission notice appear in all copies.</p>

        <p style="font-family: monospace; color: #A0A0A0; font-size: 11px;">THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS 
        ALL WARRANTIES WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL 
        THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE,
        DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE 
        OR PERFORMANCE OF THIS SOFTWARE.</p>

        <p>The following Lucide icons are derived from the Feather project:</p>

        <p><i>airplay, alert-circle, alert-octagon, alert-triangle, aperture, arrow-down-circle, arrow-down-left, arrow-down-right, arrow-down,
        arrow-left-circle, arrow-left, arrow-right-circle, arrow-right, arrow-up-circle, arrow-up-left, arrow-up-right, arrow-up, at-sign, calendar,
        cast, check, chevron-down, chevron-left, chevron-right, chevron-up, chevrons-down, chevrons-left, chevrons-right, chevrons-up, circle,
        clipboard, clock, code, columns, command, compass, corner-down-left, corner-down-right, corner-left-down, corner-left-up, corner-right-down,
        corner-right-up, corner-up-left, corner-up-right, crosshair, database, divide-circle, divide-square, dollar-sign, download, external-link,
        feather, frown, hash, headphones, help-circle, info, italic, key, layout, life-buoy, link-2, link, loader, lock, log-in, log-out, maximize,
        meh, minimize, minimize-2, minus-circle, minus-square, minus, monitor, moon, more-horizontal, more-vertical, move, music, navigation-2,
        navigation, octagon, pause-circle, percent, plus-circle, plus-square, plus, power, radio, rss, search, server, share, shopping-bag, sidebar,
        smartphone, smile, square, table-2, tablet, target, terminal, trash-2, trash, triangle, tv, type, upload, x-circle, x-octagon, x-square, x,
        zoom-in, zoom-out</i></p>

        <p><b>The MIT License (MIT) (for the icons listed above)</b></p>

        <p>Copyright (c) 2013-present Cole Bemis</p>

        <p>Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"),
        to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense,
        and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:</p>

        <p>The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.</p>

        <p style="font-family: monospace; color: #A0A0A0; font-size: 11px;">THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
        INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
        COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
        CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.</p>
        """

        license_label = QLabel(license_text)
        license_label.setTextFormat(Qt.TextFormat.RichText)
        license_label.setWordWrap(True)

        scroll_layout.addWidget(license_label)
        scroll.setWidget(scroll_content)
        
        main_layout.addWidget(scroll)
        dlg.exec()

    def show_symbol_ref(self):
        dlg = SymbolReferenceDialog()
        dlg.exec()

    def show_about(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("About")
        dlg.setFixedSize(580, 360)

        dlg.setStyleSheet("""
            QDialog {
                background-color: #1E1E1E;
                color: #D4D4D4;
            }
            QFrame#card {
                background-color: #252526;
                border: 1px solid #3E3E3E;
                border-radius: 6px;
            }
            QLabel {
                color: #CCCCCC;
                font-size: 12px;
            }
            QLabel#Title {
                color: #FFFFFF;
                font-size: 16px;
                font-weight: bold;
            }
            QLabel#Version {
                color: #b83b3b;
                font-size: 12px;
                font-weight: bold;
            }
            QLabel#Author {
                color: #858585;
                font-size: 11px;
            }
            a {
                color: #569CD6;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
        """)

        main_layout = QVBoxLayout(dlg)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)

        columns_layout = QHBoxLayout()
        columns_layout.setSpacing(15)

        def create_product_card(logo_name, title, version, author):
            card = QFrame()
            card.setObjectName("card")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(15, 15, 15, 15)
            card_layout.setSpacing(6)
            card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            pixmap = QPixmap(resource_path(logo_name))
            if not pixmap.isNull():
                icon_lbl = QLabel()
                icon_lbl.setPixmap(pixmap.scaled(56, 56, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                card_layout.addWidget(icon_lbl)

            t_lbl = QLabel(title)
            t_lbl.setObjectName("Title")
            t_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(t_lbl)

            v_lbl = QLabel(f"Version {version}")
            v_lbl.setObjectName("Version")
            v_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(v_lbl)

            a_lbl = QLabel(author)
            a_lbl.setObjectName("Author")
            a_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(a_lbl)

            links_layout = QHBoxLayout()
            links_layout.setSpacing(10)
            links_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            def make_link(text, url):
                lbl = QLabel(f'<a href="{url}">{text}</a>')
                lbl.setTextFormat(Qt.TextFormat.RichText)
                lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
                lbl.setOpenExternalLinks(True)
                lbl.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                return lbl

            links_layout.addWidget(make_link("Website", "https://tk-dev-software.com"))
            links_layout.addWidget(make_link("GitHub", f"https://github.com/{REPO_OWNER}"))
            card_layout.addLayout(links_layout)

            return card

        studio_card = create_product_card(
            "res/annascriptstudio.png", "annaScript Studio", f"{CURRENT_VERSION}", "Developed by Annabeth Kisling"
        )
        language_card = create_product_card(
            "res/annascript.png", "annaScript Core", f"{CURRENT_ANNASCRIPT_VERSION}", "Developed by Annabeth Kisling"
        )

        columns_layout.addWidget(studio_card)
        columns_layout.addWidget(language_card)
        main_layout.addLayout(columns_layout)

        dlg.exec()

    def cleanup_tempdir(self):
        cleanup_force()

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Success")
        msg.setText("Successfully deleted all temporary files.")
        msg.setStandardButtons(
            QMessageBox.Ok
        )
        msg.setDefaultButton(QMessageBox.Ok)
        msg.exec()

    def open_tempdir(self):
        open_file_or_dir(f"{tempfile.gettempdir()}/ascriptstudio")

    def open_themesdir(self):
        open_file_or_dir(THEMES_SRC)

    def open_basedir(self):
        open_file_or_dir(BASE_DIR)

    def open_dictdir(self):
        open_file_or_dir(f"{BASE_DIR}/res/dicts/")

    def closeEvent(self, event):
        if self.maybe_save():
            try:
                import glob
                for f in glob.glob(os.path.join(tempfile.gettempdir(), "ascript_preview_*.html")):
                    os.remove(f)
                cleanup_instance_directory()
                super().closeEvent(event)
            except:
                pass
            event.accept()
        else:
            event.ignore()

if __name__ == "__main__":
    app.setStyleSheet("""
    QMainWindow, QWidget {
        background-color: #202020;
        color: #ffffff;
    }
    """)
    # custom scrollbar because PySide defaults to a very 1995 one if global styles are overwritten
    app.setStyleSheet("""
    QScrollBar:vertical {
        border: none;
        background: transparent;
        width: 15px;
        margin: 0px;
    }

    QScrollBar:horizontal {
        border: none;
        background: transparent;
        height: 10px;
        margin: 0px;
    }

    QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
        background: #444444;
        min-height: 20px;
        min-width: 20px;
        border-radius: 5px;
        margin: 2px
    }

    QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {
        background: #666666;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        border: none;
        background: none;
        height: 0px;
        width: 0px;
    }

    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical,
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
        background: none;
    }""")

    splash_status("Building interface...")
    win = MainWindow()

    splash_status("Ready")
    win.show()
    splash_close()
    success("Created main window")
    app.exec()

success("Process exited")