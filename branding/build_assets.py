"""Build Mode Mittar's upload-ready brand assets from the generated art."""

from pathlib import Path
import shutil

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
UPLOAD = ROOT / "upload"
PREVIEWS = ROOT / "previews"
ART = ROOT / "logo-character-art-3d.png"
BANNER_ART = ROOT / "banner-background-3d.png"
FONT_BOLD = Path("C:/Windows/Fonts/bahnschrift.ttf")
FONT_IMPACT = Path("C:/Windows/Fonts/impact.ttf")
FONT_SANS = Path("C:/Windows/Fonts/arialbd.ttf")


def fit_rgba(source: Image.Image, size: int) -> Image.Image:
    source = source.convert("RGBA")
    source.thumbnail((size, size), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(source, ((size - source.width) // 2, (size - source.height) // 2))
    return canvas


def add_shadow_text(draw, xy, text, font, fill, stroke="#10162F", width=5):
    x, y = xy
    draw.text((x + 5, y + 6), text, font=font, fill=(0, 0, 0, 150), stroke_width=width + 2, stroke_fill=(0, 0, 0, 100))
    draw.text((x, y), text, font=font, fill=fill, stroke_width=width, stroke_fill=stroke)


def main() -> None:
    UPLOAD.mkdir(exist_ok=True)
    PREVIEWS.mkdir(exist_ok=True)
    logo_art = Image.open(ART).convert("RGBA")

    # Upload-ready square icon: keep the trio inside YouTube's circular crop.
    size = 1024
    avatar = Image.new("RGBA", (size, size), (14, 20, 54, 255))
    draw = ImageDraw.Draw(avatar)
    draw.ellipse((16, 16, 1008, 1008), outline="#24C8C1", width=18)
    draw.ellipse((47, 47, 977, 977), outline="#FF8B25", width=10)
    avatar.alpha_composite(fit_rgba(logo_art, 700), (162, 162))
    avatar.convert("RGB").save(ROOT / "profile-picture.png", quality=95, optimize=True)
    shutil.copy2(ROOT / "profile-picture.png", UPLOAD / "profile-picture.png")

    # Transparent icon and horizontal logo lockup for reuse outside YouTube.
    fit_rgba(logo_art, 900).save(ROOT / "logo-icon.png", optimize=True)
    lockup = Image.new("RGBA", (1800, 500), (0, 0, 0, 0))
    lockup.alpha_composite(fit_rgba(logo_art, 490), (8, 5))
    draw = ImageDraw.Draw(lockup)
    title_font = ImageFont.truetype(str(FONT_BOLD), 154)
    tag_font = ImageFont.truetype(str(FONT_SANS), 48)
    add_shadow_text(draw, (510, 92), "Mode Mittar", title_font, "#FFF7E8", width=5)
    draw.rounded_rectangle((520, 282, 1590, 297), radius=7, fill="#FF8B25")
    draw.text((522, 324), "TEEN YAAR  •  ROZ NAYA SCENE", font=tag_font, fill="#32D2C9")
    lockup.save(ROOT / "logo-lockup.png", optimize=True)

    # Upload-ready YouTube channel banner, with key text in the 1235 x 338 safe area.
    banner = ImageOps.fit(
        Image.open(BANNER_ART).convert("RGB"),
        (2560, 1440),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5),
    ).convert("RGBA")
    # Keep the trio inside YouTube's all-devices safe area while retaining a wide TV background.
    banner.alpha_composite(fit_rgba(logo_art, 700), (1320, 405))
    draw = ImageDraw.Draw(banner)
    big = ImageFont.truetype(str(FONT_IMPACT), 142)
    small = ImageFont.truetype(str(FONT_SANS), 43)
    add_shadow_text(draw, (530, 525), "MODE", big, "#FFF7E8", width=5)
    add_shadow_text(draw, (530, 674), "MITTAR", big, "#FF9A2E", width=5)
    draw.rounded_rectangle((535, 835, 1030, 847), radius=6, fill="#26D2C9")
    draw.text((535, 862), "TEEN YAAR  •  ROZ NAYA SCENE", font=small, fill="#FFFFFF", stroke_width=2, stroke_fill="#10162F")
    banner.convert("RGB").save(ROOT / "channel-banner.jpg", quality=92, optimize=True, progressive=True)
    shutil.copy2(ROOT / "channel-banner.jpg", UPLOAD / "channel-banner.jpg")
    safe_crop = banner.crop((508, 509, 2052, 931)).convert("RGB")
    safe_crop.save(PREVIEWS / "channel-banner-safe-area-preview.jpg", quality=93, optimize=True)

    # YouTube watermark: square transparent logo, at the minimum supported size.
    fit_rgba(logo_art, 150).save(ROOT / "video-watermark.png", optimize=True)
    shutil.copy2(ROOT / "video-watermark.png", UPLOAD / "video-watermark.png")


if __name__ == "__main__":
    main()
