"""Build light_mode.svg and dark_mode.svg from profile.json.

Usage: python scripts/build_profile.py
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
WIDTH = 880
PAD_X = 26
COLS = 92          # monospace characters that fit on one line
LINE = 23          # row height
GAP = 8            # extra space before a section title
ROW_DELAY = 0.07   # seconds between rows

THEMES = {
    "light": dict(bg="#FFFFFF", bar="#F6F8FA", border="#D0D7DE", text="#24292F",
                  muted="#57606A", key="#0969DA", value="#0550AE", accent="#1A7F37"),
    "dark": dict(bg="#161B22", bar="#0D1117", border="#30363D", text="#C9D1D9",
                 muted="#7D8590", key="#58A6FF", value="#A5D6FF", accent="#3FB950"),
}


def span(cls, s):
    return f'<tspan class="{cls}">{escape(s)}</tspan>'


def rule(label_len):
    return " " + "-" * max(3, COLS - label_len - 1)


def build(profile, theme):
    c = THEMES[theme]
    rows = []  # (y, inner_markup, extra_class)
    y = 70
    rows.append((y, span("accent", profile["prompt"]) + span("muted", rule(len(profile["prompt"])))))
    for section in profile["sections"]:
        if section["title"]:
            y += LINE + GAP
            label = f"- {section['title']}"
            rows.append((y, span("text", label) + span("muted", rule(len(label)))))
        for key, value in section["rows"]:
            y += LINE
            rows.append((y, span("muted", ". ") + span("key", key) + span("muted", ": ") + span("value", value)))

    y += LINE + GAP
    typed_y = y
    typed = span("accent", "$ echo ") + span("text", f'"{profile["tagline"]}"')
    y += LINE
    prompt_y = y
    height = y + 26

    n = len(rows)
    typed_delay = n * ROW_DELAY
    type_dur = typed_delay + 1.6
    start = typed_delay / type_dur
    width_inner = WIDTH - 2 * PAD_X

    out = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(profile["username"])} GitHub profile</title>',
        '<desc id="desc">An animated terminal card listing role, focus, education, '
        'technical stack and contact details.</desc>',
        "<defs>",
        '<clipPath id="typewriter">',
        f'<rect x="{PAD_X}" y="{typed_y - 15}" height="{LINE}" width="{width_inner}">',
        f'<animate attributeName="width" values="0;0;{width_inner}" keyTimes="0;{start:.3f};1" '
        f'dur="{type_dur:.2f}s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.2 .6 .3 1"/>',
        "</rect>",
        "</clipPath>",
        "</defs>",
        "<style>",
        "text, tspan { white-space: pre; font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, "
        "Consolas, 'Liberation Mono', monospace; }",
        "text { font-size: 15px; }",
        f".text {{ fill: {c['text']}; }}",
        f".muted {{ fill: {c['muted']}; }}",
        f".key {{ fill: {c['key']}; font-weight: 700; }}",
        f".value {{ fill: {c['value']}; }}",
        f".accent {{ fill: {c['accent']}; font-weight: 700; }}",
        f".chrome {{ fill: {c['muted']}; font-size: 13px; }}",
        ".row { animation: reveal .5s cubic-bezier(.22,.61,.36,1) backwards; }",
        "@keyframes reveal { from { opacity: 0; transform: translateX(-12px); } to { opacity: 1; transform: none; } }",
        ".typed { clip-path: url(#typewriter); animation: none; }",
        f".prompt {{ animation-delay: {type_dur:.2f}s !important; }}",
        f".cursor {{ fill: {c['accent']}; animation: blink 1.06s step-end infinite; }}",
        "@keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }",
        "@media (prefers-reduced-motion: reduce) { .row, .cursor { animation: none; } .typed { clip-path: none; } }",
        "</style>",
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="12" fill="{c["bg"]}" stroke="{c["border"]}"/>',
        f'<path d="M0.5 12.5a12 12 0 0 1 12-12h{WIDTH - 25}a12 12 0 0 1 12 12v26H0.5z" fill="{c["bar"]}"/>',
        f'<line x1="0.5" y1="38.5" x2="{WIDTH - 0.5}" y2="38.5" stroke="{c["border"]}"/>',
        '<circle cx="24" cy="19.5" r="6" fill="#FF5F56"/>',
        '<circle cx="44" cy="19.5" r="6" fill="#FFBD2E"/>',
        '<circle cx="64" cy="19.5" r="6" fill="#27C93F"/>',
        f'<text class="chrome" x="{WIDTH // 2}" y="24" text-anchor="middle">{escape(profile["prompt"])}: ~</text>',
    ]
    for i, (ry, inner) in enumerate(rows):
        out.append(f'<text class="row" x="{PAD_X}" y="{ry}" style="animation-delay:{i * ROW_DELAY:.2f}s">{inner}</text>')
    out.append(f'<text class="row typed" x="{PAD_X}" y="{typed_y}" style="animation-delay:{typed_delay:.2f}s">{typed}</text>')
    out.append(f'<text class="row prompt" x="{PAD_X}" y="{prompt_y}" style="animation-delay:{typed_delay + ROW_DELAY:.2f}s">'
               f'{span("accent", "$ ")}<tspan class="cursor">█</tspan></text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    for theme in THEMES:
        for section in profile["sections"]:
            for key, value in section["rows"]:
                if len(key) + len(value) + 4 > COLS:
                    raise SystemExit(f"Row too long for the card: {key}: {value}")
        (ROOT / f"{theme}_mode.svg").write_text(build(profile, theme), encoding="utf-8")
        print(f"wrote {theme}_mode.svg")


if __name__ == "__main__":
    main()
