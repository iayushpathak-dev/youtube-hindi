# Mode Mittar: channel copy

## Channel About

Welcome to **Mode Mittar**! Yahan milo Bablu, Guddu aur Bholu se—teen pakke yaar, jinke seedhe-saadhe plans har baar comedy scene ban jaate hain. Dekho original Hindi/Hinglish animated comedy, dosti ki nok-jhok, ghar-college ki relatable bakchodi aur kabhi-kabhi surprise guest characters. Naye kisse ke liye subscribe kar lo—scene kab kharab ho jaaye, kisi ko nahi pata!

## Reusable video description

`[Yahan episode ka one-line hook ya setup likho.]`

Bablu, Guddu aur Bholu ke saath dekho ek aur original Hindi comedy scene. Mode Mittar par milti hai dosti, rozmarra ki bakchodi aur aise plans jo shuru toh seedhe hote hain… par khatam kabhi seedhe nahi!

Subscribe for more original Hindi/Hinglish comedy Shorts and videos.

#ModeMittar #HindiComedy #ComedyShorts

## Brand line

**Teen yaar. Roz naya scene.**

## Brand colors

- Midnight navy: `#0E1436`
- Warm orange: `#FF8B25`
- Bright teal: `#24C8C1`
- Warm white: `#FFF7E8`

## Visual style

The updated channel artwork uses polished stylized 3D CGI lighting and materials while keeping the original trio's outfits and color identities. The drawings remain deliberately animated rather than photorealistic.

## Upload-ready assets

| Asset | File | Size / format |
|---|---|---|
| Profile picture | [`profile-picture.png`](profile-picture.png) | 1024 × 1024 PNG |
| Channel banner | [`channel-banner.jpg`](channel-banner.jpg) | 2560 × 1440 JPEG |
| All-devices crop preview | [`previews/channel-banner-safe-area-preview.jpg`](previews/channel-banner-safe-area-preview.jpg) | Safe-area crop for review only |
| Video watermark | [`video-watermark.png`](video-watermark.png) | 150 × 150 transparent PNG |
| Horizontal logo | [`logo-lockup.png`](logo-lockup.png) | 1800 × 500 transparent PNG |
| Standalone logo mark | [`logo-icon.png`](logo-icon.png) | 900 × 900 transparent PNG |

The banner title and all three faces are placed inside YouTube's all-devices safe area; the wider background fills TV screens. YouTube currently recommends a 2560 × 1440 px banner, with a 1235 × 338 px safe area at the minimum 2048 × 1152 size. The watermark is 150 × 150 px and under 1 MB. See [YouTube's channel-branding guidelines](https://support.google.com/youtube/answer/10456525).

For direct upload, use the three files in [`upload/`](upload/). The safe-area preview is for checking the crop only; do not upload that narrow preview as a banner.

## Rebuilding the exports

The current source art is `logo-character-art-3d.png` and `banner-background-3d.png`; the earlier full banner composition remains `banner-art-3d.png`, and flat-art sources remain available as `logo-character-art.png` and `banner-art.png`. Run `python branding/build_assets.py` with Pillow installed to rebuild the upload-ready files. Keep the source character designs and generated art in this folder; do not overwrite the originals in `characters/`.
