#!/usr/bin/env python3
"""Build the public legal pages from legal/src/*.md.

Each source has a small front matter block (title, version, effective, path) and
markdown below it. Output: /<path>/index.html, a plain static page Vercel serves
at aitaya.ng/<path>. Run after editing a source:  python3 scripts/build-legal.py
Bump `version` in the source AND in the server (server/lib/legal.js) when people
must accept the change again.
"""
import pathlib, re, html, markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "legal" / "src"
ORDER = ["privacy", "terms", "community", "sellers", "taya"]

def front(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip().strip('"')
    return meta, text[m.end():]

docs = {}
for name in ORDER:
    meta, body = front((SRC / f"{name}.md").read_text(encoding="utf-8"))
    docs[name] = (meta, body)

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

PAGE = """<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title} · Aitaya</title>
<meta name="description" content="Aitaya {title}, version {version}, effective {effective}.">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/brand/favicon.svg?v=12" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=12">
<meta name="theme-color" content="#F6F1E6">
<style>
@font-face{{font-family:'GFS Didot';font-weight:400;font-display:swap;src:url(/assets/fonts/ofl/gfs-didot-latin-400-normal.woff2) format('woff2')}}
@font-face{{font-family:'Space Grotesk';font-weight:400;font-display:swap;src:url(/assets/fonts/ofl/space-grotesk-latin-400-normal.woff2) format('woff2')}}
@font-face{{font-family:'Space Grotesk';font-weight:500;font-display:swap;src:url(/assets/fonts/ofl/space-grotesk-latin-500-normal.woff2) format('woff2')}}
@font-face{{font-family:'Space Grotesk';font-weight:700;font-display:swap;src:url(/assets/fonts/ofl/space-grotesk-latin-700-normal.woff2) format('woff2')}}
:root{{--emerald:#1E5F4A;--deep:#153E31;--ink:#26282A;--cocoa:#4A3826;--bronze:#7C6320;--ivory:#F6F1E6;--paper:#FBF8F1;--line:rgba(74,56,38,.16)}}
*{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;scroll-padding-top:16px}}
body{{margin:0;background:var(--ivory);color:var(--ink);font:400 17px/1.65 'Space Grotesk',system-ui,sans-serif}}
a{{color:var(--emerald);text-underline-offset:3px}}
a:hover{{color:var(--deep)}}
a:focus-visible{{outline:2px solid var(--emerald);outline-offset:3px;border-radius:3px}}
.skip{{position:absolute;left:-999px}}.skip:focus{{left:16px;top:16px;background:var(--paper);padding:8px 12px;z-index:9}}
header.top{{max-width:820px;margin:0 auto;padding:28px 22px 8px;display:flex;align-items:center;justify-content:space-between;gap:16px}}
header.top img{{width:124px;height:auto;display:block}}
header.top nav{{font-size:14px;font-weight:500}}
main{{max-width:820px;margin:0 auto;padding:8px 22px 64px}}
.sheet{{background:var(--paper);border:1px dashed rgba(124,99,32,.38);border-radius:22px;padding:34px 30px 40px;
  box-shadow:0 1px 0 rgba(255,255,255,.8) inset,0 18px 40px -26px rgba(74,56,38,.45)}}
.kicker{{font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--bronze);margin:0 0 8px}}
h1{{font-family:'GFS Didot','Bodoni Moda',Didot,serif;font-weight:400;color:var(--deep);font-size:clamp(34px,6vw,48px);line-height:1.08;letter-spacing:-.01em;margin:0 0 10px}}
.meta{{font-size:14px;color:var(--cocoa);margin:0 0 22px}}
h2{{font-family:'GFS Didot','Bodoni Moda',Didot,serif;font-weight:400;color:var(--deep);font-size:26px;line-height:1.2;margin:38px 0 10px}}
p,li{{max-width:68ch}}
ul,ol{{padding-left:22px}}li{{margin:4px 0}}
strong{{font-weight:700;color:var(--deep)}}
.toc{{border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:14px 0;margin:0 0 8px;font-size:15px}}
.toc summary{{cursor:pointer;font-weight:700;color:var(--deep)}}
.toc ol{{columns:2;column-gap:28px;margin:10px 0 0}}
.tw{{overflow-x:auto;margin:14px 0;border:1px solid var(--line);border-radius:14px;background:#fff}}
table{{border-collapse:collapse;width:100%;font-size:15px;line-height:1.5}}
th,td{{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}}
th{{background:rgba(30,95,74,.07);color:var(--deep);font-weight:700;font-size:13px;letter-spacing:.02em}}
tr:last-child td{{border-bottom:0}}
footer.docs{{max-width:820px;margin:0 auto;padding:0 22px 48px;font-size:14px;color:var(--cocoa)}}
footer.docs ul{{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:8px 18px;margin:0 0 12px}}
footer.docs a[aria-current]{{color:var(--ink);font-weight:700;text-decoration:none}}
@media (max-width:600px){{body{{font-size:16px}}.sheet{{padding:24px 18px 30px;border-radius:18px}}.toc ol{{columns:1}}header.top img{{width:120px}}}}
@media (prefers-reduced-motion:reduce){{*{{scroll-behavior:auto}}}}
@media print{{body{{background:#fff}}.sheet{{border:0;box-shadow:none;padding:0}}header.top nav,.toc,footer.docs ul{{display:none}}}}
</style>
</head>
<body>
<a class="skip" href="#content">Skip to the document</a>
<header class="top">
  <a href="/" aria-label="Aitaya home"><img src="/assets/brand/aitaya-horizontal-emerald.svg" alt="Aitaya" width="124" height="40"></a>
  <nav aria-label="Help"><a href="mailto:aitaya.main@gmail.com">aitaya.main@gmail.com</a></nav>
</header>
<main id="content">
<article class="sheet">
<p class="kicker">Aitaya legal</p>
<h1>{title}</h1>
<p class="meta">Version {version} · Effective {effective}</p>
{toc}
{body}
</article>
</main>
<footer class="docs">
<ul>{links}</ul>
<p>KEISTRA DEV LIMITED (RC 7103513), trading as Aitaya · 970/971 Northern Highway, Utako, Abuja, Nigeria</p>
</footer>
</body>
</html>
"""

for name in ORDER:
    meta, body = docs[name]
    md = markdown.Markdown(extensions=["tables"])
    out = md.convert(body)
    heads = []
    def anchor(m):
        text = re.sub(r"<[^>]+>", "", m.group(1))
        i = "s-" + slug(text); heads.append((i, text))
        return f'<h2 id="{i}">{m.group(1)}</h2>'
    out = re.sub(r"<h2>(.*?)</h2>", anchor, out)
    out = out.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    toc = ""
    if len(heads) > 4:
        items = "".join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in heads)
        toc = f'<details class="toc"><summary>Contents</summary><ol>{items}</ol></details>'
    links = "".join(
        (f'<li><a href="/{docs[n][0]["path"]}" aria-current="page">{docs[n][0]["title"]}</a></li>' if n == name
         else f'<li><a href="/{docs[n][0]["path"]}">{docs[n][0]["title"]}</a></li>') for n in ORDER)
    page = PAGE.format(title=html.escape(meta["title"]), version=meta["version"], effective=meta["effective"],
                       toc=toc, body=out, links=links)
    dest = ROOT / meta["path"] / "index.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(page, encoding="utf-8")
    print("wrote", dest.relative_to(ROOT))
