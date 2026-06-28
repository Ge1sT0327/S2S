"""SVG to PPTX converter using DrawingML — ported from ppt-master approach."""
from __future__ import annotations
import io, os, re, base64, shutil, tempfile, zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from xml.etree import ElementTree as ET
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from scripts.svg_pptx.drawingml_utils import px_to_emu, parse_color
from scripts.svg_pptx.drawingml_elements import ELEMENT_CONVERTERS
from scripts.svg_pptx.design_config import CANVAS_FORMATS

NSMAP = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
}


class ConvertContext:
    """State tracker during SVG->DrawingML conversion."""
    def __init__(self, offset_x: float = 0, offset_y: float = 0):
        self.offset_x = offset_x
        self.offset_y = offset_y
        self._id = 1
        self.images: List[Tuple[str, str]] = []  # (rel_path, rId)

    def next_id(self) -> int:
        self._id += 1
        return self._id

    def add_image(self, href: str) -> str:
        r_id = f'rId{100 + len(self.images)}'
        self.images.append((href, r_id))
        return r_id


def _parse_svg_element(elem: ET.Element) -> dict:
    """Parse an SVG element into a dict for converters."""
    tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
    result = dict(elem.attrib)
    result['_tag'] = tag

    # Collect text content
    text_parts = []
    children = []
    if elem.text:
        text_parts.append(elem.text)
    for child in elem:
        child_dict = _parse_svg_element(child)
        children.append(child_dict)
        if child.tail:
            text_parts.append(child.tail)
    result['_text'] = ''.join(t for t in text_parts if t).strip()
    result['_children'] = children
    return result


def svg_string_to_shapes(svg_str: str) -> List[str]:
    """Convert SVG string to list of DrawingML shape XML strings."""
    svg_str = svg_str.strip()
    # Handle markdown code fences
    if svg_str.startswith('```'):
        lines = svg_str.split('\n')
        svg_str = '\n'.join(lines[1:])
        if svg_str.endswith('```'):
            svg_str = svg_str[:-3]

    # Extract SVG root
    svg_match = re.search(r'<svg[^>]*>.*?</svg>', svg_str, re.DOTALL)
    if svg_match:
        svg_str = svg_match.group(0)

    root = ET.fromstring(svg_str)
    ctx = ConvertContext()
    shapes = []

    for child in root:
        elem_data = _parse_svg_element(child)
        tag = elem_data['_tag']
        converter = ELEMENT_CONVERTERS.get(tag)
        if converter:
            try:
                shape_xml = converter(elem_data, ctx)
                if shape_xml:
                    shapes.append(shape_xml)
            except Exception as e:
                print(f'  [WARN] Failed to convert <{tag}>: {e}')

    return shapes, ctx.images


def svg_str_to_pptx(svg_content: str, output_path: str,
                    canvas_fmt: str = 'ppt169') -> str:
    """Convert a single SVG page string to a PPTX file."""
    fmt = CANVAS_FORMATS.get(canvas_fmt, CANVAS_FORMATS['ppt169'])
    prs = Presentation()
    prs.slide_width = px_to_emu(fmt['width'])
    prs.slide_height = px_to_emu(fmt['height'])

    slide_layout = prs.slide_layouts[6]  # blank layout
    slide = prs.slides.add_slide(slide_layout)

    shapes, images = svg_string_to_shapes(svg_content)

    # Build slide XML with all shapes
    slide_xml_parts = []
    for shape_xml in shapes:
        slide_xml_parts.append(shape_xml)

    # If we have shapes, inject them into the slide XML
    if slide_xml_parts:
        _inject_shapes_into_slide(slide, slide_xml_parts, images)

    prs.save(output_path)
    return output_path


def _inject_shapes_into_slide(slide, shapes: List[str],
                               images: List[Tuple[str, str]]) -> None:
    """Inject DrawingML shapes into a slide."""
    import copy
    from lxml import etree

    slide_xml = etree.fromstring(slide.part.blob)
    nsmap = {
        'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
        'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    }

    sp_tree = slide_xml.find('.//p:spTree', nsmap)
    if sp_tree is None:
        return

    for shape_xml in shapes:
        try:
            shape_elem = etree.fromstring(shape_xml)
            sp_tree.append(shape_elem)
        except Exception:
            pass

    slide.part._blob = etree.tostring(slide_xml)


def svg_to_pptx(svg_dir: str, output_path: str,
                canvas_fmt: str = 'ppt169') -> str:
    """Convert a directory of SVG files to a multi-slide PPTX."""
    svg_files = sorted(Path(svg_dir).glob('*.svg'))
    if not svg_files:
        raise FileNotFoundError(f'No SVG files found in {svg_dir}')

    fmt = CANVAS_FORMATS.get(canvas_fmt, CANVAS_FORMATS['ppt169'])
    prs = Presentation()
    prs.slide_width = px_to_emu(fmt['width'])
    prs.slide_height = px_to_emu(fmt['height'])
    blank_layout = prs.slide_layouts[6]

    for svg_file in svg_files:
        svg_content = svg_file.read_text(encoding='utf-8')
        shapes, images = svg_string_to_shapes(svg_content)

        slide = prs.slides.add_slide(blank_layout)
        if shapes:
            _inject_shapes_into_slide(slide, shapes, images)

    prs.save(output_path)
    return output_path
