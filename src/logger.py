import os
import sys
import time

def supports_color() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR") or os.environ.get("CLICOLOR_FORCE"):
        return True
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    if sys.platform == "win32":
        return (
            "WT_SESSION" in os.environ
            or "ANSICON" in os.environ
            or os.environ.get("TERM_PROGRAM") == "vscode"
        )
    return True

COLOR = supports_color()

def _c(code):
    return code if COLOR else ""

RED = _c("\033[0;31m")
GREEN = _c("\033[0;32m")
BLUE = _c("\033[0;34m")
PURPLE = _c("\033[0;35m")
YELLOW = _c("\033[1;33m")
WHITE = _c("\033[0;37m")
END = _c("\033[0m")

TITLE = f"{WHITE}[aScript]{END}"
DEBUG = f"{PURPLE}[DEBUG]{END}"
SUCCESS = f"{GREEN}[SUCCESS]{END}"
INFO = f"{BLUE}[INFO]{END}"
WARNING = f"{YELLOW}[WARNING]{END}"
ERROR = f"{RED}[ERROR]{END}"

def get_timestamp():
    timestamp = time.ctime().split()
    return f"[{timestamp[3]}]"

def title(version):
    print(TITLE, PURPLE, f"annaScript Studio {version} - Copyright (c) 2025-2026 Annabeth Kisling", END)

def website():
    print(TITLE, PURPLE, "Support: https://tk-dev-software.com/annascript", END)

def debug(msg):
    print(TITLE, get_timestamp(), DEBUG, PURPLE, msg, END)

def success(msg):
    print(TITLE, get_timestamp(), SUCCESS, GREEN, msg, END)

def info(msg):
    print(TITLE, get_timestamp(), INFO, BLUE, msg, END)

def warning(msg):
    print(TITLE, get_timestamp(), WARNING, YELLOW, msg, END)

def error(msg):
    print(TITLE, get_timestamp(), ERROR, RED, msg, END)