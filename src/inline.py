import re
import html



MATH_SYMBOLS = {
    "<->": "↔",
    "->": "→",
    "=>": "⇒",
    "<=>": "⇔",
    "<=": "≤",
    ">=": "≥",
    "!=": "≠",
    "~": "≈",
    "~~": "≈",

    r"\cong": "≅",
    r"\equiv": "≡",
    r"\impliedby": "⇐",

    "+-": "±",
    "-+": "∓",
    "<x>": "×",
    "<*>": "•",
    r"\div": "÷",

    r"\infty": "∞",
    r"\propto": "∝",

    r"\forall": "∀",
    r"\exists": "∃",
    r"\neg": "¬",

    r"\in": "∈",
    r"\notin": "∉",
    r"\cup": "∪",
    r"\cap": "∩",
    r"\emptyset": "∅",
    r"\land": "∧",
    r"\lor": "∨",
    r"\ni": "∋",
    r"\setminus": "∖",
    r"\aleph": "ℵ",

    r"\sum": "∑",
    r"\prod": "∏",
    r"\int": "∫",
    r"\partial": "∂",
    r"\nabla": "∇",

    r"\cdot": "·",
    r"\otimes": "⊗",
    r"\oplus": "⊕",

    r"\iint": "∬",
    r"\iiint": "∭",
    r"\oint": "∮",

    r"\N": "ℕ",
    r"\Z": "ℤ",
    r"\Q": "ℚ",
    r"\R": "ℝ",
    r"\C": "ℂ",
    r"\P": "ℙ",
    r"\N0": "ℕ₀",
    r"\R+": "ℝ⁺",
    r"\Z-": "ℤ⁻",

    r"\subset": "⊂",
    r"\supset": "⊃",
    r"\subseteq": "⊆",
    r"\supseteq": "⊇",

    r"\therefore": "∴",
    r"\because": "∵",
    r"\degree": "°",

    r"\angle": "∠",
    r"\perp": "⊥",
    r"\parallel": "∥",
    r"\tri": "△",

    r"\equilibrium": "⇌",
    r"\benzene": "⌬",
    r"\std": "⦵",
    r"\nuclear": "☢",
    r"\hbar": "ℏ",
    r"\ell": "ℓ",
}

GREEK = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ",
    r"\delta": "δ", r"\epsilon": "ε", r"\zeta": "ζ",
    r"\eta": "η", r"\theta": "θ", r"\iota": "ι",
    r"\kappa": "κ", r"\lambda": "λ", r"\mu": "μ",
    r"\nu": "ν", r"\xi": "ξ", r"\omicron": "ο",
    r"\pi": "π", r"\rho": "ρ", r"\sigma": "σ",
    r"\tau": "τ", r"\upsilon": "υ", r"\phi": "φ",
    r"\chi": "χ", r"\psi": "ψ", r"\omega": "ω",
}
GREEK_CAPS = {
    r"\Alpha": "Α", r"\Beta": "Β", r"\Gamma": "Γ",
    r"\Delta": "Δ", r"\Epsilon": "Ε", r"\Zeta": "Ζ",
    r"\Eta": "Η", r"\Theta": "Θ", r"\Iota": "Ι",
    r"\Kappa": "Κ", r"\Lambda": "Λ", r"\Mu": "Μ",
    r"\Nu": "Ν", r"\Xi": "Ξ", r"\Omicron": "Ο",
    r"\Pi": "Π", r"\Rho": "Ρ", r"\Sigma": "Σ",
    r"\Tau": "Τ", r"\Upsilon": "Υ", r"\Phi": "Φ",
    r"\Chi": "Χ", r"\Psi": "Ψ", r"\Omega": "Ω",
}

GENERAL_SYMBOLS = {
    "--": "–",
    "---": "—",
    r"\copy": "©",
    r"\reg": "®",
    r"\tm": "™",
    r"\sm": "℠",
    r"\pcopy": "℗",

    r"\cmd": "⌘",
    r"\opt": "⌥",
    r"\shift": "⇧",
    r"\enter": "⏎",
    r"\back": "⌫",
    r"\blank": "␣",
    r"\settings": "⚙",

    r"\para": "¶",
    r"\dag": "†",
    r"\ddag": "‡",
    r"\edit": "✎",

    r"\ditto": "〃",
    r"\wat": "‽",
    r"\sep": "⁂",
    r"\leaf": "❦",

    r"\ok": "✓",
    r"\fail": "✗",
    r"\warn": "⚠",
    r"\mail": "✉",
    r"\star": "★",
    r"\menu": "☰",
    r"\power": "⏻",
    r"\folder": "🗀",
    r"\doc": "🗎",

    r"\up": "↑",
    r"\down": "↓",
    r"\left": "←",
    r"\right": "→",
    r"\swap": "⇄",
}
STRUCTURE = {
    r"\br": "<br>",
    r"\hr": "<hr>",
    r"\pb": "<div class='page-break'><hr></div>",
}

SYMBOLS = {**MATH_SYMBOLS, **GENERAL_SYMBOLS, **GREEK, **GREEK_CAPS}
SYMBOL_KEYS = sorted(SYMBOLS, key=len, reverse=True)

FORMATS = [
    (r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>"),
    (r"\*\*(.+?)\*\*", r"<strong>\1</strong>"),
    (r"\*(.+?)\*", r"<em>\1</em>"),
    (r"==(.+?)==", r"<mark>\1</mark>"),
    (r"\^\^(.+?)\^\^", r"<sup>\1</sup>"),
    (r",,(.+?),,", r"<sub>\1</sub>"),
    (r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", r"<u>\1</u>"),
]


def apply_math_extensions(text):
    while True:
        before = text

        # Binomial
        binom_pattern = r"\\binom\{([^{}]+)\}\{([^{}]+)\}"
        text = re.sub(
            binom_pattern,
            r'<span class="binom"><span class="paren">(</span><span class="stack"><span>\1</span><span>\2</span></span><span class="paren">)</span></span>',
            text
        )

        # Fraction
        frac_pattern = r"\\frac\{([^{}]+)\}\{([^{}]+)\}"
        text = re.sub(
            frac_pattern,
            r'<span class="frac"><span>\1</span><span class="bottom">\2</span></span>',
            text
        )

        # Square root
        text = re.sub(
            r"\\sqrt\{([^{}]+)\}",
            r'√<span class="overline">\1</span>',
            text
        )

        # bar
        text = re.sub(
            r"\\bar\{([^{}]+)\}",
            r'<span class="overline">\1</span>',
            text
        )

        # vector
        text = re.sub(
            r"\\vec\{([^{}]+)\}",
            r'<span class="vec">\1<span class="arrow">→</span></span>',
            text
        )

        # limit
        text = re.sub(
            r"\\lim_\{([^{}]*)\s*\\to\s*([^{}]*)\}",
            r'<span class="lim"><span class="main">lim</span><span class="sub"><span>\1 → \2</span></span></span>',
            text
        )

        if text == before:
            return text


def parse_inline(text: str) -> str:
    if not text:
        return ""

    stash = []

    def keep(value):
        stash.append(value)
        return f"\x00{len(stash) - 1}\x00"

    def repl_code(m):
        return keep(f"<code>{html.escape(m.group(1))}</code>")

    def repl_href(m):
        href = m.group(2).strip()
        if href.lower().startswith("javascript:"):
            href = "#"
        return f"{m.group(1)}({keep(html.escape(href))})"

    text = re.sub(r"`([^`]+?)`", repl_code, text)
    text = re.sub(r"(\[[^\]]+\])\(([^)]+)\)", repl_href, text)

    for k in SYMBOL_KEYS:
        text = text.replace(k, SYMBOLS[k])

    text = html.escape(text)
    text = apply_math_extensions(text)

    for k, v in STRUCTURE.items():
        text = text.replace(k, v)

    for pattern, replacement in FORMATS:
        text = re.sub(pattern, replacement, text, flags=re.S)

    text = re.sub(r"\[([^\]]+)\]\((\x00\d+\x00)\)", r'<a href="\2">\1</a>', text)

    for i in reversed(range(len(stash))):
        text = text.replace(f"\x00{i}\x00", stash[i])

    return text