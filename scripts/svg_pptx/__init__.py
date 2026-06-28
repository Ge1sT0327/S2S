"""SVG to PPTX conversion pipeline.

Modules:
- design_config: Color palettes, typography, layout rules
- svg_to_pptx: Main SVG→PPTX converter
- drawingml_utils: EMU/pixel conversion, color parsing
- drawingml_styles: Fill, stroke, effect XML builders
- drawingml_elements: Per-element DrawingML converters
- slide_designer: LLM-based SVG slide generation
"""

from scripts.svg_pptx.design_config import (
    CANVAS_FORMATS, LAYOUT_MARGINS, FONT_SIZES_PX, FONT_FAMILIES,
    DESIGN_COLORS, INDUSTRY_COLORS, SHADOW_PRESETS, SLIDE_LAYOUTS,
    content_area, get_palette, get_industry_colors, validate_svg,
)
from scripts.svg_pptx.svg_to_pptx import svg_to_pptx, svg_str_to_pptx
from scripts.svg_pptx.slide_designer import SlideDesigner, SpecLock
from scripts.svg_pptx.brand_assets import BrandProfile, load_brand

__all__ = [
    "CANVAS_FORMATS", "LAYOUT_MARGINS", "FONT_SIZES_PX", "FONT_FAMILIES",
    "DESIGN_COLORS", "INDUSTRY_COLORS", "SHADOW_PRESETS", "SLIDE_LAYOUTS",
    "content_area", "get_palette", "get_industry_colors", "validate_svg",
    "svg_to_pptx", "svg_str_to_pptx",
    "SlideDesigner", "SpecLock", "BrandProfile", "load_brand",
]
