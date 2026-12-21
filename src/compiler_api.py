import base64
import uuid
import tempfile
import os
import re
import shutil
import time
 
from parser import parse_text
from renderer import render
from logger import (
    debug,
    success,
    info,
    warning,
    error
)

INSTANCE_ID = uuid.uuid4().hex
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
THEMES_SRC = os.path.join(BASE_DIR, "themes")
ROOT_TEMP = os.path.join(tempfile.gettempdir(), "ascriptstudio", INSTANCE_ID)
THEMES_DST = os.path.join(ROOT_TEMP, "themes")
 
def _ensure_temp_environment():
    os.makedirs(ROOT_TEMP, exist_ok=True)
 
    if not os.path.exists(THEMES_DST):
        info("Copying theme folder...")
        info(f"Instance ID: {INSTANCE_ID}")
        shutil.copytree(THEMES_SRC, THEMES_DST)
        success(f"Copied theme folder to {THEMES_DST}")
    else:
        pass
 
def _cleanup_old_previews():
    for filename in os.listdir(ROOT_TEMP):
        if filename == "themes":
            continue
        if filename.startswith("preview_") and filename.endswith(".html"):
            try:
                os.remove(os.path.join(ROOT_TEMP, filename))
            except Exception as e:
                warning(f"Could not delete old preview: {e}")

def render_to_tempfile(ascript_text: str, cursor=None) -> str:
    _ensure_temp_environment()
    _cleanup_old_previews()

    cursor_line = None
    if cursor is not None:
        cursor_line = cursor.blockNumber() + 1

    file_id = uuid.uuid4().hex
    output_path = os.path.join(ROOT_TEMP, f"preview_{file_id}.html")
    start_time = time.time()
    ast = parse_text(ascript_text)
    html_out = render(ast, cursor_line=cursor_line)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_out)

    elapsed = round((time.time() - start_time) * 1000, 2)
    if elapsed >= 200:
        warning("Compilation time > 200ms!") # easier lag detection
    info(f"wrote {output_path} in {elapsed}ms")
    return output_path

def cleanup_instance_directory():
    try:
        if os.path.exists(ROOT_TEMP):
            shutil.rmtree(ROOT_TEMP)
            info(f"Cleaned instance folder {ROOT_TEMP}")
        top_level = os.path.dirname(ROOT_TEMP)
        if os.path.exists(top_level) and not os.listdir(top_level):
            shutil.rmtree(top_level)
            info(f"Removed empty ascriptstudio root folder {top_level}")
    except Exception as e:
        warning(f"Cleanup failed: {e}")
 
 
def cleanup_force():
    TOP_LEVEL = os.path.dirname(ROOT_TEMP)
    try:
        if os.path.exists(TOP_LEVEL):
            for item in os.listdir(TOP_LEVEL):
                item_path = os.path.join(TOP_LEVEL, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                else:
                    os.remove(item_path)
            info(f"Cleaned all contents inside {TOP_LEVEL}")
        else:
            warning(f"Top-level folder {TOP_LEVEL} does not exist")
    except Exception as e:
        warning(f"Cleanup failed: {e}")
 
 
LINK_RE = re.compile(
    r"<link\b[^>]*?rel=['\"]stylesheet['\"][^>]*?href=['\"]([^'\"]+)['\"][^>]*?>",
    re.IGNORECASE | re.DOTALL,
)
 
IMPORT_RE = re.compile(r"@import\s+url\(\s*['\"]?([^'\")]+)['\"]?\s*\)\s*;")
 
FONT_RE = re.compile(r"url\(\s*['\"]?([^'\")]+\.(otf|ttf|woff2?))['\"]?\s*\)", re.IGNORECASE)
 
 
def _read_css(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        css = f.read()
 
    def embed_font(m):
        if "://" in m.group(1):
            return m.group(0)
        target = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
        if not os.path.exists(target):
            warning(f"Font missing: {target}")
            return m.group(0)
        with open(target, "rb") as f:
            data = base64.b64encode(f.read()).decode("ascii")
        return f'url("data:font/{m.group(2).lower()};base64,{data}")'
 
    css = FONT_RE.sub(embed_font, css)
 
    def inline_import(m):
        if "://" in m.group(1):
            return m.group(0)
        target = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
        if not os.path.exists(target):
            warning(f"Imported stylesheet missing: {target}")
            return ""
        return _read_css(target)
    
    return IMPORT_RE.sub(inline_import, css)
 
 
def build_standalone_html(ascript_text: str) -> str:
    html_out = render(parse_text(ascript_text))
    match = LINK_RE.search(html_out)
    if not match:
        warning("No stylesheet link found.")
        return html_out
    css_path = os.path.join(THEMES_SRC, match.group(1).replace("themes/", "", 1))
    if not os.path.exists(css_path):
        warning(f"Stylesheet missing: {css_path}")
        return html_out
    style_tag = "<style>\n" + _read_css(css_path) + "\n</style>"
    return LINK_RE.sub(lambda m: style_tag, html_out, count=1)
 
 
def export_standalone_html(ascript_text: str, output_path: str):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(build_standalone_html(ascript_text))
    success(f"Standalone export saved to: {output_path}")
    return output_path
 