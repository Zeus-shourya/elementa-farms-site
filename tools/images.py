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
LISTING = ROOT / "src-photos" / "listing"  # client's camera photos + video stills, 2026-12-18 (from D:\elementa farms photos for listing)
LISTING_VIDEOS = Path(r"D:\elementa farms photos for listing")  # the client's 4K clips (not copied: 6.8 GB)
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
    # client's camera photos and video stills for the listings (2026-12-18); every older non-room photo was removed that day
    "portico": (LISTING / "IMG_2655.JPG", None, "The grand arched portico of the banquet block at Elementa Farms, Sonipat"),
    "portico-view": (LISTING / "IMG_2656.JPG", None, "Looking through the arched portico to the rooftop block"),
    "portico-lounge": (LISTING / "IMG_2657.JPG", None, "Lounge seating under the arched portico"),
    "arch-windows": (LISTING / "IMG_2717.JPG", None, "Tall arched windows under a wooden ceiling"),
    "hall": (LISTING / "IMG_2662.JPG", None, "Banquet hall with crystal chandeliers and tall drapes at Elementa Farms, Sonipat"),
    "hall-2": (LISTING / "IMG_2661.JPG", None, "Banquet hall seating under crystal chandeliers"),
    "hall-top": (LISTING / "frame-hall-top.jpg", None, "The banquet hall from the balcony, under a crystal chandelier"),
    "hall-upper": (LISTING / "frame-hall-upper.jpg", None, "Banquet hall with an arched window, chandeliers and lounge seating"),
    "chandelier": (LISTING / "frame-chandelier.jpg", None, "Crystal chandelier over the banquet hall balcony"),
    "buffet": (LISTING / "IMG_2678.JPG", None, "Gold chafing dishes along the buffet counter"),
    "buffet-2": (LISTING / "IMG_2676.JPG", None, "The buffet counter in the banquet hall"),
    "lawn": (LISTING / "IMG_2651.JPG", None, "The lawn and its open pavilion at Elementa Farms"),
    "lawn-2": (LISTING / "IMG_2648.JPG", None, "Lawn with lamp posts and the open pavilion"),
    "club": (LISTING / "IMG_2694.JPG", None, "Welcome wall of the Hypnosis Club with a leopard mural"),
    "rooftop": (LISTING / "IMG_2709.JPG", None, "Rooftop seating with wicker chairs under an open pergola"),
    "rooftop-2": (LISTING / "frame-rooftop.jpg", None, "Rooftop seating with a view of the fields"),
    "courtyard-top": (LISTING / "IMG_2713.JPG", None, "The landscaped courtyard from above, with red umbrellas and seating"),
    "courtyard-wide": (LISTING / "IMG_2733.JPG", None, "Courtyard seating in front of the arched facade"),
    "courtyard-dining": (LISTING / "IMG_2719.JPG", None, "Open-air tables among the courtyard gardens"),
    "courtyard-seat": (LISTING / "IMG_2728.JPG", None, "Wicker chairs in the courtyard below the arched facade"),
    "garden-walk": (LISTING / "IMG_2756.JPG", None, "Garden walk between the buildings"),
    "garden-path": (LISTING / "IMG_2758.JPG", None, "Paved garden path with a painted mural"),
    "sign": (LISTING / "IMG_2750.JPG", None, "The Elementa Farms sign at the entrance"),
    "gate": (LISTING / "IMG_2752.JPG", (0, 900, 4000, 3900), "The Elementa Farms entrance gate on Murthal Road, Sonipat"),
    # real photos from the client (2026-12-11); room type not confirmed, so captions stay generic
    "room-1": (CLIENT / "room-bed-wide.jpg", None, "Guest room with a double bed and a glass balcony door at Elementa Farms, Sonipat"),
    "room-2": (CLIENT / "room-bed-angle.jpg", None, "Guest room with a velvet headboard and floral cushions"),
    "room-3": (CLIENT / "room-bed-portrait.jpg", None, "Guest room with cove lighting and a ceiling fan"),
    "room-tv": (CLIENT / "room-tv-desk.jpg", None, "Guest room with a wall TV, work desk, mini fridge and kettle"),
    "bath-shower": (CLIENT / "bath-shower.jpg", None, "Attached bathroom with a rain shower and a vessel basin"),
    "bath-vanity": (CLIENT / "bath-vanity-b.jpg", None, "Attached bathroom with a wooden vanity and a patterned tile wall"),
    "jacuzzi": (CLIENT / "super-deluxe-jacuzzi.jpg", None, "Jacuzzi in the Super Deluxe Room at Elementa Farms, Sonipat"),  # client, 2026-12-14
}

REELS = {  # name: (clip in LISTING_VIDEOS, start s, length s); client's clips, 2026-12-18
    "reel-gate": ("MVI_2748.MP4", 0.0, 10.0),
    "reel-hall": ("MVI_2685.MP4", 0.5, 14.0),
    "reel-courtyard": ("MVI_2716.MP4", 0.0, 13.5),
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
        tall = im.height > im.width * 1.2
        big = save(im, OUT / f"{name}.jpg", 1100 if tall else 1600)
        save(im, OUT / f"{name}-m.jpg", 600 if tall else 760, quality=80)
        print(f"{name:16s} {big}")
    # logo: their official PNG
    logo = Image.open(SITE / "elementa-logo-CyfNdzVW.png").convert("RGBA")
    logo.save(OUT / "elementa-logo.png", optimize=True)
    print("logo", logo.size)


def og_image():
    base = Image.open(OUT / "hall.jpg").convert("RGB")  # client photo, 2026-12-18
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
        subprocess.run([ff, "-v", "error", "-y", "-ss", str(ss), "-t", str(t), "-i", str(LISTING_VIDEOS / f),
                        "-vf", "scale=720:-2,fps=25", "-an", "-c:v", "libx264", "-profile:v", "main", "-preset", "slow",
                        "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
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
