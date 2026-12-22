"""Write README.md. With --preview, also write local pages that look like GitHub into the given folder."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = "https://raw.githubusercontent.com/neur0map/neur0map/main/profile"
GH = "https://github.com/"
PROJECTS = [
    ("ryoku", "Ryoku: the distribution and its desktop", GH + "Ryoku-dev/ryoku"),
    ("glazepkg", "GlazePKG: every package you have, in one list", GH + "neur0map/glazepkg"),
    ("ryostore", "RyoStore: widgets, plugins and lock screens", GH + "Ryoku-dev/ryostore"),
    ("ryotunes", "RyoTunes: YouTube, Spotify and SoundCloud together", GH + "Ryoku-dev/ryotunes"),
    ("ryoni", "Ryoni: agent chats, bot teams and scheduled work", GH + "Ryoku-dev/ryoni"),
    ("prowl", "Prowl: code search that cites file and line", GH + "Ryoku-dev/prowl"),
]
LINKS = [
    ("link-site", "Website: ryoku.dev", "https://ryoku.dev"),
    ("link-docs", "Docs", "https://docs.ryoku.dev"),
    ("link-discord", "Discord", "https://discord.gg/8KjBmUEyKA"),
    ("link-youtube", "YouTube", "https://www.youtube.com/@neur0_map"),
    ("link-x", "X", "https://x.com/neur0map"),
]


def film(name, alt, href, width="100%"):
    f = f"{RAW}/{name}"
    return (f'<a href="{href}"><picture><source media="(prefers-reduced-motion: reduce)" srcset="{f}-still.webp">'
            f'<source type="image/avif" srcset="{f}.avif"><img src="{f}.webp" width="{width}" align="top" alt="{alt}"></picture></a>')


# one paragraph with no spaces between images, so the tiles join into one picture
page = "<p>" + "".join([
    film("hero", "neur0map, lead developer of Ryoku, a Linux distribution. The system comes apart into its layers: desktop, shell, compositor, packages and distribution.", "https://ryoku.dev"),
    f'<a href="{GH}Ryoku-dev/ryoku"><img src="{RAW}/numbers.svg" width="100%" align="top" alt="Ryoku in numbers: GitHub stars, contributors, commits and the current release"></a>',
    film("desktops", "Desktops made by people who use Ryoku", "https://ryoku.dev/showroom"),
    *(film(*p, "33.33%") for p in PROJECTS),
    *(film(*k, "20%") for k in LINKS),
    film("install", "Install Ryoku: one command on Arch, CachyOS, Void or Fedora, or a signed ISO for a fresh disk", "https://ryoku.dev/#install"),
]) + "</p>\n"
(ROOT / "README.md").write_text("<!-- Written by profile/source/page.py -->\n\n" + page)

if "--preview" in sys.argv:
    out = Path(sys.argv[-1])
    body = page.replace(RAW, "profile")
    for theme, bg, fg, line in (("dark", "#0d1117", "#e6edf3", "#30363d"), ("light", "#fff", "#1f2328", "#d1d9e0")):
        (out / f"preview-{theme}.html").write_text(f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>neur0map</title>
<style>body{{margin:0;background:{bg};color:{fg};font:16px/1.5 sans-serif}}.w{{max-width:1216px;margin:24px auto;display:flex;gap:24px;padding:0 24px}}.s{{width:296px;flex:none}}.s img{{width:100%;border-radius:50%}}.c{{flex:1;min-width:0;border:1px solid {line};border-radius:6px;padding:24px}}.c p{{margin:0}}.c img{{max-width:100%}}@media(max-width:767px){{.w{{display:block;padding:0 16px}}.s{{display:none}}.c{{padding:16px}}}}</style>
<div class=w><div class=s><img src="https://github.com/neur0map.png?size=460"><h2>Carlos</h2></div><div class=c>{body}</div></div>""")
