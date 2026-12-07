"""Build the Elementa Farms site: src/ -> docs/  (images are made separately by tools/images.py)

  py -P tools/build.py

Pages live in src/pages/<slug>.html and start with a JSON comment:
  <!--page {"title": "...", "desc": "...", "nav": "stay", "og": "suite"} -->
Tokens: {{root}} {{header}} {{footer}} {{quick}} {{year}} {{i:icon}} {{img:name}} {{img:name|eager}} {{src:name}}
"""
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DOCS = ROOT / "docs"
SITE_URL = "https://elementafarms.com/"
# Preview on GitHub Pages (https://zeus-shourya.github.io/elementa-farms-site/): keep it out of search engines and
# point the 404 page at the sub-folder. For the real launch set PREVIEW = False and BASE = "/".
PREVIEW = False
BASE = "/"
sys.path.insert(0, str(ROOT / "tools"))
from images import PHOTOS  # noqa: E402  (alt text lives with the image list)

HEAD = """<!doctype html>
<html lang="en-IN" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#FFFCF7">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Elementa Farms">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}img/{og}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="manifest" href="{root}site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..700;1,6..96,400..700&family=Jost:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}css/site.css?v={ver}">
{extra_head}</head>
<body data-page="{slug}">
"""

JSONLD = {
    "@context": "https://schema.org",
    "@type": ["Resort", "EventVenue", "Restaurant"],
    "name": "Elementa Farms",
    "description": "Luxury stay, restaurant, Hypnosis Club and banquets for weddings and celebrations on Murthal Road, Sonipat.",
    "url": SITE_URL,
    "telephone": "+91-9138740110",
    "email": "sales@elementafarms.com",
    "image": SITE_URL + "img/og.jpg",
    "logo": SITE_URL + "img/elementa-logo.png",
    "address": {"@type": "PostalAddress", "streetAddress": "Opposite ASR CNG Filling Station, Murthal Road",
                "addressLocality": "Sonipat", "addressRegion": "Haryana", "postalCode": "131001", "addressCountry": "IN"},
    "sameAs": ["https://www.instagram.com/elementafarms/"],
    "servesCuisine": "Indian",
    "priceRange": "₹₹₹",
}


def icon(name):
    return f'<svg class="i" aria-hidden="true"><use href="#i-{name}"/></svg>'


def img(name, root, eager=False, sizes="(max-width: 900px) 100vw, 50vw"):
    if name not in PHOTOS:
        raise SystemExit(f"unknown image {name}")
    alt = PHOTOS[name][2]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img src="{root}img/{name}-m.jpg" srcset="{root}img/{name}-m.jpg 760w, {root}img/{name}.jpg 1600w" '
            f'sizes="{sizes}" alt="{alt}" {load}>')


def render(slug, text, partials, ver):
    m = re.match(r"\s*<!--page\s+(\{.*?\})\s*-->", text, re.S)
    if not m:
        raise SystemExit(f"{slug}: missing <!--page {{...}} --> header")
    meta = json.loads(m.group(1))
    body = text[m.end():]
    depth = 0 if slug == "index" else 1
    root = "../" * depth
    url = SITE_URL + ("" if slug == "index" else f"{slug}/")
    extra = '<meta name="robots" content="noindex, nofollow">\n' if PREVIEW else ""
    if slug == "index":
        extra += f'<script type="application/ld+json">{json.dumps(JSONLD, ensure_ascii=False)}</script>\n'
    head = HEAD.format(title=meta["title"], desc=meta["desc"], url=url, site=SITE_URL, og=meta.get("og", "og"),
                       root=root, ver=ver, extra_head=extra, slug=slug)
    scripts = f'<script src="{root}js/site.js?v={ver}"></script>\n'
    if meta.get("booking"):
        scripts += f'<script src="{root}js/booking.js?v={ver}"></script>\n'
    html = head + partials["icons"] + partials["header"] + "<main id=\"main\">" + body + "</main>\n" + partials["footer"] + scripts + "</body>\n</html>\n"
    html = html.replace("{{quick}}", partials["quick"])
    html = re.sub(r"\{\{img:([a-z0-9-]+)(\|eager)?\}\}", lambda mm: img(mm.group(1), "{{root}}", bool(mm.group(2))), html)
    html = re.sub(r"\{\{src:([a-z0-9-]+)(-m)?\}\}", lambda mm: f"{{{{root}}}}img/{mm.group(1)}{mm.group(2) or ''}.jpg", html)
    html = re.sub(r"\{\{i:([a-z]+)\}\}", lambda mm: icon(mm.group(1)), html)
    html = html.replace("{{root}}", root).replace("{{year}}", str(datetime.date.today().year))
    nav = meta.get("nav", slug)
    html = html.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"')
    left = re.findall(r"\{\{[^}]+\}\}", html)
    if left:
        raise SystemExit(f"{slug}: unfilled tokens {sorted(set(left))}")
    return html, url


def audit(pages):
    """Every local href/src must exist in docs/."""
    bad = []
    for path in pages:
        html = path.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src|data-src|data-full)="([^"#?]+)', html):
            if re.match(r"(https?:|mailto:|tel:|data:)", ref):
                continue
            if ref.startswith(BASE):
                ref = "/" + ref[len(BASE):]
            target = (DOCS / ref.lstrip("/")).resolve() if ref.startswith("/") else (path.parent / ref).resolve()
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                bad.append(f"{path.relative_to(DOCS)} -> {ref}")
    for b in sorted(set(bad)):
        print("  MISSING", b)
    return not bad


def main():
    ver = datetime.datetime.now().strftime("%m%d%H%M")
    partials = {p.stem: p.read_text(encoding="utf-8") for p in (SRC / "partials").glob("*.html")}
    for p in ("header", "footer", "quick"):
        partials[p] = partials[p]
    for d in ("css", "js"):
        shutil.copytree(SRC / d, DOCS / d, dirs_exist_ok=True)
    written, urls = [], []
    for page in sorted((SRC / "pages").glob("*.html")):
        slug = page.stem
        html, url = render(slug, page.read_text(encoding="utf-8"), partials, ver)
        out = DOCS / ("index.html" if slug in ("index",) else ("404.html" if slug == "404" else f"{slug}/index.html"))
        out.parent.mkdir(parents=True, exist_ok=True)
        if slug == "404":
            html = html.replace('href="../', f'href="{BASE}').replace('src="../', f'src="{BASE}').replace('srcset="../', f'srcset="{BASE}')
            html = html.replace(', ../img/', f', {BASE}img/')
        out.write_text(html, encoding="utf-8")
        written.append(out)
        if slug != "404":
            urls.append(url)
    (DOCS / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    robots = "User-agent: *\nDisallow: /\n" if PREVIEW else f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n"
    (DOCS / "robots.txt").write_text(robots, encoding="utf-8")
    (DOCS / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#FFFCF7"/>'
                                      '<path d="M32 10c12 0 20 9 20 20v24H12V30c0-11 8-20 20-20Z" fill="none" stroke="#BC8C43" stroke-width="3.5"/>'
                                      '<path d="M22 46c0-12 7-19 20-21-1 13-8 20-19 21" fill="#4E7F33"/><path d="M22 46l10-10" stroke="#FFFCF7" stroke-width="2"/></svg>', encoding="utf-8")
    (DOCS / "site.webmanifest").write_text(json.dumps({"name": "Elementa Farms", "short_name": "Elementa", "start_url": "./",
                                                       "display": "standalone", "background_color": "#FFFCF7", "theme_color": "#FFFCF7",
                                                       "icons": [{"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"}]}), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    if not PREVIEW:
        (DOCS / "CNAME").write_text("elementafarms.com\n", encoding="utf-8")  # GitHub Pages custom domain
    ok = audit(written)
    print(f"built {len(written)} pages -> {DOCS}  ({'links OK' if ok else 'missing files above'})")


if __name__ == "__main__":
    main()
