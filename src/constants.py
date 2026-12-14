"""
Constants go here
"""

# Versions and stuff
CURRENT_VERSION = "v1.3.4"
CURRENT_ANNASCRIPT_VERSION = "v1.2.3"

# Repo owner (necessary for links and update detection)
# change these if you've forked the repo
REPO_OWNER = "hasderhi"
REPO_NAME = "annascript-studio"

# Spellcheck
SPELLCHECK_LANGUAGES = {
    "English": "en",
    "Deutsch": "de",
    "Español": "es",
    "Français": "fr",
    "Italiano": "it",
}

SETTINGS = {
    "General": {
        # still working on these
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

# allowed extensions, everything else will not be opened by the preview.
# this is only a draft, will revisit it when the asset logic is implemented.
LOCAL_ASSET_EXTENSIONS = {
    '.html', '.htm', '.xhtml', '.xml', '.json', '.js', '.css',
    '.txt', '.md', '.pdf', '.csv', '.tsv',
    '.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp', '.bmp', '.ico', '.tiff',
    '.mp3', '.wav', '.ogg', '.m4a', '.flac', '.aac',
    '.mp4', '.webm', '.ogv', '.mov', '.avi', '.mkv'
}

GUIDE_CSS = """
    body { color: #D4D4D4; font-size: 13px; }
    h1 { color: #FFFFFF; font-size: 20px; }
    h2 { color: #FFFFFF; font-size: 16px; margin-top: 18px; }
    a { color: #b83b3b; }
    code { background-color: #2D2D2D; color: #E0E0E0; font-family: Consolas, monospace; }
    pre { background-color: #1E1E1E; color: #E0E0E0; font-family: Consolas, monospace; }
    th { background-color: #2D2D2D; color: #FFFFFF; }
"""