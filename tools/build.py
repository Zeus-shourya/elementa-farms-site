"""Build the Elementa Farms site: src/ -> docs/  (images are made separately by tools/images.py)

  py -P tools/build.py

Pages live in src/pages/<slug>.html and start with a JSON comment:
  <!--page {"title": "...", "desc": "...", "nav": "stay", "og": "room-1"} -->
Tokens: {{root}} {{header}} {{footer}} {{quick}} {{year}} {{i:icon}} {{img:name}} {{img:name|eager}} {{src:name}}
"""
import datetime
import html as html_lib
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
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#FFFCF7">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_IN">
<meta property="og:site_name" content="Elementa Farms">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}img/{og}.jpg">
<meta property="og:image:alt" content="{ogalt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{site}img/{og}.jpg">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="manifest" href="{root}site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..700;1,6..96,400..700&family=Jost:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}css/site.css?v={ver}">
{extra_head}</head>
<body data-page="{slug}">
"""

TODAY = datetime.date.today().isoformat()
PLACE_ID = "ChIJb-w7JFqxDTkRboRWhQrH7JY"  # Google Maps place "Elementa farms"
MAPS = f"https://www.google.com/maps/search/?api=1&query=Elementa%20farms&query_place_id={PLACE_ID}"
BIZ = SITE_URL + "#business"
WEB = SITE_URL + "#website"
# The Dine In menu lives in the QR-ordering app; the build copies it here so the site still builds on its own.
MENU_SRC = ROOT.parent / "elementa-order" / "docs" / "data" / "menu.json"
MENU_CACHE = SRC / "data" / "menu.json"
GOOGLE_VERIFY = "google1cd4730f48108a61.html"
INDEXNOW_KEY = "38fb36e1b57c4951803dbc56b53bf1e8"  # OpenSEO project key; lets Bing & co. recrawl on demand (IndexNow)  # Search Console HTML-file verification (same Google account as the other sites)

AMENITIES = ["Swimming pool", "Rooftop 1 and Rooftop 2", "Hypnosis Club", "Banquet Hall 1", "Banquet Hall 2",
             "Lawn with lit fountains", "Private dining rooms (PDR 1, 2 and 3)", "Restaurant", "Reception and lounge", "24x7 shop"]
BUSINESS = {
    "@type": ["Resort", "EventVenue", "Restaurant"],
    "@id": BIZ,
    "name": "Elementa Farms",
    "description": ("Resort on Murthal Road, Sonipat with 12 Super Deluxe and Deluxe rooms, a Dine In restaurant with 360 veg and "
                    "non-veg dishes, three private dining rooms, the Hypnosis Club, a swimming pool, two rooftops, two banquet "
                    "halls and a lawn for weddings, receptions, birthdays and corporate events."),
    "url": SITE_URL,
    "telephone": "+91-9138740110",
    "email": "sales@elementafarms.com",
    "numberOfRooms": 12,  # client, 2026-12-11
    "logo": {"@type": "ImageObject", "url": SITE_URL + "img/elementa-logo.png", "width": 900, "height": 256},
    "image": [SITE_URL + f"img/{n}.jpg" for n in ("og", "hall", "room-1", "courtyard-top", "portico", "hall-top", "jacuzzi", "gate", "rooftop", "club", "lawn")],
    "address": {"@type": "PostalAddress", "streetAddress": "Murthal Road, opposite ASR CNG Filling Station, Rajiv Gandhi Colony",
                "addressLocality": "Sonipat", "addressRegion": "Haryana", "postalCode": "131001", "addressCountry": "IN"},
    # Coordinates of the Google Maps place itself (read off its Maps page 2026-12-08), not a guess
    "geo": {"@type": "GeoCoordinates", "latitude": 29.0142716, "longitude": 77.0484142},
    "hasMap": MAPS,
    "areaServed": [{"@type": "City", "name": "Sonipat"}, {"@type": "State", "name": "Haryana"}],
    "sameAs": ["https://www.instagram.com/elementafarms/"],
    "servesCuisine": ["North Indian", "Tandoor", "Chinese", "South Indian", "Pizza", "Desserts"],
    "acceptsReservations": True,
    "hasMenu": SITE_URL + "menu/",
    "currenciesAccepted": "INR",
    "priceRange": "₹₹₹",
    "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": a, "value": True} for a in AMENITIES],
    "contactPoint": [
        {"@type": "ContactPoint", "name": "Reception", "telephone": "+91-9138740110", "email": "sales@elementafarms.com",
         "contactType": "reservations", "description": "Rooms, Dine In tables and general enquiries (call and WhatsApp)"},
        {"@type": "ContactPoint", "name": "Banquets and events", "telephone": "+91-9138740108", "email": "sales@elementafarms.com",
         "contactType": "sales", "description": "Weddings, receptions, parties and corporate events (call and WhatsApp)"},
    ],
    "potentialAction": {"@type": "ReserveAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE_URL + "book/"}},
}
WEBSITE = {"@type": "WebSite", "@id": WEB, "url": SITE_URL, "name": "Elementa Farms", "inLanguage": "en-IN", "publisher": {"@id": BIZ}}

# Extra nodes for some pages (facts only: what the pages themselves say)
EXTRA = {
    "stay": [
        {"@type": "HotelRoom", "@id": SITE_URL + "stay/#super-deluxe", "name": "Super Deluxe Room",
         "description": "Our most spacious room, with its own jacuzzi: a double bed with a padded velvet headboard, soft cove lighting, a wall TV and work desk, and an attached bathroom with a rain shower. Made for couples, families and longer stays.",
         "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": "Jacuzzi", "value": True}],
         "image": SITE_URL + "img/room-1.jpg", "bed": {"@type": "BedDetails", "typeOfBed": "Double", "numberOfBeds": 1},
         "containedInPlace": {"@id": BIZ}},
        {"@type": "HotelRoom", "@id": SITE_URL + "stay/#deluxe", "name": "Deluxe Room",
         "description": "A calm, comfortable room with a double bed, warm cove lighting, a wall TV, mini fridge and electric kettle, and an attached bathroom. Made for a quiet weekend away from the everyday.",
         "image": SITE_URL + "img/room-tv.jpg", "containedInPlace": {"@id": BIZ}},
    ],
    "celebrations": [
        {"@type": "EventVenue", "@id": SITE_URL + "celebrations/#hall-1", "name": "Banquet Hall 1 (Gold), Elementa Farms",
         "description": "Ornate walls, sweeping drapes and crystal chandeliers: a grand, gold-toned hall for weddings, receptions and big family occasions.",
         "image": SITE_URL + "img/hall.jpg", "telephone": "+91-9138740108", "containedInPlace": {"@id": BIZ}},
        {"@type": "EventVenue", "@id": SITE_URL + "celebrations/#hall-2", "name": "Banquet Hall 2 (Ivory), Elementa Farms",
         "description": "Soaring ivory drapes and soft light for receptions, engagements, birthdays and corporate evenings.",
         "image": SITE_URL + "img/hall-upper.jpg", "telephone": "+91-9138740108", "containedInPlace": {"@id": BIZ}},
        {"@type": "EventVenue", "@id": SITE_URL + "celebrations/#lawn", "name": "Lawn, Elementa Farms",
         "description": "Lit fountains and garden paths for mehndi, sangeet, cocktail evenings and parties.",
         "image": SITE_URL + "img/lawn.jpg", "telephone": "+91-9138740108", "containedInPlace": {"@id": BIZ}},
    ],
}

# Client facts (fix 3 of the 2026-12-08 AI-visibility audit). Fill a value only once the client confirms it, then
# rebuild: it shows in the FAQ answers ({{facts:...}} tokens), the JSON-LD and llms.txt. None = "shared on enquiry".
FACTS = {
    "hall1": None,       # (seated, floating) guests, e.g. (250, 400)
    "hall2": None,       # (seated, floating)
    "lawn": None,        # guests
    "plate": None,       # (veg_from, nonveg_from) rupees per plate
    "rooms": (5499, 3999),  # (super_deluxe_from, deluxe_from) rupees per night; Super Deluxe 5,499 (user, 2026-12-20)
    "stay_times": None,  # ("12:00", "11:00") check-in, check-out
    "restaurant": None,  # ("12:00", "23:30") opens, closes, every day
    "club": None,        # ("20:00", "01:00")
    "pool": None,        # ("07:00", "19:00")
}
ASK = "Call or WhatsApp Reception on +91 91387 40110"
ASK_BANQUET = "call or WhatsApp our banquet team on +91 91387 40108"


def rupees(n):
    return f"₹{n:,}"


def t12(hm):
    h, m = map(int, hm.split(":"))
    return f"{(h % 12) or 12}{f':{m:02d}' if m else ''} {'am' if h < 12 else 'pm'}"


def hours_text():
    f, bits = FACTS, []
    for k, name in (("restaurant", "the restaurant"), ("club", "the Hypnosis Club"), ("pool", "the pool")):
        if f[k]:
            bits.append(f"{name} is open {t12(f[k][0])} to {t12(f[k][1])}")
    if not bits:
        return ""
    s = (", ".join(bits[:-1]) + " and " + bits[-1]) if len(bits) > 1 else bits[0]
    return s[0].upper() + s[1:] + ", every day."


def fact_text(key):
    """Answer text from FACTS, falling back to the 'shared on enquiry' wording while a fact is missing."""
    f = FACTS
    if key == "banquet":
        bits = [f"{n} seats {f[k][0]:,} guests ({f[k][1]:,} floating)" for k, n in (("hall1", "Banquet Hall 1"), ("hall2", "Banquet Hall 2")) if f[k]]
        if f["lawn"]:
            bits.append(f"the lawn takes up to {f['lawn']:,} guests")
        if f["plate"]:
            bits.append(f"veg packages start at {rupees(f['plate'][0])} and non-veg at {rupees(f['plate'][1])} a plate")
        if not bits:
            return ("Capacities and packages depend on the hall, date and occasion, so we share them when you enquire. "
                    f"Tell us your date, occasion and guest count: {ASK_BANQUET}.")
        s = "; ".join(bits)
        return s[0].upper() + s[1:] + f". Final packages depend on your date, menu and guest count: {ASK_BANQUET}."
    if key == "rooms":
        bits = []
        if f["rooms"]:
            bits.append(f"Super Deluxe rooms, which have their own jacuzzi, start at {rupees(f['rooms'][0])} and Deluxe rooms at {rupees(f['rooms'][1])} a night.")
        if f["stay_times"]:
            bits.append(f"Check-in is from {t12(f['stay_times'][0])} and check-out by {t12(f['stay_times'][1])}.")
        if not bits:
            return f"Tariffs and the full list of in-room facilities are shared when you enquire. {ASK} with your dates and we'll confirm availability."
        return " ".join(bits) + f" {ASK} with your dates to check availability."
    if key == "prices":
        known = [fact_text("banquet") if any(f[k] for k in ("hall1", "hall2", "lawn", "plate")) else "",
                 fact_text("rooms") if f["rooms"] else ""]
        known = [k.split(" Final packages")[0].split(f" {ASK}")[0] for k in known if k]
        if not known:
            return f"Room tariffs, banquet packages, capacities and timings are shared when you enquire, so we can match them to your dates and guest count. {ASK} (banquets and events: +91 91387 40108)."
        return " ".join(known) + f" {ASK} for anything else."
    if key == "club":
        when = f"It's open {t12(f['club'][0])} to {t12(f['club'][1])}." if f["club"] else "Timings are shared on enquiry."
        return f"Our club at Elementa Farms for music, lights and late nights with friends, and for after-parties when you celebrate with us. {when}"
    if key == "hours-qa":  # a whole FAQ entry, only once timings are known
        h = hours_text()
        return f'<details class="qa"><summary>What are your timings?</summary><div class="a"><p>{h}</p></div></details>' if h else ""
    raise SystemExit(f"unknown facts token {key}")


def apply_facts():
    """Put confirmed facts into the JSON-LD nodes."""
    f = FACTS
    for i, k in enumerate(("hall1", "hall2")):
        if f[k]:
            EXTRA["celebrations"][i]["maximumAttendeeCapacity"] = f[k][1]
    if f["lawn"]:
        EXTRA["celebrations"][2]["maximumAttendeeCapacity"] = f["lawn"]
    if f["rooms"]:
        for i, price in enumerate(f["rooms"]):
            room = EXTRA["stay"][i]
            EXTRA["stay"].append({"@type": "Offer", "itemOffered": {"@id": room["@id"]}, "price": str(price), "priceCurrency": "INR",
                                  "description": f"{room['name']}, starting price per night"})
    if f["stay_times"]:
        BUSINESS["checkinTime"], BUSINESS["checkoutTime"] = f["stay_times"]


def llms_facts():
    f, out = FACTS, []
    if any(f[k] for k in ("hall1", "hall2", "lawn", "plate")):
        out.append("Banquets: " + fact_text("banquet").split(" Final packages")[0])
    if f["rooms"] or f["stay_times"]:
        out.append("Rooms: " + fact_text("rooms").split(f" {ASK}")[0])
    if hours_text():
        out.append("Timings: " + hours_text())
    missing = [name for keys, name in ((("hall1", "hall2", "lawn", "plate"), "banquet capacities and packages"),
                                       (("rooms", "stay_times"), "room details"),
                                       (("restaurant", "club", "pool"), "timings")) if not all(f[k] for k in keys)]
    if missing:
        out.append(f"Anything not listed here ({', '.join(missing)}) is shared on enquiry.")
    out.append("Banquet bookings are open for December, January and February.")
    return "\n".join(f"- {o}" for o in out)


apply_facts()

LLMS = f"""# Elementa Farms

> Resort, restaurant and banquet venue on Murthal Road, Sonipat, Haryana. 12 rooms (Super Deluxe and Deluxe), a Dine In
> restaurant with 360 veg and non-veg dishes, three private dining rooms, the Hypnosis Club, a swimming pool, two
> rooftops, two banquet halls and a lawn for weddings and events.

Despite the name, Elementa Farms is a hospitality venue (rooms, restaurant, events), not an agricultural farm or a
farm-produce business.

- Address: Murthal Road, opposite ASR CNG Filling Station, Rajiv Gandhi Colony, Sonipat, Haryana 131001, India
- Reception, for rooms, Dine In tables and general enquiries (call and WhatsApp): +91 91387 40110
- Banquets and events, for weddings, receptions, parties and corporate events (call and WhatsApp): +91 91387 40108
- Email: sales@elementafarms.com
- Instagram: https://www.instagram.com/elementafarms/
- Google Maps: {MAPS}
{llms_facts()}

## Pages

- [Rooms & Stay]({SITE_URL}stay/): Super Deluxe Room and Deluxe Room
- [Dining & Club]({SITE_URL}dining/): Dine In restaurant, open-air terrace, private dining rooms, Hypnosis Club
- [Menu with prices]({SITE_URL}menu/): all 360 dishes, prices in INR before 5% GST
- [Banquets, weddings & events]({SITE_URL}celebrations/): Banquet Hall 1 (gold), Banquet Hall 2 (ivory), lawn, rooftops
- [Experiences & facilities]({SITE_URL}experiences/): pool, rooftops, club, reception lounge, 24x7 shop
- [Gallery]({SITE_URL}gallery/)
- [About]({SITE_URL}about/)
- [Contact & directions]({SITE_URL}contact/)
- [Book online]({SITE_URL}book/): rooms, tables and celebrations, confirmed on WhatsApp
"""


def plain(fragment):
    """Visible text of an HTML fragment (for FAQ schema, which must mirror the page)."""
    return re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def load_menu():
    if MENU_SRC.exists():
        MENU_CACHE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(MENU_SRC, MENU_CACHE)
    return json.loads(MENU_CACHE.read_text(encoding="utf-8"))


def menu_parts(menu):
    """Crawlable HTML for /menu/ (category nav + sections) and the schema.org Menu node, from the ordering app's data."""
    e = html_lib.escape
    cats = [c for c in menu["categories"] if any(i["cat"] == c["id"] for i in menu["items"])]
    nav = "".join(f'<a href="#{c["id"]}">{e(c["name"])}</a>' for c in cats)
    secs, schema = [], []
    for c in cats:
        items = [i for i in menu["items"] if i["cat"] == c["id"]]
        lis, mi = [], []
        for i in items:
            veg = '<i class="vg" title="Veg"></i><span class="sr">Veg</span>' if i["veg"] else '<i class="vg nv" title="Non-veg"></i><span class="sr">Non-veg</span>'
            price = "MRP" if i.get("mrp") else rupees(i["price"])
            tags = "".join(f' <em class="mtag">{e(t)}</em>' for t in i.get("tags", []))
            desc = f'<span class="d">{e(i["desc"])}</span>' if i["desc"] else ""
            lis.append(f'<li>{veg}<b>{e(i["name"])}{tags}</b><span class="p">{price}</span>{desc}</li>')
            node = {"@type": "MenuItem", "name": i["name"]}
            if i["desc"]:
                node["description"] = i["desc"]
            if i["veg"]:
                node["suitableForDiet"] = "https://schema.org/VegetarianDiet"
            if not i.get("mrp"):
                node["offers"] = {"@type": "Offer", "price": str(i["price"]), "priceCurrency": "INR"}
            mi.append(node)
        secs.append(f'<section class="mcat" id="{c["id"]}"><h2>{e(c["name"])} <small>{len(items)} dishes</small></h2>'
                    f'<ul class="mlist">{"".join(lis)}</ul></section>')
        schema.append({"@type": "MenuSection", "name": c["name"], "hasMenuItem": mi})
    node = {"@type": "Menu", "@id": SITE_URL + "menu/#menu", "name": "Elementa Farms Dine In menu", "url": SITE_URL + "menu/",
            "inLanguage": "en-IN", "hasMenuSection": schema}
    return nav, "\n".join(secs), node, len(menu["items"])


def graph(slug, meta, url, html):
    """JSON-LD @graph: the business + website on every page, plus page, breadcrumb, FAQ and page-specific nodes."""
    page = {"@type": meta.get("type", "WebPage"), "@id": url + "#webpage", "url": url, "name": meta["title"],
            "description": meta["desc"], "inLanguage": "en-IN", "isPartOf": {"@id": WEB}, "about": {"@id": BIZ},
            "primaryImageOfPage": {"@type": "ImageObject", "url": f"{SITE_URL}img/{meta.get('og', 'og')}.jpg"},
            "dateModified": TODAY}
    nodes = [BUSINESS, WEBSITE, page]
    if slug != "index":
        crumb = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": meta.get("crumb", meta["title"]), "item": url}]}
        page["breadcrumb"] = {"@id": crumb["@id"]}
        nodes.append(crumb)
    qa = re.findall(r'<details class="qa"[^>]*>\s*<summary>(.*?)</summary>\s*<div class="a">(.*?)</div>\s*</details>', html, re.S)
    if qa:
        nodes.append({"@type": "FAQPage", "@id": url + "#faq", "isPartOf": {"@id": url + "#webpage"}, "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in qa]})
    nodes += EXTRA.get(slug, [])
    return {"@context": "https://schema.org", "@graph": nodes}


def icon(name):
    return f'<svg class="i" aria-hidden="true"><use href="#i-{name}"/></svg>'


def img(name, root, eager=False, sizes="(max-width: 900px) 100vw, 50vw"):
    if name not in PHOTOS:
        raise SystemExit(f"unknown image {name}")
    alt = PHOTOS[name][2]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img src="{root}img/{name}-m.jpg" srcset="{root}img/{name}-m.jpg 760w, {root}img/{name}.jpg 1600w" '
            f'sizes="{sizes}" alt="{alt}" {load}>')


def render(slug, text, partials, ver, menu):
    m = re.match(r"\s*<!--page\s+(\{.*?\})\s*-->", text, re.S)
    if not m:
        raise SystemExit(f"{slug}: missing <!--page {{...}} --> header")
    meta = json.loads(m.group(1))
    body = text[m.end():]
    depth = 0 if slug == "index" else 1
    root = "../" * depth
    url = SITE_URL + ("" if slug == "index" else f"{slug}/")
    indexable = not PREVIEW and slug != "404"
    robots = "index, follow, max-image-preview:large" if indexable else "noindex, follow"
    extra = "<!--JSONLD-->\n" if indexable else ""
    og = meta.get("og", "og")
    ogalt = meta.get("ogalt") or (PHOTOS[og][2] if og in PHOTOS else "Elementa Farms, Murthal Road, Sonipat")
    head = HEAD.format(title=meta["title"], desc=meta["desc"], url=url, site=SITE_URL, og=og, ogalt=ogalt, robots=robots,
                       root=root, ver=ver, extra_head=extra, slug=slug)
    if "{{menu" in body:
        nav, secs, _, count = menu
        body = body.replace("{{menu-nav}}", nav).replace("{{menu}}", secs).replace("{{menu-count}}", str(count))
    scripts = f'<script src="{root}js/site.js?v={ver}"></script>\n'
    if meta.get("booking"):
        scripts += f'<script src="{root}js/booking.js?v={ver}"></script>\n'
    html = head + partials["icons"] + partials["header"] + "<main id=\"main\">" + body + "</main>\n" + partials["footer"] + scripts + "</body>\n</html>\n"
    html = html.replace("{{quick}}", partials["quick"])
    html = re.sub(r"\{\{img:([a-z0-9-]+)(\|eager)?\}\}", lambda mm: img(mm.group(1), "{{root}}", bool(mm.group(2))), html)
    html = re.sub(r"\{\{src:([a-z0-9-]+)(-m)?\}\}", lambda mm: f"{{{{root}}}}img/{mm.group(1)}{mm.group(2) or ''}.jpg", html)
    html = re.sub(r"\{\{i:([a-z]+)\}\}", lambda mm: icon(mm.group(1)), html)
    html = re.sub(r"\{\{facts:([a-z-]+)\}\}", lambda mm: fact_text(mm.group(1)), html)
    html = html.replace("{{root}}", root).replace("{{year}}", str(datetime.date.today().year)).replace("{{maps}}", MAPS.replace("&", "&amp;"))
    nav = meta.get("nav", slug)
    html = html.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"')
    left = re.findall(r"\{\{[^}]+\}\}", html)
    if left:
        raise SystemExit(f"{slug}: unfilled tokens {sorted(set(left))}")
    if indexable:
        data = graph(slug, meta, url, html)
        if slug == "menu":
            data["@graph"].append(menu[2])
        ld = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        html = html.replace("<!--JSONLD-->", f'<script type="application/ld+json">{ld}</script>', 1)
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
    menu = menu_parts(load_menu())
    for page in sorted((SRC / "pages").glob("*.html")):
        slug = page.stem
        html, url = render(slug, page.read_text(encoding="utf-8"), partials, ver, menu)
        out = DOCS / ("index.html" if slug in ("index",) else ("404.html" if slug == "404" else f"{slug}/index.html"))
        out.parent.mkdir(parents=True, exist_ok=True)
        if slug == "404":
            html = html.replace('href="../', f'href="{BASE}').replace('src="../', f'src="{BASE}').replace('srcset="../', f'srcset="{BASE}')
            html = html.replace(', ../img/', f', {BASE}img/')
        out.write_text(html, encoding="utf-8")
        written.append(out)
        if slug != "404":
            urls.append(url)
    urls.sort(key=lambda u: (u != SITE_URL, u))
    (DOCS / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)
                                      + "</urlset>\n", encoding="utf-8")
    (DOCS / GOOGLE_VERIFY).write_text(f"google-site-verification: {GOOGLE_VERIFY}", encoding="utf-8")
    (DOCS / "llms.txt").write_text(LLMS, encoding="utf-8")
    (DOCS / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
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
