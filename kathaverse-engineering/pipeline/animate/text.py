"""Captions and titles as transparent images (Pillow), with colour emoji."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

EMOJI = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2})"
    "|(?:[\U0001F000-\U0001FAFF☀-➿⬀-⯿⌀-⏿][️‍"
    "\U0001F3FB-\U0001F3FF⃣]*(?:‍[\U0001F000-\U0001FAFF☀-➿][️]?)*)"
    "|(?:[0-9#*]️?⃣)"
)
EMOJI_PX = 160
FALLBACK_FONTS = ["/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
QUIET_FONTS = ["/System/Library/Fonts/Supplemental/Avenir Next.ttc", "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"]
KEEP_CASE = {"I", "I'm", "I'll", "I've", "I'd"}
FALLBACK_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def runs(text: str) -> list[tuple[str, bool]]:
    """Split text into (piece, is_emoji) runs."""
    out, pos = [], 0
    for m in EMOJI.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False))
        out.append((m.group(0), True))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False))
    return out


def chunk_words(text: str, max_words: int = 8) -> list[str]:
    """Break a spoken line into subtitle-sized pieces, preferring sentence/comma breaks."""
    words, chunks, cur = text.split(), [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or (len(cur) >= 4 and w[-1] in ".,!?;:"):
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        if chunks and len(cur) <= 2:
            chunks[-1] += " " + " ".join(cur)
        else:
            chunks.append(" ".join(cur))
    return chunks


def chunk_quiet(text: str, max_words: int = 7) -> list[str]:
    """Cinematic captions: whole sentences when they are short, otherwise split at a comma or evenly."""
    out = []
    for sent in re.findall(r"[^.!?]+[.!?]*", text):
        words = sent.split()
        while len(words) > max_words:
            cut = next((i + 1 for i in range(max_words - 1, 1, -1) if words[i][-1] in ",;:"), None)
            cut = cut or min(max_words, -(-len(words) // -(-len(words) // max_words)))
            out.append(" ".join(words[:cut]))
            words = words[cut:]
        if words:
            out.append(" ".join(words))
    return out


class TextKit:
    def __init__(self, font_cfg: dict):
        self.cfg = font_cfg

    @lru_cache(maxsize=32)
    def _font(self, size: int, weight: str):
        if Path(self.cfg["path"]).exists():
            return ImageFont.truetype(self.cfg["path"], size, index=self.cfg.get(weight, 0))
        # Not on a Mac (e.g. a cloud render): use a free font that looks close to Avenir Next Heavy.
        for alt in FALLBACK_FONTS:
            if Path(alt).exists():
                return ImageFont.truetype(alt, size)
        raise OSError(f"font not found: {self.cfg['path']}")

    @lru_cache(maxsize=256)
    def _emoji(self, seq: str, height: int):
        try:
            path = self.cfg["emoji"] if Path(self.cfg["emoji"]).exists() else FALLBACK_EMOJI
            try:
                f = ImageFont.truetype(path, EMOJI_PX)
            except OSError:              # Noto Color Emoji is a bitmap font: only size 109 loads
                f = ImageFont.truetype(path, 109)
            im = Image.new("RGBA", (EMOJI_PX * 3, EMOJI_PX * 2), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, 0), seq, font=f, embedded_color=True)
            box = im.getbbox()
            if not box:
                return None
            im = im.crop(box)
            return im.resize((max(1, round(im.width * height / im.height)), height), Image.LANCZOS)
        except Exception:
            return None

    @lru_cache(maxsize=512)
    def line(self, text: str, size: int, color=(255, 255, 255, 255), weight: str = "heavy",
             stroke: int = 0, stroke_color=(0, 0, 0, 255)) -> Image.Image:
        font = self._font(size, weight)
        pieces = []
        for piece, is_emoji in runs(text):
            if is_emoji:
                em = self._emoji(piece, int(size * 1.05))
                if em is not None:
                    pieces.append(em)
                continue
            l, t, r, b = font.getbbox(piece, stroke_width=stroke)
            asc, desc = font.getmetrics()
            im = Image.new("RGBA", (max(1, r - l + 2 * stroke), asc + desc + 2 * stroke), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((stroke - l, stroke), piece, font=font, fill=color,
                                    stroke_width=stroke, stroke_fill=stroke_color)
            pieces.append(im)
        if not pieces:
            return Image.new("RGBA", (1, 1), (0, 0, 0, 0))
        h = max(p.height for p in pieces)
        out = Image.new("RGBA", (sum(p.width for p in pieces) + 6 * (len(pieces) - 1), h), (0, 0, 0, 0))
        x = 0
        for p in pieces:
            out.alpha_composite(p, (x, (h - p.height) // 2))
            x += p.width + 6
        return out

    def fit(self, text: str, size: int, max_w: int, **kw) -> Image.Image:
        im = self.line(text, size, **kw)
        while im.width > max_w and size > 20:
            size = int(size * 0.9)
            im = self.line(text, size, **kw)
        return im

    @lru_cache(maxsize=256)
    def quiet(self, text: str, size: int, max_w: int, names: frozenset = frozenset()) -> Image.Image:
        """Cinematic caption: small, white, lower case, no outline, a soft shadow."""
        path = next((p for p in QUIET_FONTS if Path(p).exists()), None)
        font = ImageFont.truetype(path, size) if path else self._font(size, "bold")
        out_words, start = [], True
        for w in text.split():
            bare = re.sub(r"[^A-Za-z]", "", re.sub(r"'s$", "", w))
            if start and w[:1].isupper() and w not in KEEP_CASE and bare not in names:
                w = w[0].lower() + w[1:]
            start = w[-1] in ".!?"
            out_words.append(re.sub(r"[.,;:!]+$", "", w))
        text = " ".join(out_words)
        rows, cur = [], ""
        for w in text.split():
            if cur and font.getlength(f"{cur} {w}") > max_w:
                rows.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        body = "\n".join(rows + [cur])
        d = ImageDraw.Draw(Image.new("L", (1, 1)))
        l, t, r, b = d.multiline_textbbox((0, 0), body, font=font, align="center", spacing=size // 4)
        pad = size // 2
        mask = Image.new("L", (int(r - l) + 2 * pad, int(b - t) + 2 * pad))
        ImageDraw.Draw(mask).multiline_text((pad - l, pad - t), body, font=font, fill=255, align="center", spacing=size // 4)
        out = Image.new("RGBA", mask.size, (4, 12, 16, 0))
        out.putalpha(mask.filter(ImageFilter.GaussianBlur(size / 7)).point(lambda v: min(255, int(v * 1.5))))
        white = Image.new("RGBA", mask.size, (255, 255, 255, 0))
        white.putalpha(mask)
        out.alpha_composite(white)
        return out

    @staticmethod
    def pill(im: Image.Image, pad_x=30, pad_y=14, fill=(20, 14, 50, 170)) -> Image.Image:
        out = Image.new("RGBA", (im.width + 2 * pad_x, im.height + 2 * pad_y), (0, 0, 0, 0))
        ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1],
                                              radius=out.height // 2, fill=fill)
        out.alpha_composite(im, (pad_x, pad_y))
        return out
