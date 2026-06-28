"""Design system for consistent PPT output — colors, typography, layout rules.

Ported and adapted from ppt-master's design system.
"""
from __future__ import annotations

CANVAS_FORMATS = {
    "ppt169": {"width": 1280, "height": 720, "description": "16:9 widescreen"},
    "ppt43": {"width": 1024, "height": 768, "description": "4:3 traditional"},
}

LAYOUT_MARGINS = {
    "ppt169": {"top": 60, "right": 60, "bottom": 60, "left": 60},
    "ppt43": {"top": 50, "right": 50, "bottom": 50, "left": 50},
}

def content_area(fmt: str = "ppt169") -> dict:
    canvas = CANVAS_FORMATS[fmt]
    m = LAYOUT_MARGINS[fmt]
    return {"width": canvas["width"] - m["left"] - m["right"],
            "height": canvas["height"] - m["top"] - m["bottom"],
            "left": m["left"], "top": m["top"]}

# Typography: globally-locked pixel sizes per role (must not drift between slides)
FONT_SIZES_PX = {
    "title_large": 48, "title": 36, "title_small": 28,
    "heading": 24, "subheading": 20, "body": 18,
    "body_small": 16, "caption": 14, "footnote": 12,
}

FONT_FAMILIES = {
    "sans": "'Microsoft YaHei', 'PingFang SC', 'Helvetica Neue', Arial, sans-serif",
    "serif": "'Noto Serif CJK SC', 'SimSun', 'Times New Roman', serif",
    "mono": "'JetBrains Mono', 'Cascadia Code', 'Consolas', monospace",
}
DEFAULT_FONT = FONT_FAMILIES["sans"]

DESIGN_COLORS = {
    "professional": {
        "primary": "#1a3a5c", "secondary": "#2d6da4", "accent": "#e67e22",
        "success": "#27ae60", "warning": "#f39c12",
        "text_dark": "#1a1a2e", "text_light": "#ffffff", "text_muted": "#7f8c8d",
        "background": "#ffffff", "background_alt": "#f5f7fa",
    },
    "modern": {
        "primary": "#6c5ce7", "secondary": "#a29bfe", "accent": "#00cec9",
        "success": "#00b894", "warning": "#fdcb6e",
        "text_dark": "#2d3436", "text_light": "#ffffff", "text_muted": "#b2bec3",
        "background": "#ffffff", "background_alt": "#f8f9fa",
    },
    "warm": {
        "primary": "#c0392b", "secondary": "#e74c3c", "accent": "#f39c12",
        "success": "#27ae60", "warning": "#e67e22",
        "text_dark": "#2c3e50", "text_light": "#ffffff", "text_muted": "#95a5a6",
        "background": "#fefefe", "background_alt": "#fdf2f2",
    },
    "minimal": {
        "primary": "#2d3436", "secondary": "#636e72", "accent": "#0984e3",
        "success": "#00b894", "warning": "#fdcb6e",
        "text_dark": "#2d3436", "text_light": "#ffffff", "text_muted": "#b2bec3",
        "background": "#ffffff", "background_alt": "#f5f6fa",
    },
    "dark": {
        "primary": "#6c5ce7", "secondary": "#a29bfe", "accent": "#00cec9",
        "success": "#00b894", "warning": "#fdcb6e",
        "text_dark": "#ffffff", "text_light": "#dfe6e9", "text_muted": "#636e72",
        "background": "#1a1a2e", "background_alt": "#16213e",
    },
}

INDUSTRY_COLORS = {
    "technology": {"primary": "#2563eb", "secondary": "#3b82f6", "accent": "#06b6d4"},
    "education": {"primary": "#1e40af", "secondary": "#3b82f6", "accent": "#f59e0b"},
    "healthcare": {"primary": "#0891b2", "secondary": "#06b6d4", "accent": "#10b981"},
    "finance": {"primary": "#1e3a5f", "secondary": "#2563eb", "accent": "#d97706"},
    "corporate": {"primary": "#0f172a", "secondary": "#334155", "accent": "#0284c7"},
}

SHADOW_PRESETS = {
    "none": None,
    "subtle": {"dx": 0, "dy": 4, "blur": 8, "opacity": 0.08},
    "elevated": {"dx": 0, "dy": 6, "blur": 12, "opacity": 0.15},
    "maximum": {"dx": 0, "dy": 8, "blur": 16, "opacity": 0.20},
}

SLIDE_LAYOUTS = {
    "cover": {
        "zones": [
            {"role": "title_area", "x": "left", "y": 180, "w": "full", "h": 120, "font_size": "title_large"},
            {"role": "subtitle", "x": "left", "y": 320, "w": "full", "h": 60, "font_size": "heading"},
            {"role": "meta", "x": "left", "y": 500, "w": "full", "h": 30, "font_size": "caption"},
        ],
    },
    "content": {
        "zones": [
            {"role": "title", "x": "left", "y": "top", "w": "full", "h": 60, "font_size": "title"},
            {"role": "body", "x": "left", "y": "below_title", "w": "full", "h": "fill", "font_size": "body"},
        ],
    },
    "two_column": {
        "zones": [
            {"role": "title", "x": "left", "y": "top", "w": "full", "h": 60, "font_size": "title"},
            {"role": "body_left", "x": "left", "y": "below_title", "w": "48%", "h": "fill", "font_size": "body"},
            {"role": "body_right", "x": "52%", "y": "below_title", "w": "48%", "h": "fill", "font_size": "body"},
        ],
    },
    "image_text": {
        "zones": [
            {"role": "image", "x": "left", "y": "top", "w": "45%", "h": "fill"},
            {"role": "title", "x": "50%", "y": "top", "w": "50%", "h": 50, "font_size": "title"},
            {"role": "body", "x": "50%", "y": "below_title", "w": "50%", "h": "fill", "font_size": "body"},
        ],
    },
    "ending": {
        "zones": [
            {"role": "thanks", "x": "center", "y": "center-40", "w": "80%", "h": 80, "font_size": "title_large"},
            {"role": "subtitle", "x": "center", "y": "center+60", "w": "60%", "h": 40, "font_size": "subheading"},
        ],
    },
}

SVG_FORBIDDEN = ["mask", "foreignObject", "textPath", "animate", "script", "iframe"]

def get_palette(style: str = "professional") -> dict:
    return dict(DESIGN_COLORS.get(style, DESIGN_COLORS["professional"]))

def get_industry_colors(industry: str) -> dict:
    return dict(INDUSTRY_COLORS.get(industry, INDUSTRY_COLORS["corporate"]))

def validate_svg(svg: str) -> list:
    issues = []
    for e in SVG_FORBIDDEN:
        if f"<{e}" in svg:
            issues.append(f"Forbidden element: <{e}>")
    if "rgba(" in svg:
        issues.append("rgba() forbidden — use hex + fill-opacity")
    if '<g ' in svg:
        import re
        for m in re.finditer(r'<g[^>]*opacity="([^"]*)"', svg):
            if m.group(1) not in ("1", "1.0"):
                issues.append(f"Group opacity={m.group(1)} forbidden")
    return issues
