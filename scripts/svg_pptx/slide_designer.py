"""LLM-powered slide designer — generates design-guided SVG slides.

Instead of filling pre-existing PPTX templates, the LLM generates SVG slides
following a locked design specification (SpecLock) for visual consistency.
SVGs are then converted to native PPTX shapes via DrawingML.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, List, Optional
from scripts.svg_pptx.design_config import (
    CANVAS_FORMATS, FONT_SIZES_PX, FONT_FAMILIES,
    DESIGN_COLORS, INDUSTRY_COLORS, SLIDE_LAYOUTS,
    content_area, get_palette, get_industry_colors, validate_svg,
)
from scripts.svg_pptx.svg_to_pptx import svg_to_pptx

SVG_SYSTEM_PROMPT = """You are an expert presentation designer. Create professional SVG slides.

## Design Principles
1. Typography: Locked font sizes per role. Title=36px, Heading=24px, Body=18px.
2. Colors: Use ONLY the specified palette. Never introduce new colors.
3. Shadows: RESTRAINT. Max 2-3 per slide. Opacity <= 0.20.
4. Hierarchy: Bold for key data. Size + color contrast for visual hierarchy.
5. Whitespace: Generous margins. Content area has clear padding. Do not cram.

## SVG Rules (PowerPoint compatible)
- viewBox="0 0 1280 720"
- NO mask, foreignObject, textPath, animate, script
- NO rgba() — use hex + fill-opacity
- NO group opacity (<g opacity="...">)
- NO CSS classes — all styles inline
- Use <text> with x, y, font-size, fill, font-family
- font-family MUST end with a universal fallback font
- Use <rect rx="..."> for rounded corners

## Output
Return ONLY valid SVG code, starting with <svg> and ending with </svg>.
"""


class SpecLock:
    """Locked design spec for visual consistency across all slides."""

    def __init__(self, palette_name: str = "professional",
                 industry: str = "", canvas_fmt: str = "ppt169"):
        self.canvas_fmt = canvas_fmt
        fmt = CANVAS_FORMATS[canvas_fmt]
        self.canvas_w = fmt["width"]
        self.canvas_h = fmt["height"]
        self.content = content_area(canvas_fmt)

        palette = get_palette(palette_name)
        if industry and industry in INDUSTRY_COLORS:
            ind = get_industry_colors(industry)
            palette["primary"] = ind["primary"]
            palette["secondary"] = ind["secondary"]
            palette["accent"] = ind["accent"]
        self.colors = palette

        self.font_sizes = dict(FONT_SIZES_PX)
        self.font_family = FONT_FAMILIES["sans"]

    def to_prompt_context(self) -> str:
        c = self.colors
        ctx = self.content
        return "\n".join([
            "## Design Spec (LOCKED)",
            f"Canvas: {self.canvas_w}x{self.canvas_h}",
            f"Content: x={ctx['left']} y={ctx['top']} w={ctx['width']} h={ctx['height']}",
            f"Primary: {c['primary']} | Secondary: {c['secondary']} | Accent: {c['accent']}",
            f"Text Dark: {c['text_dark']} | Text Muted: {c['text_muted']}",
            f"Background: {c['background']} | Bg Alt: {c['background_alt']}",
            f"Font Sizes — Title: {self.font_sizes['title']}px | Heading: {self.font_sizes['heading']}px | Body: {self.font_sizes['body']}px | Caption: {self.font_sizes['caption']}px",
            f"Font Family: {self.font_family}",
        ])


class SlideDesigner:
    """Generates design-guided SVG slides using an LLM."""

    def __init__(self, llm, spec: SpecLock,
                 user_context: str = "",
                 image_paths: List[str] = None,
                 brand = None):
        self.llm = llm
        self.spec = spec
        self.user_context = user_context
        self.image_paths = image_paths or []
        self.brand = brand

    def design_slide(self, slide_content: dict, slide_index: int,
                     slide_type: str = "content") -> str:
        """Generate SVG for a single slide. Returns SVG string."""
        page_type = slide_content.get("page_type", slide_type)
        content = slide_content.get("content", slide_content)
        layout = SLIDE_LAYOUTS.get(slide_type, SLIDE_LAYOUTS["content"])
        content_desc = self._describe_content(content, layout)
        accent = self.spec.colors['accent']
        primary = self.spec.colors['primary']

        prompt = "\n".join([
            SVG_SYSTEM_PROMPT,
            "",
            self.spec.to_prompt_context(),
            "",
            "## Context",
            self.user_context,
            "",
            f"## Slide {slide_index + 1} — {page_type}",
            "",
            content_desc,
            "",
            f"### Layout: {slide_type}",
            "",
            "### Images",
            self._format_images(),
            "",
            "## Requirements",
            "1. Fill the content area with well-structured layout",
            f"2. Use accent ({accent}) sparingly for emphasis",
            f"3. Accent bar (2-4px <rect>) at top in primary color ({primary})",
            "4. Footer: slide number in muted caption at bottom-right",
            "",
            "Output ONLY valid SVG code.",
        ])

        messages = [
            {"role": "system", "content": SVG_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        # Add brand context if present
        if self.brand:
            brand_ctx = []
            if self.brand.has_logo:
                brand_ctx.append(f"- Logo positioned {self.brand.logo_position} — leave space there, do not place text over it")
            if self.brand.has_background:
                brand_ctx.append("- Background image/color covers the entire slide — use semi-transparent overlays if needed for text readability")
            prompt += "\n\n## Brand Requirements\n" + "\n".join(brand_ctx)

        response = self.llm.generate(messages, temperature=0.3)
        svg = self._clean_svg(response)

        # Inject brand asset layers (background, logo, footer)
        svg = self._inject_brand_layers(svg, slide_index + 1)

        issues = validate_svg(svg)
        if issues:
            print(f"  [Designer] Slide {slide_index + 1} warnings: {issues}")

        return svg

    def _inject_brand_layers(self, svg: str, page_num: int) -> str:
        """Inject brand background, logo, and footer into SVG."""
        if not self.brand:
            return svg

        # Build brand layers
        brand_defs = self.brand.svg_defs()
        brand_bg = self.brand.svg_background()
        brand_logo = self.brand.svg_logo()
        brand_footer = self.brand.svg_footer(page_num)

        # Insert defs after <svg> tag
        if brand_defs:
            svg = svg.replace("<svg", "<svg\n" + brand_defs.replace("<defs>", "").replace("</defs>", ""), 1)

        # Insert background and logo right after the first <g> or right after <svg>
        injection = ""
        if brand_bg:
            injection += brand_bg + "\n"
        if brand_logo:
            injection += brand_logo + "\n"
        if brand_footer:
            injection += brand_footer + "\n"

        if injection:
            svg_close = svg.rfind("</svg>")
            if svg_close != -1:
                svg = svg[:svg_close] + injection + svg[svg_close:]

        return svg

    def design_all_slides(self, ppt_pages: List[dict],
                          output_dir: Path) -> List[Path]:
        """Design all slides, save SVG files. Returns list of SVG paths."""
        output_dir.mkdir(parents=True, exist_ok=True)
        svg_files = []

        for i, page in enumerate(ppt_pages):
            page_type = page.get("page_type", "content")
            slide_type = self._map_page_type(page_type)
            svg = self.design_slide(page, i, slide_type)
            svg_path = output_dir / f"slide_{i + 1:03d}.svg"
            svg_path.write_text(svg, encoding="utf-8")
            svg_files.append(svg_path)
            print(f"  [Designer] slide_{i + 1:03d}.svg ({slide_type})")

        return svg_files

    def design_and_export(self, ppt_pages: List[dict],
                          run_dir: Path,
                          output_name: str = "slides.pptx") -> Path:
        """Design all slides and export directly to PPTX. Returns PPTX path."""
        svg_dir = run_dir / "svg_output"
        self.design_all_slides(ppt_pages, svg_dir)

        output_path = run_dir / output_name
        svg_to_pptx(str(svg_dir), str(output_path), self.spec.canvas_fmt)
        return output_path

    def _describe_content(self, content, layout: dict) -> str:
        """Describe slide content for the LLM prompt."""
        if not isinstance(content, dict):
            return str(content)

        parts = []
        for zone in layout.get("zones", []):
            role = zone.get("role", "")
            fs_key = zone.get("font_size", "body")
            fs = self.spec.font_sizes.get(fs_key, 18)

            if role in content:
                text = content[role]
                max_chars = self._get_max_chars(zone)
                if max_chars and len(str(text)) > max_chars:
                    text = str(text)[:max_chars] + "..."
                parts.append(f"[{role}] ({fs}px): {text}")

        return "\n".join(parts) if parts else str(content)

    def _format_images(self) -> str:
        if not self.image_paths:
            return "(none)"
        return "\n".join(f"- {p}" for p in self.image_paths[:8])

    def _clean_svg(self, raw: str) -> str:
        """Extract pure SVG from LLM output."""
        raw = raw.strip()
        if raw.startswith("```"):
            lines = raw.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            raw = "\n".join(lines)

        svg_start = raw.find("<svg")
        if svg_start == -1:
            return raw
        svg_end = raw.rfind("</svg>")
        if svg_end == -1:
            return raw[svg_start:]
        return raw[svg_start:svg_end + 6]

    @staticmethod
    def _map_page_type(page_type: str) -> str:
        mapping = {
            "cover": "cover", "toc": "content",
            "content": "content", "two_column": "two_column",
            "image_text": "image_text",
            "ending": "ending", "title_only": "title_only",
        }
        if page_type in mapping:
            return mapping[page_type]
        if "图" in page_type:
            return "image_text"
        if "标题" in page_type:
            return "title_only"
        if "结束" in page_type:
            return "ending"
        return "content"

    @staticmethod
    def _get_max_chars(zone: dict) -> int:
        fs = FONT_SIZES_PX.get(zone.get("font_size", "body"), 18)
        cw = content_area()["width"]
        return int(cw / fs * 2.0)
