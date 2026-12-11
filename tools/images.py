"""Build docs/img (photos, 2 sizes) and docs/video (short muted H.264 loops) from the source material.

Sources
  src-photos/site/   images from the current elementafarms.com (property renders + logo)
  src-photos/insta/  new Instagram post(s) downloaded for this site
  ../elementa-farms-proposal/insta/  Instagram posts, reel stills (frames_hq = sharpest frame) and reels
Run: py -P tools/images.py
"""
from pathlib import Path
import subprocess

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "src-photos" / "site"
NEW = ROOT / "src-photos" / "insta"
CLIENT = ROOT / "src-photos" / "client"   # real photos the client sent on 2026-12-11 (WhatsApp size)
PROP = ROOT.parent / "elementa-farms-proposal" / "insta"
HQ = PROP / "frames_hq"
FR = PROP / "frames"
OUT = ROOT / "docs" / "img"
VID = ROOT / "docs" / "video"


def hq(still):
    p = HQ / f"{still}.png"
    return p if p.exists() else FR / f"{still}.jpg"


# name: (source, crop box or None, alt text)
PHOTOS = {
    # property renders from elementafarms.com
    "reception": (SITE / "reception-desk-DU21ruVL.jpg", (0, 58, 1280, 800), "Reception and welcome lounge at Elementa Farms, Sonipat"),
    "reception-lounge": (SITE / "reception-lounge-D-mfmyXp.jpg", (0, 58, 1280, 800), "Reception lounge with curved sofa and greenery"),
    "staircase": (SITE / "reception-staircase-pgNAMn2z.jpg", (0, 50, 1280, 657), "Reception staircase and lounge"),
    "lounge": (SITE / "lounge-green-sofa-DOSdXdXu.jpg", None, "Lounge with curved sage sofa"),
    "lounge-aerial": (SITE / "lounge-aerial-BOmK_Fnb.jpg", None, "The lounge seen from above"),
    "suite": (SITE / "bedroom-suite-Drho_FUV.jpg", None, "Super Deluxe Room at Elementa Farms, Sonipat"),
    "sage-room": (SITE / "bedroom-sage-ya4LvVNI.jpg", None, "Deluxe Room at Elementa Farms, Sonipat"),
    "hall-gold": (SITE / "banquet-hall-gold-BXw4H0il.jpg", None, "Banquet Hall 1, gold setting, for weddings at Elementa Farms, Sonipat"),
    "hall-ivory": (SITE / "banquet-hall-white-D987HE0L.jpg", None, "Banquet Hall 2, ivory setting, for receptions and parties at Elementa Farms"),
    # Instagram photos and reel stills
    "night-terrace": (NEW / "p_openskies.webp", (0, 660, 1440, 1215), "Open-air dining terrace and arched facade of Elementa Farms at night"),
    "terrace": (hq("r2_reception_03"), (0, 1040, 1080, 1920), "Evening dining on the terrace"),
    "fountain": (hq("r4_tunnel_06"), (0, 640, 1080, 1920), "Lit fountains on the lawn at night, Elementa Farms"),
    "garden": (FR / "r4_tunnel_07.jpg", (0, 900, 1080, 1920), "Garden path at night"),
    "entrance": (FR / "r4_tunnel_01.jpg", (0, 560, 1080, 1920), "The illuminated entrance drive"),
    "chandelier-hall": (hq("r6_banquet_02"), (0, 150, 1080, 1750), "Banquet hall with crystal chandelier at Elementa Farms"),
    "food": (hq("r6_banquet_05"), (0, 420, 1080, 1500), "Fresh platters at the buffet"),
    "dessert": (hq("r6_banquet_03"), (0, 520, 1080, 1560), "Dessert served in a gold stand"),
    "event": (hq("r6_banquet_07"), (0, 380, 1080, 1640), "Guests celebrating in the banquet hall"),
    "telephone": (hq("r9_phone_01"), (0, 700, 1080, 1920), "Vintage telephone at the reception"),
    # real photos from the client (2026-12-11); room type not confirmed, so captions stay generic
    "room-1": (CLIENT / "room-bed-wide.jpg", None, "Guest room with a double bed and a glass balcony door at Elementa Farms, Sonipat"),
    "room-2": (CLIENT / "room-bed-angle.jpg", None, "Guest room with a velvet headboard and floral cushions"),
    "room-3": (CLIENT / "room-bed-portrait.jpg", None, "Guest room with cove lighting and a ceiling fan"),
    "room-tv": (CLIENT / "room-tv-desk.jpg", None, "Guest room with a wall TV, work desk, mini fridge and kettle"),
    "bath-shower": (CLIENT / "bath-shower.jpg", None, "Attached bathroom with a rain shower and a vessel basin"),
    "bath-vanity": (CLIENT / "bath-vanity-b.jpg", None, "Attached bathroom with a wooden vanity and a patterned tile wall"),
    "courtyard": (CLIENT / "courtyard-day.jpg", None, "Garden courtyard between the room blocks at Elementa Farms"),
    "garden-lamp": (CLIENT / "garden-lamp-path.jpg", None, "Lamp-lit garden path at night"),
    # Instagram posts (shown as posts, text included)
    "post-banquets": (PROP / "p1_banquets_hd.webp", None, "Instagram post: Banquets booking open for December, January, February"),
    "post-reception": (PROP / "r2.jpg", None, "Instagram reel: the reception at Elementa Farms"),
    "post-event": (PROP / "r6.jpg", None, "Instagram reel: a celebration in the banquet hall"),
}

REELS = {  # name: (reel file, start s, length s)
    "reel-entrance": ("r4_tunnel.mp4", 2.0, 14.0),
    "reel-banquet": ("r6_banquet.mp4", 2.0, 14.0),
    "reel-interiors": ("r2_reception.mp4", 0.0, 14.0),
}


def save(im, path, width, quality=82):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    return im.size


def photos(only=None):
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (src, box, _alt) in PHOTOS.items():
        if only and name not in only:
            continue
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        if box:
            im = im.crop(box)
        if "post-" not in name:
            im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=2))
        big = save(im, OUT / f"{name}.jpg", 1600)
        save(im, OUT / f"{name}-m.jpg", 760, quality=80)
        print(f"{name:16s} {big}")
    # logo: their official PNG
    logo = Image.open(SITE / "elementa-logo-CyfNdzVW.png").convert("RGBA")
    logo.save(OUT / "elementa-logo.png", optimize=True)
    print("logo", logo.size)


def og_image():
    base = Image.open(OUT / "hall-gold.jpg").convert("RGB")
    base = ImageOps.fit(base, (1200, 630), Image.LANCZOS, centering=(0.5, 0.45))
    veil = Image.new("RGB", base.size, (255, 252, 247))
    mask = Image.linear_gradient("L").rotate(90).resize(base.size)        # light on the left
    mask = mask.point(lambda v: max(0, int(250 - v * 1.35)))
    base.paste(veil, (0, 0), mask)
    logo = Image.open(OUT / "elementa-logo.png").convert("RGBA")
    logo = logo.resize((520, round(logo.height * 520 / logo.width)), Image.LANCZOS)
    base.paste(logo, (70, 230), logo)
    base.save(OUT / "og.jpg", quality=86)
    print("og.jpg")


def reels():
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    VID.mkdir(parents=True, exist_ok=True)
    for name, (f, ss, t) in REELS.items():
        out = VID / f"{name}.mp4"
        subprocess.run([ff, "-v", "error", "-y", "-ss", str(ss), "-t", str(t), "-i", str(PROP / "reels" / f),
                        "-vf", "scale=540:-2,fps=24", "-an", "-c:v", "libx264", "-profile:v", "main", "-preset", "slow",
                        "-crf", "29", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
        subprocess.run([ff, "-v", "error", "-y", "-ss", "1", "-i", str(out), "-frames:v", "1", "-q:v", "4",
                        str(VID / f"{name}.jpg")], check=True)
        print(f"{name}: {out.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:          # py -P tools/images.py room-1 room-2 ...  (just these photos)
        photos(set(sys.argv[1:]))
        raise SystemExit
    photos()
    og_image()
    reels()
