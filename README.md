# Elementa Farms – website (by Navera Marketing)

New site for Elementa Farms, Murthal Road, Sonipat (Super Deluxe & Deluxe rooms, Dine In restaurant, Hypnosis Club, banquets).
Replaces/extends the content of https://elementafarms.com/ with a brighter design, motion and an online booking system.

## Preview
Live: https://elementafarms.com/ (www redirects here; repo Zeus-shourya/elementa-farms-site, Pages from main:/docs, custom domain via docs/CNAME, launched 2026-12-07). PREVIEW = False and BASE = "/" in tools/build.py; the build writes docs/CNAME. To go back to a sub-folder preview set PREVIEW = True and BASE = "/elementa-farms-site/". Update = edit src/ -> `py -P tools/build.py` -> commit -> push.

## Pages (docs/ = the built site)
Home · Stay (Super Deluxe Room, Deluxe Room) · Dining (restaurant, Dine In menu, PDR 1–3, Hypnosis Club) · Celebrations (Hall 1, Hall 2, lawn, rooftops,
occasions, planning steps) · Experiences (11 spaces) · Gallery (filters, lightbox, reels) · About · Contact (enquiry
form) · Book (booking wizard) · 404.

## Booking system (js/booking.js)
Stay / Dine In / Celebrate → calendar (range for stays, single date otherwise), time slots (club has late
slots), guests, details with validation → review ticket with a request ID → "Send on WhatsApp" (pre-filled message to
+91 91387 40110; celebrations go to the banquet number +91 91387 40108) or email (sales@elementafarms.com). No backend: the team confirms on WhatsApp. Links can prefill it:
`book/?type=stay|dine|celebrate&venue=superdeluxe|deluxe|restaurant|pdr|club|hall1|hall2|lawn|rooftop&date=YYYY-MM-DD&guests=N`.
Old links still work: `type=cafe` / `venue=cafe` open Dine In (restaurant), `venue=suite|sage` map to Super Deluxe / Deluxe.
The quick booking bar on Home/Stay builds these links.

## Build & preview
```
py -P tools/images.py   # photos -> docs/img (2 sizes) + reel clips -> docs/video + og.jpg
py -P tools/build.py    # src/ -> docs/ (partials, icons, tokens, sitemap, link audit)
```
Preview: launch.json entry `elementa-farms-site` (serve.ps1, port 4481).
Source: `src/pages/*.html` (JSON header comment = title/description/nav/og), `src/partials/` (header, footer, quick
booking bar, icon sprite), `src/css/site.css`, `src/js/site.js` (motion), `src/js/booking.js`.
Tokens: `{{root}} {{i:icon}} {{img:name}} {{src:name}} {{quick}} {{year}}`; image names/alt text live in tools/images.py.

## Photos
- `src-photos/site/` – from the current elementafarms.com (property renders; "DA Designs" watermark cropped off)
- `src-photos/insta/` + `../elementa-farms-proposal/insta/` – Instagram posts and sharpest reel frames
- Their site's dining/lawn/resort images were stock "illustrative" pictures, so they are NOT used.
- No real photos yet of the pool, rooftops, Hypnosis Club, PDRs or kitchen: those spaces use illustrated cards
  until photos arrive (add them to images.py and swap the cards).

## Client changes (Dec 2026)
Rooms are Super Deluxe Room and Deluxe Room; no café anywhere on the site (the two Instagram posts that said
"Café" were replaced by reel covers); Dine In describes the whole Dining In menu (360 dishes, same menu as the QR
ordering app); bookings by call or WhatsApp: Reception +91 91387 40110 (rooms, Dine In, general) and Banquets +91 91387 40108
(weddings and events; the booking wizard and contact form send celebrations there). Both shown on the booking page, footer, contact.

## Still needed from the client
Room tariffs/amenities, timings, hall capacities, real photos of pool/rooftops/club/PDRs,
final opening date. Their Google Maps listing ("Elementa farms", Murthal Rd, opposite CNG pump) has no phone
or website yet.

## Motion notes
Reveals use IntersectionObserver. "clip" reveals are triggered by their PARENT (Chrome never reports an element
fully hidden by its own clip-path as intersecting). Parallax images are centred with ±7% slack. Everything is
disabled under prefers-reduced-motion (the Claude browser pane has reduced motion ON, so test motion in Chrome).
