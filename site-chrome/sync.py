"""Write the shared emnyeca.com bar, product footer and Patreon note into the EUB product pages.

Each product keeps a static copy, so its pages work on their own (local preview, a release archive) without
fetching anything from emnyeca.com. A page asks for a part with a marker pair; this script replaces what lies
between them and leaves everything else alone:

    <!--emn:bar product=seno mode=app--> ... <!--/emn:bar-->
    <!--emn:foot product=seno extra="Licenses|../licenses/" [mode=app]--> ... <!--/emn:foot-->
    <!--emn:support--> ... <!--/emn:support-->

mode=app marks a web app (a SENO room, the Changes editor, the emulator): there the bar's links open in a new
tab, so a click never ends a session. Product pages navigate in the same tab.

    python sync.py            # every product repository beside this one
    python sync.py --check    # fail if a page is out of date (nothing is written)
"""
from html import escape
from pathlib import Path
import re
import sys

GITHUB = Path(__file__).resolve().parents[2]
SITE = "https://emnyeca.com"
# Product repositories and the folders whose HTML carries markers. Build output is not listed: it is generated
# from these sources.
SOURCES = {
    "emiuet-session-fm1": ["app/site", "keyboard"],
    "seno": ["site"],
    "changes-web-private": ["index.html", "site"],
    "emusicca": ["site", "bridge/site"],
    "ireal-musicxml-converter": ["index.html"],
}
# The EUB menu, in the order of the EUB page's Softwares section. The colour is each product's own accent.
# UNLISTED products have the footer but no menu entry of their own: the Keyboard is part of Emiuet Session, reached
# from its pages, the iReal Pro converter is a tool reached from EUB Changes, and EUB Bridge, the Windows app the
# products share, is reached from the pages that use it and from the EUB page.
PRODUCTS = {
    "emiuet-session": ("Emiuet Session", "/eub/emiuet-session/", "#d8a756"),
    "emusicca": ("Emusicca", "/eub/emusicca/", "#86cdbf"),
    "changes": ("EUB Changes", "/eub/changes/", "#7c5cbf"),
    "seno": ("せーのっ！ SENO", "/eub/seno/", "#c98fa8"),
}
UNLISTED = {
    "keyboard": ("Emiuet Session for Keyboard", "/eub/emiuet-session/keyboard/", "#3f647d"),
    "ireal": ("iReal Pro to MusicXML Converter", "/tools/ireal-musicxml/", "#25485f"),
    "bridge": ("EUB Bridge", "/eub/bridge/", "#cba45f"),
}
MARKER = re.compile(r"<!--emn:(bar|foot|support)((?:\s+[a-z]+=(?:\"[^\"]*\"|\S+?))*)\s*-->(.*?)<!--/emn:\1-->", re.S)

STYLE = """<style>
.emn-bar,.emn-foot,.emn-support{font:12px/1.5 system-ui,-apple-system,"Segoe UI","Hiragino Sans","Yu Gothic UI",sans-serif;letter-spacing:.04em;box-sizing:border-box}
.emn-bar *,.emn-foot *,.emn-support *{box-sizing:border-box}
.emn-bar,.emn-foot,.emn-bar nav,.emn-foot nav,.emn-bar details,.emn-bar summary{margin:0;border:0;border-radius:0;max-width:none;width:auto;box-shadow:none;text-align:left}
.emn-bar summary,.emn-bar a,.emn-foot a,.emn-foot small,.emn-support a{font-size:inherit;font-weight:inherit;padding:0;background:none}
.emn-foot small{display:block;color:inherit}
:root:not([lang|=en]) .emn-en,:root[lang|=en] .emn-ja{display:none}
.emn-bar{position:relative;z-index:1000;display:flex;align-items:center;gap:18px;min-height:30px;padding:0 14px;background:#201924;color:#f4eee6}
.emn-bar a,.emn-bar summary{color:#f4eee6;text-decoration:none;cursor:pointer;white-space:nowrap}
.emn-bar a:hover,.emn-bar summary:hover{color:#d9aab9}
.emn-bar a:focus-visible,.emn-bar summary:focus-visible,.emn-foot a:focus-visible,.emn-support a:focus-visible{outline:2px solid #c69abb;outline-offset:2px}
.emn-bar .emn-home{font-weight:600;letter-spacing:.18em}
.emn-links{display:flex;align-items:center;gap:16px;margin-left:auto;overflow-x:auto;scrollbar-width:none}
.emn-eub{position:static}
.emn-eub summary{list-style:none}
.emn-eub summary::-webkit-details-marker{display:none}
.emn-eub summary::after{content:"";display:inline-block;width:5px;height:5px;margin:0 0 3px 6px;border:solid currentColor;border-width:0 1px 1px 0;transform:rotate(45deg);transition:transform .2s}
.emn-eub[open] summary::after{transform:translateY(3px) rotate(225deg)}
.emn-menu{position:absolute;top:100%;right:14px;min-width:240px;padding:8px;background:#2b222d;border:1px solid #ffffff20;border-radius:0 0 10px 10px;box-shadow:0 12px 30px #0006;animation:emn-in .18s ease-out}
.emn-menu a{display:flex;align-items:center;gap:10px;padding:7px 10px;border-radius:6px}
.emn-menu a:hover{background:#ffffff12}
.emn-menu a[aria-current]{background:#ffffff1a}
.emn-menu .emn-dot{width:8px;height:8px;border-radius:50%;background:var(--c);box-shadow:0 0 0 3px color-mix(in srgb,var(--c) 25%,transparent)}
.emn-menu .emn-top{color:#bbaeb8;border-bottom:1px solid #ffffff20;border-radius:6px 6px 0 0;margin-bottom:4px}
.emn-new{font-size:10px;opacity:.7}
@keyframes emn-in{from{opacity:0;transform:translateY(-4px)}}
@media (prefers-reduced-motion:reduce){.emn-menu{animation:none}.emn-eub summary::after{transition:none}}
.emn-foot{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;padding:16px 20px;background:#201924;color:#bbaeb8}
.emn-foot a{color:#f4eee6;text-decoration:none}
.emn-foot a:hover{color:#d9aab9}
.emn-foot nav{display:flex;flex-wrap:wrap;gap:6px 16px}
.emn-foot .emn-product{color:#f4eee6;font-weight:600;display:flex;align-items:center;gap:8px}
.emn-foot .emn-dot{width:8px;height:8px;border-radius:50%;background:var(--c)}
.emn-foot small{margin-left:auto;font-size:11px}
.emn-support{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;margin:28px 0;padding:12px 16px;border:1px solid color-mix(in srgb,currentColor 18%,transparent);border-radius:10px;font-size:13px;line-height:1.6}
.emn-support p{margin:0;flex:1 1 260px;opacity:.85}
.emn-support a{color:inherit;font-weight:600;white-space:nowrap}
@media (max-width:640px){.emn-bar{gap:12px;padding:0 10px}.emn-links{gap:12px}.emn-hide-narrow{display:none}.emn-menu{left:8px;right:8px}.emn-foot small{margin-left:0}}
</style>"""

SCRIPT = """<script>(()=>{const d=document.currentScript.parentElement.querySelector('.emn-eub');if(!d)return;
addEventListener('click',e=>{if(d.open&&!d.contains(e.target))d.open=false});
addEventListener('keydown',e=>{if(e.key==='Escape'&&d.open){d.open=false;d.querySelector('summary').focus()}});
for(const y of document.querySelectorAll('[data-emn-year]'))y.textContent=new Date().getFullYear()})()</script>"""


def both(ja, en):
    return f'<span class="emn-ja" lang="ja">{ja}</span><span class="emn-en" lang="en">{en}</span>'


def link(path, label, app, extra=""):
    target = ' target="_blank" rel="noopener"' if app else ""
    mark = ' <span aria-hidden="true">↗</span>' if app else ""
    return f'<a href="{SITE}{path}"{extra}{target}>{label}{mark}</a>'


def bar(attrs):
    app = attrs.get("mode") == "app"
    current = attrs.get("product")
    target = ' target="_blank" rel="noopener"' if app else ""
    items = []
    for key, (name, path, colour) in PRODUCTS.items():
        here = ' aria-current="page"' if key == current else ""
        items.append(f'<a href="{SITE}{path}"{here}{target} style="--c:{colour}"><span class="emn-dot" aria-hidden="true"></span>{escape(name)}</a>')
    menu = (f'<details class="emn-eub"><summary>EUB</summary><div class="emn-menu">'
            f'<a class="emn-top" href="{SITE}/eub/"{target}>Emnyeca’s Utility Builds</a>{"".join(items)}</div></details>')
    return (f'{STYLE}<nav class="emn-bar" aria-label="emnyeca.com">'
            f'{link("/", "EMNYECA", app, " class=\"emn-home\"")}'
            f'<div class="emn-links">{link("/about/", "About", app, " class=\"emn-hide-narrow\"")}{menu}'
            f'{link("/blog/", "Posts", app, " class=\"emn-hide-narrow\"")}{link("/contact/", "Contact", app)}'
            f'<a href="https://www.patreon.com/Emnyeca" target="_blank" rel="noopener">Patreon <span aria-hidden="true">↗</span></a>'
            f'</div>{SCRIPT}</nav>')


def foot(attrs):
    name, _, colour = {**PRODUCTS, **UNLISTED}[attrs["product"]]
    # mode=app: as in the bar, every link opens in a new tab, so leaving never ends what is playing
    new = ' target="_blank" rel="noopener"' if attrs.get("mode") == "app" else ""
    extra = "".join(f'<a href="{escape(href)}"{new}>{escape(label)}</a>'
                    for label, href in (item.split("|", 1) for item in attrs.get("extra", "").split(";") if item))
    return (f'<footer class="emn-foot"><span class="emn-product" style="--c:{colour}"><span class="emn-dot" aria-hidden="true"></span>{escape(name)}</span>'
            f'<nav aria-label="{escape(name)}">{extra}<a href="{SITE}/eub/"{new}>EUB</a><a href="{SITE}/contact/"{new}>Contact</a>'
            f'<a href="{SITE}/privacy-policy/"{new}>Privacy Policy</a><a href="https://www.patreon.com/Emnyeca" target="_blank" rel="noopener">Patreon</a></nav>'
            f'<small>© <span data-emn-year>2026</span> Emnyeca. All Rights Reserved.</small></footer>')


def support(_attrs):
    text = both("EUBのソフトウェアは、アムニェカが演奏の合間に個人でつくっています。Patreonでは制作の様子を少しずつ届けています。気に入ったら、のぞいてみてください。",
                "Emnyeca makes the EUB software independently, between performances. Patreon is where the making-of is shared. If you enjoy it, come and have a look.")
    label = both("Patreonで応援する", "Support on Patreon")
    return (f'<aside class="emn-support" aria-label="Patreon"><p>{text}</p>'
            f'<a href="https://www.patreon.com/Emnyeca" target="_blank" rel="noopener">{label} <span aria-hidden="true">↗</span></a></aside>')


PARTS = {"bar": bar, "foot": foot, "support": support}


def attributes(text):
    return {k: v.strip('"') for k, v in re.findall(r'([a-z]+)=("[^"]*"|\S+)', text)}


def render(html):
    return MARKER.sub(lambda m: f'<!--emn:{m[1]}{m[2]}-->{PARTS[m[1]](attributes(m[2]))}<!--/emn:{m[1]}-->', html)


def pages():
    for repo, entries in SOURCES.items():
        for entry in entries:
            path = GITHUB / repo / entry
            files = [path] if path.is_file() else sorted(path.rglob("*.html")) if path.is_dir() else []
            for file in files:
                if "node_modules" not in file.parts:
                    yield file


def main(check):
    stale = []
    for file in pages():
        html = file.read_text(encoding="utf-8")
        if "<!--emn:" not in html:
            continue
        updated = render(html)
        if updated != html:
            stale.append(file)
            if not check:
                file.write_bytes(updated.encode("utf-8"))
    for file in stale:
        print(("stale " if check else "wrote ") + str(file))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
