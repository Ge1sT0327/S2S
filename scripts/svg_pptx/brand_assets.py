"""Brand asset management — logos, backgrounds, icons, corporate identity."""
from __future__ import annotations
import base64
from pathlib import Path
from typing import Optional, Tuple
from scripts.svg_pptx.design_config import FONT_SIZES_PX, FONT_FAMILIES, content_area


class BrandProfile:
    """Complete brand identity for branded PPT generation."""

    def __init__(self, name: str = "generic", brand_dir: Path = None, **kwargs):
        self.name = name
        self.brand_dir = Path(brand_dir) if brand_dir else None
        self.logo_path = kwargs.get("logo_path", "")
        self.logo_width = int(kwargs.get("logo_width", 160))
        self.logo_height = int(kwargs.get("logo_height", 50))
        self.logo_position = kwargs.get("logo_position", "top-right")
        self._logo_b64: Optional[str] = None
        self.bg_image = kwargs.get("background_image", "")
        self.bg_color = kwargs.get("background_color", "")
        self.bg_opacity = float(kwargs.get("background_opacity", 0.08))
        self._bg_b64: Optional[str] = None
        self.watermark = kwargs.get("watermark_text", "")
        self.watermark_opacity = float(kwargs.get("watermark_opacity", 0.03))
        self.footer = kwargs.get("footer_text", "")
        self.footer_page_num = bool(kwargs.get("footer_show_page", True))
        self.title_font = kwargs.get("title_font", "")
        self.body_font = kwargs.get("body_font", "")
        self.primary = kwargs.get("primary_color", "")
        self.secondary = kwargs.get("secondary_color", "")
        self.accent = kwargs.get("accent_color", "")
        self.icon_dir = kwargs.get("icon_dir", "")
        if self.brand_dir and self.brand_dir.exists():
            self._discover()
        self._preload()

    def _discover(self):
        d = self.brand_dir
        for f in ("logo.png", "logo.jpg", "logo.svg", "logo.jpeg"):
            p = d / f
            if p.exists():
                self.logo_path = str(p)
                break
        for f in ("background.png", "background.jpg", "bg.png"):
            p = d / f
            if p.exists():
                self.bg_image = str(p)
                break
        icons = d / "icons"
        if icons.is_dir():
            self.icon_dir = str(icons)

    def _preload(self):
        if self.logo_path:
            self._logo_b64 = self._encode(Path(self.logo_path))
        if self.bg_image:
            self._bg_b64 = self._encode(Path(self.bg_image))

    @staticmethod
    def _encode(p: Path) -> Optional[str]:
        try:
            mime = {".png": "image/png", ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg", ".svg": "image/svg+xml",
                    ".gif": "image/gif"}.get(p.suffix.lower(), "image/png")
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
        except Exception:
            return None

    def svg_defs(self, w: int = 1280, h: int = 720) -> str:
        parts = ["<defs>"]
        if self._logo_b64:
            lx, ly = self._logo_coords(w, h)
            parts.append(f'  <g id="brand-logo"><image x="{lx}" y="{ly}" width="{self.logo_width}" height="{self.logo_height}" href="{self._logo_b64}" preserveAspectRatio="xMidYMid meet"/></g>')
        if self._bg_b64:
            parts.append(f'  <g id="brand-bg"><image x="0" y="0" width="{w}" height="{h}" href="{self._bg_b64}" opacity="{self.bg_opacity}" preserveAspectRatio="xMidYMid slice"/></g>')
        elif self.bg_color:
            parts.append(f'  <g id="brand-bg"><rect x="0" y="0" width="{w}" height="{h}" fill="{self.bg_color}" opacity="{self.bg_opacity}"/></g>')
        if self.watermark:
            parts.append(f'  <g id="brand-watermark"><text x="{w/2}" y="{h/2}" font-size="72" fill="#000" opacity="{self.watermark_opacity}" text-anchor="middle" dominant-baseline="central" font-family="{FONT_FAMILIES["sans"]}" transform="rotate(-15, {w/2}, {h/2})">{self.watermark}</text></g>')
        parts.append("</defs>")
        return "\n".join(parts) if len(parts) > 2 else ""

    def svg_background(self) -> str:
        parts = []
        if self._bg_b64 or self.bg_color:
            parts.append('<use href="#brand-bg"/>')
        if self.watermark:
            parts.append('<use href="#brand-watermark"/>')
        return "\n".join(parts)

    def svg_logo(self) -> str:
        return '<use href="#brand-logo"/>' if self._logo_b64 else ""

    def svg_footer(self, page: int = 0) -> str:
        ctx = content_area()
        y = 700
        parts = []
        text = self.footer or self.name
        parts.append(f'<text x="{ctx["left"]}" y="{y}" font-size="{FONT_SIZES_PX["caption"]}px" fill="#999" font-family="{FONT_FAMILIES["sans"]}">{text}</text>')
        if self.footer_page_num and page > 0:
            parts.append(f'<text x="{1280 - ctx["right"]}" y="{y}" font-size="{FONT_SIZES_PX["caption"]}px" fill="#999" text-anchor="end" font-family="{FONT_FAMILIES["sans"]}">{page}</text>')
        return "\n".join(parts)

    def _logo_coords(self, w: int, h: int) -> Tuple[float, float]:
        ctx = content_area()
        m = 20
        pos = self.logo_position
        if pos == "top-right":
            return (w - ctx["right"] + m - self.logo_width, m)
        elif pos == "bottom-right":
            return (w - ctx["right"] + m - self.logo_width, h - self.logo_height - m)
        elif pos == "bottom-left":
            return (ctx["left"], h - self.logo_height - m)
        return (ctx["left"], m)

    @property
    def has_logo(self) -> bool:
        return bool(self._logo_b64)

    @property
    def has_background(self) -> bool:
        return bool(self._bg_b64 or self.bg_color)

    def to_dict(self) -> dict:
        return {"name": self.name, "logo_path": self.logo_path, "bg_image": self.bg_image, "footer": self.footer, "primary": self.primary, "accent": self.accent}


BUILTIN_BRANDS = {
    "generic": {},
    "corporate": {"logo_position": "top-right", "footer_text": "Confidential", "footer_show_page": True},
    "academic": {"logo_position": "top-left", "footer_show_page": True},
}


def load_brand(name: str = "generic", brand_dir: str = "", logo: str = "", background: str = "", watermark: str = "", footer: str = "", **kwargs) -> BrandProfile:
    preset = dict(BUILTIN_BRANDS.get(name, {}))
    preset["name"] = name
    for k, v in kwargs.items():
        preset[k] = v
    if brand_dir:
        preset["brand_dir"] = Path(brand_dir)
    if logo:
        preset["logo_path"] = logo
    if background:
        preset["background_image"] = background
    if watermark:
        preset["watermark_text"] = watermark
    if footer:
        preset["footer_text"] = footer
    return BrandProfile(**preset)
