"""DrawingML utility functions — EMU conversion, color parsing, font handling."""
from __future__ import annotations
import math, re
from typing import Optional, Tuple

EMU_PER_PX = 9525
EMU_PER_PT = 12700
PX_PER_PT = 1.333

def px_to_emu(px: float) -> int:
    return int(round(px * EMU_PER_PX))

def pt_to_emu(pt: float) -> int:
    return int(round(pt * EMU_PER_PT))

def emu_to_px(emu: int) -> float:
    return emu / EMU_PER_PX

def px_to_pt(px: float) -> float:
    return px / PX_PER_PT

HEX_RE = re.compile(r'^#([0-9a-fA-F]{3,8})$')
RGB_RE = re.compile(r'rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)')

def parse_color(raw: str) -> Tuple[str, float]:
    """Parse color to (hex, opacity)."""
    if not raw or raw == 'none':
        return '#000000', 0.0
    raw = raw.strip()
    # named colors -> black
    if not raw.startswith('#') and not raw.startswith('rgb'):
        return '#000000', 1.0
    if raw.startswith('#'):
        h = raw[1:]
        if len(h) == 3:
            h = ''.join(c*2 for c in h)
        if len(h) == 6:
            return f'#{h.upper()}', 1.0
        if len(h) == 8:
            a = int(h[6:8], 16) / 255.0
            return f'#{h[:6].upper()}', a
        return '#000000', 1.0
    m = RGB_RE.match(raw)
    if m:
        return f'#{int(m.group(1)):02X}{int(m.group(2)):02X}{int(m.group(3)):02X}', 1.0
    return '#000000', 1.0

def is_cjk(char: str) -> bool:
    cp = ord(char)
    return (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or
            0x2E80 <= cp <= 0x2FDF or 0x3000 <= cp <= 0x303F or
            0xFF00 <= cp <= 0xFFEF or 0x3040 <= cp <= 0x309F or
            0x30A0 <= cp <= 0x30FF or 0xAC00 <= cp <= 0xD7AF)

def estimate_text_width_px(text: str, font_size_px: float, font_family: str = "") -> float:
    """Rough text width estimation. CJK chars ~= font_size, Latin ~= 0.5*font_size."""
    if not text:
        return 0.0
    width = 0.0
    for ch in text:
        if is_cjk(ch):
            width += font_size_px * 0.95
        elif ch in ' \t':
            width += font_size_px * 0.3
        else:
            width += font_size_px * 0.55
    return width

def parse_font_size(val: str) -> float:
    """Parse '16px', '16', or '12pt' to px."""
    val = val.strip().lower()
    if val.endswith('px'):
        return float(val[:-2])
    if val.endswith('pt'):
        return float(val[:-2]) * PX_PER_PT
    return float(val)

def split_css_style(style_str: str) -> dict:
    """Parse inline CSS style string into dict. Only used for font shorthand."""
    result = {}
    for part in style_str.split(';'):
        part = part.strip()
        if ':' in part:
            k, v = part.split(':', 1)
            result[k.strip()] = v.strip()
    return result
